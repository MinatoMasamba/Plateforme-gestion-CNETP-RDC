import pytest
from django.urls import reverse

from apps.core.models import User
from apps.experts.models import Expert, Structure
from apps.governance.models import Affectation, CTM, WG


@pytest.fixture
def registration_context(db):
    structure = Structure.objects.create(
        name='Institut National du Bâtiment et des Travaux Publics',
        acronym='INBTP',
        category='ACAD',
    )
    ctm = CTM.objects.create(
        name='Sous-commission Structures',
        number=1,
        description='Sous-commission de test',
    )
    wg = WG.objects.create(ctm=ctm, name='Groupe Structures Béton', number=1)
    return structure, ctm, wg


def _payload(structure, ctm=None, wg=None, email='nouvel.expert@example.cd'):
    data = {
        'first_name': 'Nouvel',
        'last_name': 'Expert',
        'email': email,
        'password': 'MotDePasse123',
        'password_confirm': 'MotDePasse123',
        'structure': structure.pk,
    }
    if ctm is not None:
        data['ctm'] = ctm.pk
    if wg is not None:
        data['wg'] = wg.pk
    return data


@pytest.mark.django_db
def test_registration_persists_selected_ctm_and_affectation(client, registration_context):
    structure, ctm, wg = registration_context

    response = client.post(
        reverse('web:expert_registration'),
        _payload(structure, ctm=ctm, wg=wg),
    )

    assert response.status_code == 302
    user = User.objects.get(email='nouvel.expert@example.cd')
    expert = Expert.objects.get(user=user)
    assert expert.ctm_id == ctm.pk
    assert expert.status == 'PENDING'
    affectation = Affectation.objects.get(expert=expert)
    assert affectation.ctm_id == ctm.pk
    assert affectation.wg_id == wg.pk


@pytest.mark.django_db
def test_registration_persists_ctm_without_working_group(client, registration_context):
    structure, ctm, _wg = registration_context

    response = client.post(
        reverse('web:expert_registration'),
        _payload(structure, ctm=ctm, email='sans.wg@example.cd'),
    )

    assert response.status_code == 302
    expert = Expert.objects.get(user__email='sans.wg@example.cd')
    assert expert.ctm_id == ctm.pk
    assert not Affectation.objects.filter(expert=expert).exists()


@pytest.mark.django_db
def test_registration_without_ctm_still_works(client, registration_context):
    structure, _ctm, _wg = registration_context

    response = client.post(
        reverse('web:expert_registration'),
        _payload(structure, email='sans.ctm@example.cd'),
    )

    assert response.status_code == 302
    expert = Expert.objects.get(user__email='sans.ctm@example.cd')
    assert expert.ctm_id is None
