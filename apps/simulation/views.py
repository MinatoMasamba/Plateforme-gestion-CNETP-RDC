"""Vues de l'app de simulation et d'entraînement des experts."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import services
from .models import SimulationScenario, SimulationSession
from .services import SimulationError

LOGIN = {'login_url': 'web:user_login'}


def _user_sessions(user):
    return (
        SimulationSession.objects
        .filter(Q(participants__user=user) | Q(facilitator=user))
        .select_related('scenario')
        .distinct()
    )


def _get_session_or_403(request, pk):
    session = get_object_or_404(
        SimulationSession.objects.select_related('scenario'),
        pk=pk,
    )
    if not (session.is_member(request.user) or getattr(request.user, 'is_staff', False)):
        raise PermissionDenied("Vous ne participez pas à cette session.")
    return session


@login_required(**LOGIN)
def home(request):
    scenarios = SimulationScenario.objects.filter(is_active=True)
    recent_sessions = _user_sessions(request.user)[:5]
    return render(
        request,
        'simulation/home.html',
        {
            'scenarios': scenarios,
            'recent_sessions': recent_sessions,
        },
    )


@login_required(**LOGIN)
@require_POST
def start_solo(request, scenario_id):
    scenario = get_object_or_404(
        SimulationScenario, pk=scenario_id, is_active=True,
    )
    try:
        session = services.create_solo_session(scenario, request.user)
    except SimulationError as exc:
        messages.error(request, str(exc))
        return redirect('simulation:home')
    return redirect('simulation:play', pk=session.pk)


@login_required(**LOGIN)
@require_POST
def create_team(request, scenario_id):
    scenario = get_object_or_404(
        SimulationScenario, pk=scenario_id, is_active=True,
    )
    try:
        session = services.create_team_session(scenario, request.user)
    except SimulationError as exc:
        messages.error(request, str(exc))
        return redirect('simulation:home')
    return redirect('simulation:lobby', pk=session.pk)


@login_required(**LOGIN)
def join_team(request):
    if request.method == 'POST':
        try:
            session = services.join_team_session(
                request.POST.get('join_code', ''), request.user,
            )
        except SimulationError as exc:
            messages.error(request, str(exc))
        else:
            return redirect('simulation:lobby', pk=session.pk)
    return render(request, 'simulation/join.html')


@login_required(**LOGIN)
def lobby(request, pk):
    session = _get_session_or_403(request, pk)
    if session.status == SimulationSession.Status.RUNNING:
        return redirect('simulation:play', pk=session.pk)
    if session.status == SimulationSession.Status.COMPLETED:
        return redirect('simulation:play', pk=session.pk)
    return render(
        request,
        'simulation/lobby.html',
        {
            'session': session,
            'participants': session.participants.select_related('user'),
            'is_facilitator': session.is_facilitator(request.user),
        },
    )


@login_required(**LOGIN)
def play(request, pk):
    session = _get_session_or_403(request, pk)
    if session.status == SimulationSession.Status.LOBBY:
        return redirect('simulation:lobby', pk=session.pk)
    return render(
        request,
        'simulation/play.html',
        {
            'session': session,
            'scenario': session.scenario,
            'steps': session.scenario.steps or [],
            'current_step': session.current_step_definition,
            'actions': session.actions.select_related('user').order_by('created_at'),
            'participants': session.participants.select_related('user'),
            'is_facilitator': session.is_facilitator(request.user),
            'last_feedback': session.last_feedback,
        },
    )


@login_required(**LOGIN)
@require_POST
def start(request, pk):
    session = _get_session_or_403(request, pk)
    try:
        services.start_session(session, request.user)
    except SimulationError as exc:
        messages.error(request, str(exc))
    return redirect('simulation:play', pk=session.pk)


@login_required(**LOGIN)
@require_POST
def submit_step(request, pk):
    session = _get_session_or_403(request, pk)
    try:
        services.submit_step(
            session,
            request.user,
            request.POST.get('content', ''),
            request.POST.get('answer'),
        )
    except SimulationError as exc:
        messages.error(request, str(exc))
    else:
        action = session.actions.filter(action__in=['ANSWER', 'SUBMIT']).last()
        if action and action.action == 'ANSWER':
            messages.success(
                request,
                'Bonne réponse.' if action.payload.get('correct') else 'Réponse enregistrée. Consultez le retour pédagogique.',
            )
        else:
            messages.success(request, 'Étape enregistrée.')
    return redirect('simulation:play', pk=session.pk)


@login_required(**LOGIN)
@require_POST
def complete(request, pk):
    session = _get_session_or_403(request, pk)
    try:
        services.complete_session(session, request.user)
    except SimulationError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, 'Session terminée.')
    return redirect('simulation:play', pk=session.pk)


@login_required(**LOGIN)
@require_POST
def reset(request, pk):
    session = _get_session_or_403(request, pk)
    try:
        services.reset_session(session, request.user)
    except SimulationError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, 'Session réinitialisée.')
    return redirect('simulation:play', pk=session.pk)


@login_required(**LOGIN)
def history(request):
    sessions = _user_sessions(request.user)
    return render(
        request,
        'simulation/history.html',
        {'sessions': sessions},
    )
