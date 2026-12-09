"""Réception IMAP et analyse des e-mails entrants.

Aucune dépendance externe : ``imaplib`` et ``email`` (bibliothèque standard).
La relève ne marque un message comme lu qu'après un traitement réussi, afin
qu'une panne passagère ne fasse pas perdre un e-mail.
"""
import email
import hashlib
import imaplib
import logging
from contextlib import contextmanager
from datetime import timezone as dt_timezone
from email import policy
from email.utils import getaddresses, parseaddr, parsedate_to_datetime

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

MAX_BODY_CHARS = 20000
KEPT_HEADERS = {
    'message-id', 'from', 'to', 'cc', 'subject', 'date', 'auto-submitted',
    'x-auto-response-suppress', 'precedence', 'return-path', 'in-reply-to',
    'references', 'list-id', 'list-unsubscribe', 'content-type', 'reply-to',
}
AUTOMATED_LOCAL_PARTS = {
    'mailer-daemon', 'postmaster', 'no-reply', 'noreply', 'no_reply', 'donotreply',
    'do-not-reply', 'bounce', 'bounces', 'notifications',
}


# ─── Analyse ────────────────────────────────────────────────────────────────

def _decode_part(part):
    try:
        content = part.get_content()
        if isinstance(content, bytes):
            content = content.decode('utf-8', errors='replace')
        return content or ''
    except Exception:
        payload = part.get_payload(decode=True)
        if payload is None:
            return ''
        return payload.decode('utf-8', errors='replace')


def _extract_body(message):
    text_parts, html_parts = [], []
    if message.is_multipart():
        for part in message.walk():
            if part.get_content_disposition() == 'attachment':
                continue
            ctype = part.get_content_type()
            if ctype == 'text/plain':
                text_parts.append(_decode_part(part))
            elif ctype == 'text/html':
                html_parts.append(_decode_part(part))
    else:
        ctype = message.get_content_type()
        body = _decode_part(message)
        if ctype == 'text/html':
            html_parts.append(body)
        else:
            text_parts.append(body)

    text = '\n'.join(t.strip() for t in text_parts if t and t.strip())
    html = '\n'.join(h.strip() for h in html_parts if h and h.strip())
    return text[:MAX_BODY_CHARS], html[:MAX_BODY_CHARS]


def _fallback_message_id(sender_email, subject, date_value, body):
    digest = hashlib.sha256(
        f'{sender_email}\n{subject}\n{date_value}\n{body}'.encode('utf-8')
    ).hexdigest()
    return f'sha256:{digest}'


def parse_raw_message(raw):
    """Transforme les octets bruts d'un e-mail en dictionnaire normalisé."""
    if isinstance(raw, str):
        raw = raw.encode('utf-8', errors='replace')
    message = email.message_from_bytes(raw, policy=policy.default)

    sender_name, sender_email = parseaddr(message.get('From') or '')
    sender_email = (sender_email or '').strip().casefold()

    subject = str(message.get('Subject') or '').strip()
    body_text, body_html = _extract_body(message)

    received_at = None
    if message.get('Date'):
        try:
            received_at = parsedate_to_datetime(message.get('Date'))
            if received_at is not None and timezone.is_naive(received_at):
                received_at = timezone.make_aware(received_at, dt_timezone.utc)
        except (TypeError, ValueError):
            received_at = None

    message_id = str(message.get('Message-ID') or '').strip().strip('<>').strip()
    if not message_id:
        message_id = _fallback_message_id(
            sender_email, subject, message.get('Date') or '', body_text,
        )

    headers = {}
    for key, value in message.items():
        if str(key).lower() in KEPT_HEADERS:
            headers[str(key).lower()] = str(value)

    recipients = [
        addr.casefold()
        for _name, addr in getaddresses(message.get_all('To', []) + message.get_all('Cc', []))
        if addr
    ]

    return {
        'message_id': message_id[:512],
        'sender_name': sender_name.strip()[:255],
        'sender_email': sender_email,
        'subject': subject[:1000],
        'body_text': body_text,
        'body_html': body_html,
        'headers': headers,
        'received_at': received_at,
        'recipients': recipients,
        'raw_size': len(raw),
    }


def _own_addresses():
    values = {
        (getattr(settings, 'DEFAULT_FROM_EMAIL', '') or ''),
        (getattr(settings, 'EMAIL_HOST_USER', '') or ''),
        (getattr(settings, 'SUPPORT_EMAIL', '') or ''),
    }
    return {v.strip().casefold() for v in values if v and '@' in v}


