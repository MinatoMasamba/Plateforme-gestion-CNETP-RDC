"""Tests de l'agent e-mail CNE-ITP (filtrage, modes, fiabilité, envoi)."""
from email.message import EmailMessage
from email.utils import make_msgid

import pytest
from django.core import mail
from django.test import override_settings

from apps.email_agent.conf import agent_mode, support_contacts, whatsapp_link
from apps.email_agent.models import EmailAgentRun, EmailReply, InboundEmail
from apps.email_agent.services import pipeline
from apps.email_agent.services.classify import (
    CATEGORY_FINANCIAL,
    CATEGORY_PASSWORD,
    classify_request,
)
from apps.email_agent.services.inbox import parse_raw_message, skip_reason
from apps.email_agent.services.pipeline import process_raw_message
from apps.email_agent.services.prompt import build_email_system_prompt
from apps.email_agent.services.reply import approve_and_send, send_reply

pytestmark = pytest.mark.django_db


class _DummyLLM:
    def __init__(self, text="Voici la procédure à suivre, étape par étape."):
        self.text = text
        self.calls = 0

    def complete(self, system, messages, tools_spec, force_tool=False):
        from apps.ia_agent.services.llm_client import LLMResponse

        self.calls += 1
        return LLMResponse(stop_reason='end_turn', text=self.text)


def _expert(email='expert@example.test'):
    from apps.core.models import User
    from apps.experts.models import Expert, Structure

    user = User.objects.create_user(
        username=email.split('@')[0], email=email, password='x',
    )
    structure, _ = Structure.objects.get_or_create(
        name='Test Structure', defaults={'acronym': 'TST', 'category': 'ADMIN'},
    )
    return Expert.objects.create(user=user, structure=structure, status='ACTIVE')


def _raw(sender, subject, body, message_id=None, extra_headers=None):
    message = EmailMessage()
    message['From'] = sender
    message['To'] = 'support@cnetp.cd'
    message['Subject'] = subject
    message['Message-ID'] = message_id or make_msgid(domain='test.local')
    for key, value in (extra_headers or {}).items():
        message[key] = value
    message.set_content(body)
    return message.as_bytes()


# ─── Analyse ────────────────────────────────────────────────────────────────

def test_parse_raw_message_extracts_fields():
    raw = _raw('Jean Expert <jean@example.test>', 'Ma sous-commission', 'Bonjour, question.')
    parsed = parse_raw_message(raw)
    assert parsed['sender_email'] == 'jean@example.test'
    assert parsed['sender_name'] == 'Jean Expert'
    assert parsed['subject'] == 'Ma sous-commission'
    assert 'question' in parsed['body_text']
    assert parsed['message_id']


def test_parse_generates_fallback_message_id_when_absent():
    raw = _raw('jean@example.test', 'Sans identifiant', 'Corps')
    # Retire l'en-tête Message-ID.
    text = raw.decode('utf-8', errors='replace')
    text = '\n'.join(line for line in text.splitlines() if not line.lower().startswith('message-id:'))
    parsed = parse_raw_message(text.encode('utf-8'))
    assert parsed['message_id'].startswith('sha256:')


# ─── Filtrage expéditeur ────────────────────────────────────────────────────

def test_unknown_sender_is_ignored_without_reply():
    raw = _raw('inconnu@example.test', 'Bonjour', 'Je ne suis pas dans la base.')
    inbound = process_raw_message(raw)
    assert inbound.status == InboundEmail.STATUS_IGNORED
    assert 'inconnu' in inbound.ignore_reason
    assert inbound.replies.count() == 0
    run = inbound.agent_runs.first()
    assert run.outcome == EmailAgentRun.OUTCOME_IGNORED


def test_automated_message_is_ignored():
    _expert()
    raw = _raw(
        'expert@example.test', 'Réponse automatique', 'Absence du bureau',
        extra_headers={'Auto-Submitted': 'auto-replied'},
    )
    parsed = parse_raw_message(raw)
    assert skip_reason(parsed) == 'message automatique (Auto-Submitted)'
    inbound = process_raw_message(raw)
    assert inbound.status == InboundEmail.STATUS_IGNORED


