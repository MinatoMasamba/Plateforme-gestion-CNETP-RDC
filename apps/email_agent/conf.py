"""Configuration de l'agent e-mail (variables d'environnement uniquement).

Aucune coordonnée de support n'est stockée en base : la seule source de vérité
reste les variables ``SUPPORT_*`` approuvées pour diffusion.
"""
from urllib.parse import quote

from django.conf import settings

MODE_DISABLED = 'DISABLED'
MODE_DRAFT = 'DRAFT'
MODE_AUTO = 'AUTO'
VALID_MODES = (MODE_DISABLED, MODE_DRAFT, MODE_AUTO)


def _clean(value):
    return str(value or '').strip()


def _digits(value):
    return ''.join(ch for ch in _clean(value) if ch.isdigit())


def agent_mode():
    value = _clean(getattr(settings, 'EMAIL_AGENT_MODE', MODE_DISABLED)).upper()
    return value if value in VALID_MODES else MODE_DISABLED


def min_confidence():
    try:
        value = float(getattr(settings, 'EMAIL_AGENT_MIN_CONFIDENCE', 0.55))
    except (TypeError, ValueError):
        value = 0.55
    return min(max(value, 0.0), 1.0)


def support_contacts():
    """Coordonnées professionnelles approuvées (jamais de secrets)."""
    return {
        'name': _clean(getattr(settings, 'SUPPORT_NAME', 'Support technique CNE-ITP')),
        'whatsapp': _digits(getattr(settings, 'SUPPORT_WHATSAPP', '')),
        'phone': _clean(getattr(settings, 'SUPPORT_PHONE', '')),
        'email': _clean(getattr(settings, 'SUPPORT_EMAIL', '')),
        'hours': _clean(getattr(settings, 'SUPPORT_HOURS', '')),
        'signature': _clean(getattr(settings, 'SUPPORT_SIGNATURE', 'Le Secrétariat technique CNE-ITP')),
    }


def whatsapp_link(message=''):
    """Lien wa.me prérempli, ou chaîne vide si aucun numéro n'est configuré."""
    number = support_contacts()['whatsapp']
    if not number:
        return ''
    base = f'https://wa.me/{number}'
    if message:
        return f'{base}?text={quote(message)}'
    return base


def support_escalation_text(expert_name=''):
    """Bloc d'orientation complet vers le support humain (avec salutation)."""
    lines = []
    if expert_name:
        lines.append(f"Bonjour {expert_name},")
        lines.append('')
    lines.append(support_contact_block())
    return '\n'.join(lines)


def support_contact_block():
    """Coordonnées approuvées + phrase d'orientation, sans salutation."""
    contacts = support_contacts()
    lines = [
        "Votre difficulté nécessite une intervention du support technique. "
        "Vous pouvez contacter notre équipe directement :"
    ]
    if contacts['whatsapp']:
        link = whatsapp_link(
            "Bonjour, je suis un expert CNE-ITP et j'ai besoin d'aide sur la plateforme CNE-ITP."
        )
        lines.append(f"- WhatsApp : {link}")
    if contacts['phone']:
        lines.append(f"- Téléphone : {contacts['phone']}")
    if contacts['email']:
        lines.append(f"- E-mail : {contacts['email']}")
    if contacts['hours']:
        lines.append(f"- Horaires : {contacts['hours']}")
    if contacts['signature']:
        lines.append('')
        lines.append(contacts['signature'])
    return '\n'.join(lines)
