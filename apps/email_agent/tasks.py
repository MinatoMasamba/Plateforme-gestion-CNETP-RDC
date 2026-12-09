"""Tâches Celery de l'agent e-mail."""
import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(name='apps.email_agent.tasks.poll_inbox', acks_late=True)
def poll_inbox(limit=50):
    """Relève la boîte IMAP et traite les e-mails non lus des experts."""
    from .services.inbox import poll_inbox as _poll_inbox

    try:
        return _poll_inbox(limit=limit)
    except Exception:
        logger.exception("Agent e-mail : échec de la tâche de relève")
        return {'status': 'error', 'processed': 0}