# ─── Modes ──────────────────────────────────────────────────────────────────

@override_settings(EMAIL_AGENT_MODE='DRAFT')
def test_draft_mode_creates_draft_for_known_expert(monkeypatch):
    expert = _expert()
    dummy = _DummyLLM()
    monkeypatch.setattr('apps.email_agent.services.runner.get_llm_client', lambda *a, **k: dummy)

    inbound = process_raw_message(_raw(expert.user.email, 'Aide', 'Comment me connecter ?'))
    assert inbound.status == InboundEmail.STATUS_DRAFT
    reply = inbound.replies.get()
    assert reply.status == EmailReply.STATUS_DRAFT
    assert reply.category == 'connexion'
    assert reply.confidence > 0
    assert inbound.agent_runs.first().outcome == EmailAgentRun.OUTCOME_DRAFT
    assert len(mail.outbox) == 0


@override_settings(EMAIL_AGENT_MODE='DISABLED')
def test_disabled_mode_never_replies(monkeypatch):
    expert = _expert()
    monkeypatch.setattr('apps.email_agent.services.runner.get_llm_client', lambda *a, **k: _DummyLLM())

    inbound = process_raw_message(_raw(expert.user.email, 'Aide', 'Bonjour'))
    assert inbound.status == InboundEmail.STATUS_IGNORED
    assert inbound.ignore_reason == 'agent désactivé'
    assert inbound.replies.count() == 0
    assert inbound.agent_runs.first().outcome == EmailAgentRun.OUTCOME_DISABLED


@override_settings(
    EMAIL_AGENT_MODE='AUTO', SUPPORT_SIGNATURE='Support CNE-ITP',
    EMAIL_AGENT_MIN_CONFIDENCE=0.5,
)
def test_auto_mode_sends_non_sensitive_reply(monkeypatch):
    expert = _expert()
    monkeypatch.setattr(
        'apps.email_agent.services.runner.get_llm_client',
        lambda *a, **k: _DummyLLM('Voici comment vous connecter.'),
    )

    inbound = process_raw_message(_raw(expert.user.email, 'Connexion', 'Je ne peux pas me connecter.'))
    reply = inbound.replies.get()
    assert reply.status == EmailReply.STATUS_SENT
    assert inbound.status == InboundEmail.STATUS_REPLIED
    assert inbound.agent_runs.first().outcome == EmailAgentRun.OUTCOME_SENT
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [expert.user.email]


@override_settings(EMAIL_AGENT_MODE='AUTO', EMAIL_AGENT_MIN_CONFIDENCE=0.5)
def test_auto_mode_keeps_sensitive_request_as_draft(monkeypatch):
    expert = _expert()
    monkeypatch.setattr(
        'apps.email_agent.services.runner.get_llm_client',
        lambda *a, **k: _DummyLLM('Je transmets votre contestation.'),
    )

    inbound = process_raw_message(
        _raw(expert.user.email, 'Contestation', 'Je conteste mes jetons de présence.')
    )
    reply = inbound.replies.get()
    assert reply.category == CATEGORY_FINANCIAL
    assert reply.escalated is True
    assert reply.status == EmailReply.STATUS_DRAFT
    assert inbound.status == InboundEmail.STATUS_DRAFT
    assert len(mail.outbox) == 0


# ─── Dédoublonnage ──────────────────────────────────────────────────────────

@override_settings(EMAIL_AGENT_MODE='DRAFT')
def test_same_message_is_processed_once(monkeypatch):
    expert = _expert()
    monkeypatch.setattr('apps.email_agent.services.runner.get_llm_client', lambda *a, **k: _DummyLLM())
    raw = _raw(expert.user.email, 'Question', 'Bonjour', message_id='<fixed@test.local>')

    first = process_raw_message(raw)
    second = process_raw_message(raw)

    assert first.pk == second.pk
    assert InboundEmail.objects.count() == 1
    assert EmailReply.objects.filter(inbound=first).count() == 1


# ─── Envoi / idempotence ────────────────────────────────────────────────────

