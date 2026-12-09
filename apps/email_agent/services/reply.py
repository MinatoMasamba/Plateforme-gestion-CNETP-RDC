"""Envoi des réponses par e-mail, avec en-têtes de fil et idempotence."""
import logging
import uuid
from email.utils import parseaddr

from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone

logger = logging.getLogger(__name__)


def build_reply_subject(original):
    subject = (original or '').strip()
    if not subject:
        return "Réponse du support technique CNE-ITP"
    if subject.casefold().startswith('re:'):
        return subject
    return f"Re: {subject}"


def _wrap_message_id(value):
    value = (value or '').strip()
    if not value:
        return ''
    if value.startswith('<') and value.endswith('>'):
        return value
    return f'<{value}>'


def send_reply(reply):
    """Envoie une réponse et met à jour les statuts. Retourne True si envoyé."""
    inbound = reply.inbound

    # Idempotence : jamais deux réponses automatiques au même message.
    if reply.status == reply.STATUS_SENT and reply.sent_at:
        return False
    if inbound.replies.filter(status=reply.STATUS_SENT).exclude(pk=reply.pk).exists():
        return False
    if not inbound.expert_id:
        reply.send_error = "Expéditeur non identifié : envoi refusé."
        reply.save(update_fields=['send_error', 'updated_at'])
        return False

    domain = parseaddr(settings.DEFAULT_FROM_EMAIL)[1].split('@')[-1] or 'cne-itp.local'
    outgoing_id = f'<email-agent-{uuid.uuid4().hex}@{domain}>'
    references = _wrap_message_id(inbound.message_id)

    headers = {'Message-ID': outgoing_id}
    if references:
        headers['In-Reply-To'] = references
        headers['References'] = references

    message = EmailMessage(
        subject=build_reply_subject(inbound.subject),
        body=reply.body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[inbound.sender_email],
        headers=headers,
    )

    try:
        accepted = message.send(fail_silently=False)
    except Exception as exc:
        logger.warning("Agent e-mail : échec d'envoi de la réponse %s (%s)", reply.pk, type(exc).__name__)
        reply.status = reply.STATUS_DRAFT
        reply.send_error = f"Échec de l'envoi ({type(exc).__name__})."[:300]
        reply.save(update_fields=['status', 'send_error', 'updated_at'])
        inbound.status = inbound.STATUS_DRAFT
        inbound.save(update_fields=['status', 'updated_at'])
        return False

    if accepted != 1:
        reply.status = reply.STATUS_DRAFT
        reply.send_error = "Aucun e-mail accepté par le transport."
        reply.save(update_fields=['status', 'send_error', 'updated_at'])
        inbound.status = inbound.STATUS_DRAFT
        inbound.save(update_fields=['status', 'updated_at'])
        return False

    reply.status = reply.STATUS_SENT
    reply.sent_at = timezone.now()
    reply.sent_message_id = outgoing_id
    reply.send_error = ''
    reply.save(update_fields=['status', 'sent_at', 'sent_message_id', 'send_error', 'updated_at'])

    inbound.status = inbound.STATUS_REPLIED
    inbound.save(update_fields=['status', 'updated_at'])
    return True


def approve_and_send(reply, reviewer=None):
    """Validation humaine d'un brouillon puis envoi."""
    if reply.status not in (reply.STATUS_DRAFT, reply.STATUS_APPROVED):
        return False
    reply.status = reply.STATUS_APPROVED
    if reviewer is not None:
        reply.reviewed_by = reviewer
    reply.save(update_fields=['status', 'reviewed_by', 'updated_at'])
    return send_reply(reply)


def reject(reply, reviewer=None):
    if reply.status == reply.STATUS_SENT:
        return False
    reply.status = reply.STATUS_REJECTED
    if reviewer is not None:
        reply.reviewed_by = reviewer
    reply.save(update_fields=['status', 'reviewed_by', 'updated_at'])
    return True
