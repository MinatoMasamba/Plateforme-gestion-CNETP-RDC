"""Disponibilité d'accès : calcul sans création de salle ni émission de jeton."""
from datetime import timedelta

from django.conf import settings
from django.utils import timezone


def join_availability(reunion, participant, *, now=None):
    now = now or timezone.now()
    opens_at = reunion.date - timedelta(minutes=int(getattr(settings, 'REUNION_JOIN_WINDOW_MINUTES', 15)))
    result = {'can_join': False, 'reason': '', 'opens_at': opens_at.isoformat() if reunion.mode == 'SALLE' else None}
    from apps.governance.temporary_sc import operational
    if not operational(reunion.ctm or (reunion.wg.ctm if reunion.wg_id else None), now=now):
        result['reason'] = 'La SC temporaire est fermée ou n’a pas encore ouvert.'
    elif reunion.mode != 'SALLE':
        result['reason'] = 'Cette réunion ne dispose pas de salle sur la plateforme.'
    elif participant is None:
        result['reason'] = 'Une invitation à cette réunion est nécessaire pour rejoindre la salle.'
    elif reunion.status not in ('PLANNED', 'IN_PROGRESS'):
        result['reason'] = 'Cette réunion est annulée ou clôturée.'
    elif participant.exclu_jusqua and participant.exclu_jusqua > now:
        result['reason'] = 'Vous êtes temporairement exclu de cette salle.'
    elif reunion.cloture_salle and reunion.cloture_salle < now:
        result['reason'] = 'La salle est fermée. Sa fermeture ne clôture pas la réunion.'
    elif now < opens_at:
        date = timezone.localtime(opens_at).strftime('%d/%m/%Y à %H:%M %Z')
        result['reason'] = f'La salle ouvre le {date}.'
    else:
        result['can_join'] = True
    return result


def availability_for_user(reunion, user):
    participant = None
    if user is not None and user.is_authenticated:
        participant = reunion.participants.filter(expert__user=user).first()
    return join_availability(reunion, participant)
