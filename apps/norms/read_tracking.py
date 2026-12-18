"""Mesure limitée au temps actif observé dans une ouverture du lecteur."""
import uuid

from django.db import transaction
from django.utils import timezone

from .models import NormeReadVisit


def record_read_visit(*, user, norme, visit_id, visible, now=None):
    try:
        visit_id = uuid.UUID(str(visit_id))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError('Identifiant de visite invalide.') from exc
    if not isinstance(visible, bool):
        raise ValueError('État de visibilité invalide.')
    now = now or timezone.now()
    with transaction.atomic():
        visit, created = NormeReadVisit.objects.select_for_update().get_or_create(
            user=user, norme=norme, visit_id=visit_id,
            defaults={'started_at': now, 'last_seen_at': now, 'is_active': visible},
        )
        if not created:
            elapsed = int((now - visit.last_seen_at).total_seconds())
            if visible and visit.is_active and 0 < elapsed <= 25:
                visit.active_seconds += min(elapsed, 20)
            visit.last_seen_at = now
            visit.is_active = visible
            if visit.active_seconds >= 60 and visit.read_at is None:
                visit.read_at = now
            visit.save(update_fields=['last_seen_at', 'is_active', 'active_seconds', 'read_at'])
    return visit


def readers_for_norm(norme):
    readers = []
    seen_users = set()
    for visit in NormeReadVisit.objects.filter(norme=norme, read_at__isnull=False).select_related('user').order_by('read_at'):
        if visit.user_id not in seen_users:
            readers.append({'name': visit.user.get_full_name() or visit.user.username, 'read_at': visit.read_at})
            seen_users.add(visit.user_id)
    return readers
