"""Cycle de vie des réunions : clôture automatique et cohérence d'état."""

from django.db import transaction
from django.utils import timezone

from apps.meetings.models import Reunion
from apps.meetings.services.presence import apply_presence_at_close
from apps.meetings.services.votes import apply_reunion_votes_to_norme


def autoclose_overdue_room_meetings(*, reunion_ids=None, now=None):
    """Clôturer automatiquement les réunions SALLE dont l'heure de fermeture est dépassée.

    Cette routine évite les réunions bloquées en statut ``IN_PROGRESS`` quand
    ``cloture_salle`` est atteinte et garantit la cohérence présence/votes.
    """
    now = now or timezone.now()
    queryset = Reunion.objects.filter(
        mode='SALLE',
        status='IN_PROGRESS',
        cloture_salle__isnull=False,
        cloture_salle__lte=now,
    )
    if reunion_ids:
        queryset = queryset.filter(pk__in=list(reunion_ids))

    changed = 0
    with transaction.atomic():
        for locked in queryset.select_for_update():
            if locked.status != 'IN_PROGRESS' or not locked.cloture_salle or locked.cloture_salle > now:
                continue
            locked.status = 'COMPLETED'
            locked.save(update_fields=['status', 'updated_at'])
            apply_presence_at_close(locked)
            apply_reunion_votes_to_norme(locked)
            changed += 1
    return changed
