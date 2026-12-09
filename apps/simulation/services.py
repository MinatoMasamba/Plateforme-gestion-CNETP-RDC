"""Logique métier de la simulation (création, équipe, progression)."""

import secrets

from django.db import transaction
from django.utils import timezone

from .models import (
    SimulationAction,
    SimulationParticipant,
    SimulationScenario,
    SimulationSession,
)

CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


class SimulationError(Exception):
    """Erreur métier de simulation destinée à être affichée à l'utilisateur."""


def _unique_join_code():
    for _ in range(20):
        code = ''.join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        if not SimulationSession.objects.filter(
            join_code=code,
            status=SimulationSession.Status.LOBBY,
        ).exists():
            return code
    raise SimulationError("Impossible de générer un code d'équipe, réessayez.")


def _log(session, user, action, *, step_index=0, content='', payload=None):
    participant = session.participants.filter(user=user).first()
    SimulationAction.objects.create(
        session=session,
        participant=participant,
        user=user,
        step_index=step_index,
        action=action,
        content=content or '',
        payload=payload or {},
        created_by=user,
    )


@transaction.atomic
def create_solo_session(scenario: SimulationScenario, user) -> SimulationSession:
    if scenario.step_count == 0:
        raise SimulationError("Ce scénario ne contient aucune étape.")
    session = SimulationSession.objects.create(
        scenario=scenario,
        mode=SimulationSession.Mode.SOLO,
        status=SimulationSession.Status.RUNNING,
        facilitator=user,
        started_at=timezone.now(),
        created_by=user,
    )
    SimulationParticipant.objects.create(
        session=session,
        user=user,
        role=SimulationParticipant.Role.FACILITATOR,
        created_by=user,
    )
    _log(session, user, 'START')
    return session


@transaction.atomic
def create_team_session(scenario: SimulationScenario, user) -> SimulationSession:
    if scenario.step_count == 0:
        raise SimulationError("Ce scénario ne contient aucune étape.")
    session = SimulationSession.objects.create(
        scenario=scenario,
        mode=SimulationSession.Mode.TEAM,
        status=SimulationSession.Status.LOBBY,
        join_code=_unique_join_code(),
        facilitator=user,
        created_by=user,
    )
    SimulationParticipant.objects.create(
        session=session,
        user=user,
        role=SimulationParticipant.Role.FACILITATOR,
        created_by=user,
    )
    _log(session, user, 'CREATE')
    return session


@transaction.atomic
def join_team_session(join_code: str, user) -> SimulationSession:
    code = (join_code or '').strip().upper()
    if not code:
        raise SimulationError("Saisissez un code d'équipe.")
    session = (
        SimulationSession.objects
        .select_for_update()
        .filter(join_code=code, status=SimulationSession.Status.LOBBY)
        .first()
    )
    if session is None:
        raise SimulationError("Aucune équipe en attente ne correspond à ce code.")
    if session.participants.filter(user=user).exists():
        return session
    if session.participants.count() >= session.scenario.max_team_size:
        raise SimulationError("Cette équipe est complète.")
    SimulationParticipant.objects.create(
        session=session,
        user=user,
        role=SimulationParticipant.Role.MEMBER,
        created_by=user,
    )
    _log(session, user, 'JOIN')
    return session


def _require_membership(session, user):
    if not session.is_member(user):
        raise SimulationError("Vous ne participez pas à cette session.")


def _require_facilitator(session, user):
    if not (session.is_facilitator(user) or getattr(user, 'is_staff', False)):
        raise SimulationError("Seul le facilitateur peut effectuer cette action.")


@transaction.atomic
def start_session(session: SimulationSession, user) -> SimulationSession:
    _require_facilitator(session, user)
    if session.status != SimulationSession.Status.LOBBY:
        raise SimulationError("Cette session n'est pas en salle d'attente.")
    session.status = SimulationSession.Status.RUNNING
    session.started_at = timezone.now()
    session.save(update_fields=['status', 'started_at', 'updated_at'])
    _log(session, user, 'START')
    return session


@transaction.atomic
def submit_step(
    session: SimulationSession,
    user,
    content: str,
    answer: str | None = None,
) -> SimulationSession:
    session = SimulationSession.objects.select_for_update().select_related('scenario').get(pk=session.pk)
    _require_membership(session, user)
    if session.status != SimulationSession.Status.RUNNING:
        raise SimulationError("La session n'est pas en cours.")
    if session.current_step >= session.step_count:
        raise SimulationError("Toutes les étapes sont déjà terminées.")

    step_index = session.current_step
    step = session.current_step_definition
    choices = step.get('choices') or []
    selected = str(answer or '').strip()
    result = None
    if choices:
        valid_answers = {str(choice.get('key', '')) for choice in choices}
        if selected not in valid_answers:
            raise SimulationError("Choisissez une réponse avant de poursuivre.")
        correct = selected == str(step.get('correct_answer', ''))
        points = int(step.get('points', 1)) if correct else 0
        result = {
            'step': step_index,
            'answer': selected,
            'correct': correct,
            'points_earned': points,
            'max_points': int(step.get('points', 1)),
            'feedback': str(step.get('explanation', '')),
        }
    elif not (content or '').strip():
        raise SimulationError("Saisissez une contribution avant de poursuivre.")

    payload = {'answer': selected} if result else {}
    if result:
        payload.update(result)
        context = dict(session.context or {})
        answers = dict(context.get('answers', {}))
        answers[str(step_index)] = result
        context['answers'] = answers
        context['score'] = sum(int(item.get('points_earned', 0)) for item in answers.values())
        session.context = context
    _log(
        session,
        user,
        'ANSWER' if choices else 'SUBMIT',
        step_index=step_index,
        content=(content or '').strip(),
        payload=payload,
    )

    session.current_step = step_index + 1
    update_fields = ['current_step', 'context', 'updated_at']
    if session.current_step >= session.step_count:
        session.status = SimulationSession.Status.COMPLETED
        session.completed_at = timezone.now()
        update_fields += ['status', 'completed_at']
        _log(session, user, 'COMPLETE')
    session.save(update_fields=update_fields)
    return session


@transaction.atomic
def complete_session(session: SimulationSession, user) -> SimulationSession:
    _require_facilitator(session, user)
    if session.status == SimulationSession.Status.COMPLETED:
        return session
    if session.status not in (
        SimulationSession.Status.LOBBY,
        SimulationSession.Status.RUNNING,
    ):
        raise SimulationError("Cette session ne peut plus être terminée.")
    session.status = SimulationSession.Status.COMPLETED
    session.completed_at = timezone.now()
    session.save(update_fields=['status', 'completed_at', 'updated_at'])
    _log(session, user, 'COMPLETE')
    return session


@transaction.atomic
def reset_session(session: SimulationSession, user) -> SimulationSession:
    _require_facilitator(session, user)
    session.actions.all().delete()
    session.current_step = 0
    session.context = {}
    session.completed_at = None
    session.status = (
        SimulationSession.Status.RUNNING
        if session.mode == SimulationSession.Mode.SOLO
        else SimulationSession.Status.LOBBY
    )
    session.save(
        update_fields=[
            'current_step',
            'context',
            'completed_at',
            'status',
            'updated_at',
        ]
    )
    _log(session, user, 'RESET')
    return session
