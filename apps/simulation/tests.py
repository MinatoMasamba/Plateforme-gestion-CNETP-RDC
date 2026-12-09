import pathlib
from datetime import date

import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.core.models import User
from apps.experts.models import Expert, Structure
from apps.governance.models import Affectation, CTM, OriginStructure, WG
from apps.norms.models import Norme, NormeVote
from apps.payments.models import Cotisation, Paiement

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


def test_multiple_choice_answers_are_scored_with_feedback(scenario, users):
    scenario.steps = [
        {
            'title': 'Question',
            'instruction': 'Choisissez la réponse',
            'choices': [
                {'key': 'A', 'label': 'Mauvaise réponse'},
                {'key': 'B', 'label': 'Bonne réponse'},
            ],
            'correct_answer': 'B',
            'explanation': 'B est la réponse conforme.',
            'points': 3,
        },
    ]
    scenario.save(update_fields=['steps', 'updated_at'])
    facilitator, _member, _outsider = users
    session = services.create_solo_session(scenario, facilitator)

    services.submit_step(session, facilitator, 'Parce que B est tracée.', answer='B')
    session.refresh_from_db()
    assert session.score == 3
    assert session.max_score == 3
    assert session.score_percent == 100
    assert session.last_feedback['correct'] is True
    assert session.last_feedback['feedback'] == 'B est la réponse conforme.'
    assert session.actions.get(action='ANSWER').payload['answer'] == 'B'


def test_invalid_multiple_choice_does_not_advance(scenario, users):
    scenario.steps = [{
        'title': 'Question',
        'instruction': 'Choisissez',
        'choices': [{'key': 'A', 'label': 'Réponse A'}],
        'correct_answer': 'A',
    }]
    scenario.save(update_fields=['steps', 'updated_at'])
    facilitator, _member, _outsider = users
    session = services.create_solo_session(scenario, facilitator)

    with pytest.raises(services.SimulationError):
        services.submit_step(session, facilitator, '', answer='Z')
    session.refresh_from_db()
    assert session.current_step == 0
    assert session.actions.filter(action='ANSWER').count() == 0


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
    call_command('seed_simulations', verbosity=0)
    assert SimulationScenario.objects.filter(is_active=True).count() >= 4
    game = SimulationScenario.objects.get(code='parcours-circuit-complet')
    assert len(game.steps) == 14
    assert all(step['choices'] and step['correct_answer'] for step in game.steps)


@pytest.mark.django_db
def test_game_leaves_official_norm_affectation_vote_and_payment_untouched(users):
    facilitator, member, _outsider = users
    structure = Structure.objects.create(
        name="Structure officielle de test",
        acronym='OFF-TST',
        category='PUBLIC',
    )
    expert = Expert.objects.create(user=member, structure=structure, status='ACTIVE')
    ctm = CTM.objects.create(number=1, name='SC officielle test', description='test')
    wg = WG.objects.create(ctm=ctm, number=1, name='GT officiel test')
    norme = Norme.all_objects.create(
        title='Norme officielle protégée',
        reference_number='OFF-SIM-001',
        description='Ne doit pas changer',
        ctm=ctm,
        wg=wg,
        status='DRAFT',
    )
    vote = NormeVote.objects.create(
        norme=norme,
        voter=expert,
        vote='FOR',
        justification='Vote officiel inchangé',
    )
    cotisation = Cotisation.objects.create(
        structure=structure,
        annee=2099,
        montant='100.00',
        due_date=date(2099, 1, 31),
    )
    payment = Paiement.objects.create(
        cotisation=cotisation,
        montant='10.00',
        status='PENDING',
        methode_paiement='VIREMENT',
        payment_date=date(2099, 1, 2),
    )

    official_before = {
        'norme': (Norme.all_objects.count(), norme.title, norme.status),
        'affectation': Affectation.objects.count(),
        'vote': (NormeVote.objects.count(), vote.vote, vote.justification),
        'payment': (Paiement.objects.count(), str(payment.montant), payment.status),
    }

    call_command('seed_simulations', verbosity=0)
    game = SimulationScenario.objects.get(code='parcours-circuit-complet')
    session = services.create_solo_session(game, facilitator)
    for step in game.steps:
        services.submit_step(
            session,
            facilitator,
            'Réponse strictement pédagogique.',
            answer=step['correct_answer'],
        )

    norme.refresh_from_db()
    vote.refresh_from_db()
    payment.refresh_from_db()
    assert official_before == {
        'norme': (Norme.all_objects.count(), norme.title, norme.status),
        'affectation': Affectation.objects.count(),
        'vote': (NormeVote.objects.count(), vote.vote, vote.justification),
        'payment': (Paiement.objects.count(), str(payment.montant), payment.status),
    }


@pytest.mark.django_db
def test_acgt_is_an_origin_choice_without_implicit_ctc_rights():
    call_command('seed_official_structures', verbosity=0)
    from apps.governance.management.commands.load_cnetp_hierarchy import Command

    Command().create_structures()
    acgt = Structure.objects.get(acronym='ACGT')
    user = User.objects.create_user(username='acgt-choice@example.cd')
    expert = Expert.objects.create(user=user, structure=acgt, status='ACTIVE')

    from web.ctc_views import get_ctc_context

    assert acgt.name == 'Agence Congolaise des Grands Travaux'
    assert OriginStructure.objects.get(code='OFF-03').description == 'Agence Congolaise des Grands Travaux'
    assert get_ctc_context(expert) is None


@pytest.mark.django_db
def test_simulation_is_linked_from_expert_interface(client, users):
    facilitator, _member, _outsider = users
    structure = Structure.objects.create(name='Expert interface', acronym='EXP-UI', category='PUBLIC')
    Expert.objects.create(user=facilitator, structure=structure, status='ACTIVE')
    client.force_login(facilitator)

    response = client.get(reverse('web:app'))

    assert response.status_code == 200
    assert reverse('simulation:home').encode() in response.content


def test_simulation_is_linked_from_ctc_interface_template():
    template = pathlib.Path(__file__).parents[2] / 'templates' / 'ctc' / 'app' / 'components' / 'sidebar_module.html'
    assert "simulation:home" in template.read_text(encoding='utf-8')
