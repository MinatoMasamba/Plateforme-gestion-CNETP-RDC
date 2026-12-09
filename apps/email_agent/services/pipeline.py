"""Pipeline de traitement d'un e-mail entrant.

Enchaînement : analyse → filtrage expéditeur → fil → agent → génération →
contrôle de fiabilité → (brouillon | envoi) → journalisation.
"""
import hashlib
import logging
import re

from django.utils import timezone

from ..conf import (
    MODE_AUTO,
    MODE_DISABLED,
    agent_mode,
    min_confidence,
    support_contacts,
    support_contact_block,
)
from ..models import EmailAgentRun, EmailReply, EmailThread, InboundEmail
from .classify import CATEGORY_OTHER, classify_request
from .inbox import parse_raw_message, skip_reason
from .prompt import build_fallback_body
from .reply import send_reply
from .runner import EmailAgentRunner

logger = logging.getLogger(__name__)

_RE_PREFIX = re.compile(r'^\s*(re|fw|fwd|aw|tr|rép|rep)\s*:\s*', re.IGNORECASE)


# ─── Résolution de l'expéditeur ─────────────────────────────────────────────

def resolve_expert(email):
    """Retourne (user, expert) si l'adresse appartient à un expert actif, sinon (None, None)."""
    email = (email or '').strip()
    if not email:
        return None, None
    from apps.core.models import User
    from apps.experts.models import Expert

    user = User.objects.filter(email__iexact=email, is_active=True).first()
    if user is None:
        return None, None
    expert = Expert.objects.select_related('user', 'structure', 'ctm').filter(
        user=user, status='ACTIVE',
    ).first()
    return user, expert


# ─── Fil de discussion ──────────────────────────────────────────────────────

def _normalized_subject(subject):
    value = (subject or '').strip()
    while True:
        stripped = _RE_PREFIX.sub('', value)
        if stripped == value:
            break
        value = stripped
    return value.strip().casefold()


def _thread_key(parsed, expert):
    digest = hashlib.sha256(
        f"{expert.id}\n{parsed['sender_email']}\n{_normalized_subject(parsed['subject'])}".encode('utf-8')
    ).hexdigest()
    return f"expert:{expert.id}:{digest}"


def _get_or_create_thread(parsed, expert):
    key = _thread_key(parsed, expert)
    thread, _ = EmailThread.objects.get_or_create(
        thread_key=key,
        defaults={
            'expert': expert,
            'subject': parsed['subject'][:500],
            'last_activity': parsed['received_at'] or timezone.now(),
        },
    )
    return thread


# ─── Contrôle de fiabilité ──────────────────────────────────────────────────

def _confidence(category, used_tools, sources, has_error):
    if has_error:
        return 0.0
    score = 0.55
    if used_tools:
        score += 0.15
    if sources:
        score += 0.10
    if category != CATEGORY_OTHER:
        score += 0.10
    return round(min(score, 0.95), 2)


def _ensure_signature(text):
    signature = support_contacts()['signature']
    if signature and signature.casefold() not in text.casefold():
        text = f"{text.rstrip()}\n\n{signature}"
    return text


def _needs_escalation_block(text):
    contacts = support_contacts()
    haystack = text.casefold()
    if 'wa.me' in haystack:
        return False
    if contacts['email'] and contacts['email'].casefold() in haystack:
        return False
    if contacts['phone'] and contacts['phone'] in text:
        return False
    return True


# ─── Traitement principal ───────────────────────────────────────────────────

def process_raw_message(raw):
    """Analyse un message brut et le traite. Idempotent sur le Message-ID."""
    parsed = parse_raw_message(raw)
    inbound, created = InboundEmail.objects.get_or_create(
        message_id=parsed['message_id'],
        defaults={
            'sender_email': parsed['sender_email'] or 'inconnu@invalid',
            'sender_name': parsed['sender_name'],
            'subject': parsed['subject'],
            'body_text': parsed['body_text'],
            'body_html': parsed['body_html'],
            'headers': parsed['headers'],
            'received_at': parsed['received_at'],
            'raw_size': parsed['raw_size'],
        },
    )
    if not created:
        return inbound

    reason = skip_reason(parsed)
    if reason:
        inbound.status = InboundEmail.STATUS_IGNORED
        inbound.ignore_reason = reason
        inbound.save(update_fields=['status', 'ignore_reason', 'updated_at'])
        EmailAgentRun.objects.create(
            inbound=inbound, mode=agent_mode(), outcome=EmailAgentRun.OUTCOME_IGNORED, error=reason,
        )
        return inbound

    _user, expert = resolve_expert(parsed['sender_email'])
    if expert is None:
        inbound.status = InboundEmail.STATUS_IGNORED
        inbound.ignore_reason = "expéditeur inconnu de la base des experts"
        inbound.save(update_fields=['status', 'ignore_reason', 'updated_at'])
        EmailAgentRun.objects.create(
            inbound=inbound, mode=agent_mode(), outcome=EmailAgentRun.OUTCOME_IGNORED,
            error=inbound.ignore_reason,
        )
        return inbound

    thread = _get_or_create_thread(parsed, expert)
    thread.last_activity = parsed['received_at'] or timezone.now()
    thread.save(update_fields=['last_activity', 'updated_at'])
    inbound.expert = expert
    inbound.thread = thread
    inbound.save(update_fields=['expert', 'thread', 'updated_at'])

    process_inbound_email(inbound)
    return inbound


def process_inbound_email(inbound):
    """Génère et applique la réponse selon le mode configuré."""
    mode = agent_mode()
    expert = inbound.expert

    if mode == MODE_DISABLED:
        inbound.status = InboundEmail.STATUS_IGNORED
        inbound.ignore_reason = "agent désactivé"
        inbound.save(update_fields=['status', 'ignore_reason', 'updated_at'])
        EmailAgentRun.objects.create(
            inbound=inbound, expert=expert, mode=mode, outcome=EmailAgentRun.OUTCOME_DISABLED,
        )
        return None

    category, sensitive = classify_request(inbound.subject, inbound.body_text)

    runner = EmailAgentRunner(expert, thread=inbound.thread)
    result = runner.run(inbound)

    text = (result.get('text') or '').strip()
    error = result.get('error') or ''
    used_tools = bool(result.get('used_tools'))
    sources = result.get('sources') or []

    if not text:
        text = build_fallback_body(expert, category, escalated=True)
        confidence = 0.0
    else:
        confidence = _confidence(category, used_tools, sources, bool(error))
        text = _ensure_signature(text)

    escalated = sensitive or confidence < min_confidence()
    if escalated and _needs_escalation_block(text):
        text = f"{text.rstrip()}\n\n{support_contact_block()}"

    reply = EmailReply.objects.create(
        inbound=inbound,
        thread=inbound.thread,
        expert=expert,
        body=text,
        status=EmailReply.STATUS_DRAFT,
        category=category,
        confidence=confidence,
        sources=sources,
        escalated=escalated,
    )

    outcome = EmailAgentRun.OUTCOME_DRAFT
    if mode == MODE_AUTO and not escalated and not error:
        if send_reply(reply):
            outcome = EmailAgentRun.OUTCOME_SENT
    if outcome != EmailAgentRun.OUTCOME_SENT:
        inbound.status = InboundEmail.STATUS_DRAFT
        inbound.save(update_fields=['status', 'updated_at'])

    EmailAgentRun.objects.create(
        inbound=inbound,
        expert=expert,
        mode=mode,
        category=category,
        confidence=confidence,
        sources=sources,
        escalated=escalated,
        outcome=outcome,
        error=error,
    )
    return reply