def skip_reason(parsed):
    """Motif d'ignorance automatique, ou chaîne vide si le message est traitable."""
    headers = parsed['headers']
    sender = parsed['sender_email']
    if not sender:
        return 'expéditeur absent'

    if sender in _own_addresses():
        return 'message émis par la plateforme'

    auto_submitted = (headers.get('auto-submitted') or '').strip().lower()
    if auto_submitted and auto_submitted != 'no':
        return 'message automatique (Auto-Submitted)'
    if headers.get('x-auto-response-suppress'):
        return 'message automatique (X-Auto-Response-Suppress)'

    precedence = (headers.get('precedence') or '').strip().lower()
    if precedence in {'bulk', 'junk', 'list', 'auto_reply'}:
        return 'message automatique (Precedence)'

    if (headers.get('return-path') or '').strip() in {'<>', ''}:
        if (headers.get('return-path') or '').strip() == '<>':
            return 'notification de non-distribution'

    local_part = sender.split('@', 1)[0]
    if local_part in AUTOMATED_LOCAL_PARTS:
        return 'adresse automatique (no-reply)'

    return ''


# ─── IMAP ───────────────────────────────────────────────────────────────────

def imap_configured():
    return bool(
        getattr(settings, 'EMAIL_IMAP_HOST', '')
        and getattr(settings, 'EMAIL_IMAP_USER', '')
        and getattr(settings, 'EMAIL_IMAP_PASSWORD', '')
    )


@contextmanager
def imap_connection():
    """Connexion IMAP ouverte, ou ``None`` si non configurée."""
    if not imap_configured():
        yield None
        return

    host = settings.EMAIL_IMAP_HOST
    port = getattr(settings, 'EMAIL_IMAP_PORT', 993)
    use_ssl = getattr(settings, 'EMAIL_IMAP_USE_SSL', True)
    conn = None
    try:
        if use_ssl:
            conn = imaplib.IMAP4_SSL(host, port)
        else:
            conn = imaplib.IMAP4(host, port)
        conn.login(settings.EMAIL_IMAP_USER, settings.EMAIL_IMAP_PASSWORD)
        mailbox = getattr(settings, 'EMAIL_IMAP_MAILBOX', 'INBOX') or 'INBOX'
        conn.select(mailbox)
        yield conn
    finally:
        if conn is not None:
            try:
                conn.logout()
            except Exception:
                pass


def fetch_unseen_messages(conn, limit=50):
    """Retourne une liste de tuples (identifiant IMAP, octets bruts)."""
    if conn is None:
        return []
    typ, data = conn.search(None, 'UNSEEN')
    if typ != 'OK' or not data or not data[0]:
        return []
    ids = data[0].split()[:limit]
    messages = []
    for num in ids:
        typ, payload = conn.fetch(num, '(RFC822)')
        if typ != 'OK':
            continue
        raw = None
        for item in payload:
            if isinstance(item, tuple) and len(item) >= 2:
                raw = item[1]
                break
        if raw:
            messages.append((num, raw))
    return messages


def mark_seen(conn, num):
    if conn is None:
        return
    try:
        conn.store(num, '+FLAGS', '\\Seen')
    except Exception:
        logger.warning("Agent e-mail : impossible de marquer le message IMAP %s comme lu", num)


def poll_inbox(limit=50):
    """Relève la boîte IMAP et traite les messages non lus. Ne lève jamais."""
    from .pipeline import process_raw_message

    if not imap_configured():
        return {'status': 'skipped', 'reason': 'IMAP non configuré', 'processed': 0}

    summary = {'status': 'ok', 'processed': 0, 'ignored': 0, 'errors': 0}
    with imap_connection() as conn:
        if conn is None:
            return {'status': 'skipped', 'reason': 'IMAP non configuré', 'processed': 0}
        try:
            messages = fetch_unseen_messages(conn, limit=limit)
        except Exception as exc:
            logger.exception("Agent e-mail : échec de la relève IMAP")
            return {'status': 'error', 'reason': str(exc)[:200], 'processed': 0}

        for num, raw in messages:
            try:
                inbound = process_raw_message(raw)
                mark_seen(conn, num)
                summary['processed'] += 1
                if inbound is not None and inbound.status == inbound.STATUS_IGNORED:
                    summary['ignored'] += 1
            except Exception:
                summary['errors'] += 1
                logger.exception("Agent e-mail : échec du traitement d'un message IMAP")
    return summary