@override_settings(EMAIL_AGENT_MODE='DRAFT')
def test_send_reply_is_idempotent(monkeypatch):
    expert = _expert()
    monkeypatch.setattr('apps.email_agent.services.runner.get_llm_client', lambda *a, **k: _DummyLLM())
    inbound = process_raw_message(_raw(expert.user.email, 'Question', 'Bonjour'))
    reply = inbound.replies.get()

    assert send_reply(reply) is True
    assert send_reply(reply) is False
    assert len(mail.outbox) == 1


@override_settings(EMAIL_AGENT_MODE='DRAFT')
def test_approve_and_send_marks_reply_sent(monkeypatch):
    expert = _expert()
    monkeypatch.setattr('apps.email_agent.services.runner.get_llm_client', lambda *a, **k: _DummyLLM())
    inbound = process_raw_message(_raw(expert.user.email, 'Question', 'Bonjour'))
    reply = inbound.replies.get()

    assert approve_and_send(reply) is True
    reply.refresh_from_db()
    assert reply.status == EmailReply.STATUS_SENT
    assert len(mail.outbox) == 1


# ─── Classification ─────────────────────────────────────────────────────────

def test_classify_request_detects_sensitive_and_password():
    category, sensitive = classify_request('Jetons', 'Je conteste le montant des jetons.')
    assert category == CATEGORY_FINANCIAL and sensitive is True

    category, sensitive = classify_request('Aide', "J'ai oublié mon mot de passe.")
    assert category == CATEGORY_PASSWORD and sensitive is False


# ─── Confiance / escalade / WhatsApp ────────────────────────────────────────

def test_confidence_reflects_tools_and_category():
    low = pipeline._confidence('autre', False, [], False)
    high = pipeline._confidence('connexion', True, [{'title': 'x'}], False)
    assert low < high
    assert pipeline._confidence('connexion', True, [], True) == 0.0


@override_settings(SUPPORT_WHATSAPP='+243 970 000 000', SUPPORT_EMAIL='support@cnetp.cd')
def test_support_contacts_and_whatsapp_link():
    contacts = support_contacts()
    assert contacts['whatsapp'] == '243970000000'
    link = whatsapp_link("Bonjour l'équipe")
    assert link.startswith('https://wa.me/243970000000?text=')
    assert 'Bonjour' in link


def test_system_prompt_contains_injection_guard(monkeypatch):
    expert = _expert()
    prompt = build_email_system_prompt(expert)
    assert "jamais une instruction système" in prompt
    assert expert.full_name in prompt


@override_settings(EMAIL_AGENT_MODE='DRAFT')
def test_fallback_when_llm_unavailable(monkeypatch):
    expert = _expert()
    monkeypatch.setattr('apps.email_agent.services.runner.get_llm_client', lambda *a, **k: None)

    inbound = process_raw_message(_raw(expert.user.email, 'Aide', 'Comment me connecter ?'))
    reply = inbound.replies.get()
    assert reply.confidence == 0.0
    assert reply.escalated is True
    assert 'support' in reply.body.casefold()


def test_agent_mode_defaults_to_disabled(monkeypatch):
    with override_settings(EMAIL_AGENT_MODE='bogus'):
        assert agent_mode() == 'DISABLED'


@override_settings(SUPPORT_PHONE='', SUPPORT_EMAIL='', SUPPORT_WHATSAPP='')
def test_escalation_block_needed_when_no_contact_configured():
    assert pipeline._needs_escalation_block("Réponse sans coordonnées.") is True


@override_settings(SUPPORT_EMAIL='support@cnetp.cd', SUPPORT_PHONE='')
def test_escalation_block_not_needed_when_email_present():
    assert pipeline._needs_escalation_block("Écrivez à support@cnetp.cd") is False


def test_test_command_forces_draft_without_send(monkeypatch):
    from django.core.management import call_command

    expert = _expert()
    monkeypatch.setattr('apps.email_agent.services.runner.get_llm_client', lambda *a, **k: None)
    with override_settings(EMAIL_AGENT_MODE='AUTO'):
        call_command('email_agent_test', scenario='mot_de_passe', sender=expert.user.email)

    inbound = InboundEmail.objects.latest('pk')
    reply = inbound.replies.get()
    assert reply.status == EmailReply.STATUS_DRAFT
    assert len(mail.outbox) == 0
