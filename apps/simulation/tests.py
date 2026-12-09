import pathlib

import pytest
from django.urls import reverse

from apps.core.models import User

from . import services
from .models import (
    SimulationAction,
    SimulationParticipant,
    SimulationScenario,
    SimulationSession,
)


@pytest.fixture
def scenario(db):
    return SimulationScenario.objects.create(
        code='test-scenario',
        title='Scénario de test',
        description='Test',
        max_team_size=2,
        steps=[
            {'title': 'Étape 1', 'instruction': 'Première action'},
            {'title': 'Étape 2', 'instruction': 'Deuxième action'},
        ],
    )


@pytest.fixture
def users(db):
    facilitator = User.objects.create_user(
        username='facilitateur@example.cd',
        email='facilitateur@example.cd',
        password='secret12345',
    )
    member = User.objects.create_user(
        username='membre@example.cd',
        email='membre@example.cd',
        password='secret12345',
    )
    outsider = User.objects.create_user(
        username='externe@example.cd',
        email='externe@example.cd',
        password='secret12345',
    )
    return facilitator, member, outsider


def test_create_solo_session_starts_running(scenario, users):
    facilitator, _member, _outsider = users
    session = services.create_solo_session(scenario, facilitator)
    assert session.status == SimulationSession.Status.RUNNING
    assert session.started_at is not None
    assert session.participants.filter(user=facilitator).exists()
    assert session.actions.filter(action='START').exists()


def test_submit_steps_progresses_and_completes(scenario, users):
    facilitator, _member, _outsider = users
    session = services.create_solo_session(scenario, facilitator)

    services.submit_step(session, facilitator, 'Réponse 1')
    session.refresh_from_db()
    assert session.current_step == 1
    assert session.status == SimulationSession.Status.RUNNING

    services.submit_step(session, facilitator, 'Réponse 2')
    session.refresh_from_db()
    assert session.current_step == 2
    assert session.status == SimulationSession.Status.COMPLETED
    assert session.completed_at is not None
    assert session.actions.filter(action='SUBMIT').count() == 2


def test_team_session_join_and_start(scenario, users):
    facilitator, member, outsider = users
    session = services.create_team_session(scenario, facilitator)
    assert session.status == SimulationSession.Status.LOBBY
    assert len(session.join_code) == 6

    joined = services.join_team_session(session.join_code.lower(), member)
    assert joined.pk == session.pk
    assert SimulationParticipant.objects.filter(session=session, user=member).exists()

    services.start_session(session, facilitator)
    session.refresh_from_db()
    assert session.status == SimulationSession.Status.RUNNING


def test_team_capacity_is_enforced(scenario, users):
    facilitator, member, outsider = users
    session = services.create_team_session(scenario, facilitator)
    services.join_team_session(session.join_code, member)

    with pytest.raises(services.SimulationError):
        services.join_team_session(session.join_code, outsider)


def test_only_facilitator_can_start(scenario, users):
    facilitator, member, _outsider = users
    session = services.create_team_session(scenario, facilitator)
    services.join_team_session(session.join_code, member)

    with pytest.raises(services.SimulationError):
        services.start_session(session, member)


def test_non_member_cannot_open_session(client, scenario, users):
    facilitator, _member, outsider = users
    session = services.create_solo_session(scenario, facilitator)
    client.force_login(outsider)
    response = client.get(reverse('simulation:play', args=[session.pk]))
    assert response.status_code == 403


def test_member_can_open_session(client, scenario, users):
    facilitator, _member, _outsider = users
    session = services.create_solo_session(scenario, facilitator)
    client.force_login(facilitator)
    response = client.get(reverse('simulation:play', args=[session.pk]))
    assert response.status_code == 200
    assert b'cne-opening-animation' not in response.content


def test_home_includes_opening_animation(client, scenario, users):
    facilitator, _member, _outsider = users
    client.force_login(facilitator)
    response = client.get(reverse('simulation:home'))
    assert response.status_code == 200
    assert b'cne-opening-animation' in response.content


def test_animation_template_file_exists():
    path = (
        pathlib.Path(__file__).parent
        / 'templates' / 'simulation' / 'animation_ouverture_CNE_ITP.html'
    )
    assert path.is_file()


def test_seed_command_creates_scenarios(db):
    from django.core.management import call_command

    call_command('seed_simulations', verbosity=0)
    assert SimulationScenario.objects.filter(is_active=True).count() >= 4
