from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import User
from apps.experts.models import Expert, Structure
from apps.governance.models import CTM, WG
from apps.meetings.models import Reunion, ReunionVote
from apps.meetings.services.votes import apply_reunion_votes_to_norme
from apps.norms.models import Norme, NormeVote


def _user(username):
    return User.objects.create_user(
        username=username, email=f'{username}@cnetp.cd', password='secret12345',
    )


def _expert(username, structure):
    return Expert.objects.create(
        user=_user(username), structure=structure, status='ACTIVE',
    )


@pytest.fixture
def contexte(db):
    structure = Structure.objects.create(
        name='Structure vote', acronym='SVT', category='ADMIN',
    )
    ctm = CTM.objects.create(name='CTM vote', number=7, description='CTM de test')
    wg = WG.objects.create(ctm=ctm, name='GT vote', number=1)
    manager = _expert('vote_manager', structure)
    voter = _expert('vote_expert', structure)
    return structure, ctm, wg, manager, voter


def _norme(ctm, wg, reference, status='DRAFT'):
    return Norme.objects.create(
        title=f'Norme {reference}',
        reference_number=reference,
        description='Projet de norme pour test de vote.',
        ctm=ctm,
        wg=wg,
        status=status,
    )


def _reunion(ctm, wg, manager, norme=None, type_='WG', status='COMPLETED'):
    return Reunion.objects.create(
        type=type_,
        titre='Réunion de vote',
        ctm=ctm,
        wg=wg,
        norme=norme,
        date=timezone.now() + timedelta(minutes=5),
        mode='PRESENTIEL',
        status=status,
        organisateur=manager,
    )


@pytest.mark.django_db
def test_vote_reunion_est_conserve_sans_decision_institutionnelle(contexte):
    _structure, ctm, wg, manager, voter = contexte
    norme = _norme(ctm, wg, 'REF-VOTE-1')
    reunion = _reunion(ctm, wg, manager, norme=norme)
    ReunionVote.objects.create(reunion=reunion, expert=voter, choix='POUR')

    applied = apply_reunion_votes_to_norme(reunion)

    norme.refresh_from_db()
    reunion.refresh_from_db()
    assert applied == norme
    assert reunion.norme_id == norme.id
    assert norme.status == 'DRAFT'
    assert NormeVote.objects.get(norme=norme, voter=voter).vote == 'FOR'


@pytest.mark.django_db
def test_norme_explicite_prime_sur_la_resolution_automatique(contexte):
    _structure, ctm, wg, manager, voter = contexte
    autre = _norme(ctm, wg, 'REF-VOTE-2A')
    cible = _norme(ctm, wg, 'REF-VOTE-2B')
    reunion = _reunion(ctm, wg, manager, norme=cible)
    ReunionVote.objects.create(reunion=reunion, expert=voter, choix='POUR')

    apply_reunion_votes_to_norme(reunion)

    autre.refresh_from_db()
    cible.refresh_from_db()
    assert cible.status == 'DRAFT'
    assert autre.status == 'DRAFT'


@pytest.mark.django_db
def test_ambiguite_ne_modifie_aucune_norme(contexte):
    _structure, ctm, wg, manager, voter = contexte
    premiere = _norme(ctm, wg, 'REF-VOTE-3A')
    seconde = _norme(ctm, wg, 'REF-VOTE-3B')
    reunion = _reunion(ctm, wg, manager)
    ReunionVote.objects.create(reunion=reunion, expert=voter, choix='POUR')

    applied = apply_reunion_votes_to_norme(reunion)

    premiere.refresh_from_db()
    seconde.refresh_from_db()
    reunion.refresh_from_db()
    assert applied is None
    assert reunion.norme_id is None
    assert premiere.status == 'DRAFT'
    assert seconde.status == 'DRAFT'
    assert NormeVote.objects.count() == 0


@pytest.mark.django_db
def test_cloture_api_applique_les_votes_a_la_norme(contexte):
    _structure, ctm, wg, manager, voter = contexte
    norme = _norme(ctm, wg, 'REF-VOTE-5')
    reunion = _reunion(ctm, wg, manager, norme=norme, status='IN_PROGRESS')
    ReunionVote.objects.create(reunion=reunion, expert=voter, choix='POUR')
    client = APIClient()
    client.force_authenticate(manager.user)

    response = client.post(f'/api/v1/reunions/{reunion.pk}/close/')

    assert response.status_code in (200, 201)
    norme.refresh_from_db()
    reunion.refresh_from_db()
    assert reunion.status == 'COMPLETED'
    assert reunion.norme_id == norme.id
    assert norme.status == 'DRAFT'
    assert NormeVote.objects.get(norme=norme, voter=voter).vote == 'FOR'


@pytest.mark.django_db
def test_majorite_contre_ne_promeut_pas(contexte):
    _structure, ctm, wg, manager, voter = contexte
    norme = _norme(ctm, wg, 'REF-VOTE-4')
    reunion = _reunion(ctm, wg, manager, norme=norme)
    ReunionVote.objects.create(reunion=reunion, expert=voter, choix='CONTRE')

    apply_reunion_votes_to_norme(reunion)

    norme.refresh_from_db()
    assert norme.status == 'DRAFT'
    assert NormeVote.objects.get(norme=norme, voter=voter).vote == 'AGAINST'
