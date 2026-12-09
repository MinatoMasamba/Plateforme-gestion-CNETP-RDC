"""Dirigeants : convocation dans le périmètre enregistré, sans rôle autoproclamé."""
from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.governance.models import Affectation, ComitePilotage, PilotageMembreship, TechnicalCell
from apps.governance.phoenix_models import OrganisationVersion, Organe, PosteOrganisation, MandatOrganisation
from apps.meetings.models import Reunion, ReunionParticipant

pytestmark = pytest.mark.django_db


def post(api, **values):
    return api.post('/api/v1/reunions/', {'titre': 'Recette dirigeant', 'mode': 'SALLE', 'commencer_maintenant': True, **values}, format='json')


@pytest.mark.parametrize('level,field', [('ctm', 'scientific_president'), ('ctm', 'secretary'), ('ctm', 'rapporteur'), ('wg', 'president'), ('wg', 'secretary'), ('wg', 'rapporteur')])
def test_each_designated_officer_can_create_without_affectation_and_stays_scoped(expert_factory, ctm_factory, wg_factory, level, field):
    leader = expert_factory()
    ctm, other = ctm_factory(), ctm_factory()
    group, outsider = wg_factory(ctm=ctm), wg_factory(ctm=other)
    target = ctm if level == 'ctm' else group
    setattr(target, field, leader); target.save(update_fields=[field])
    assert not Affectation.objects.filter(expert=leader).exists()
    api = APIClient(); api.force_authenticate(leader.user)
    caps = api.get('/api/v1/reunions/capabilities/').data
    assert caps['can_plan'] is True
    assert {x['id'] for x in caps['workgroups']} == {group.pk}
    assert caps['can_plan_ctm_ids'] == ([ctm.pk] if level == 'ctm' else [])
    created = post(api, type='WG', wg=group.pk)
    assert created.status_code == 201, created.data
    invitation = ReunionParticipant.objects.get(reunion_id=created.data['id'], expert=leader)
    assert invitation.role == {'scientific_president': 'PRESIDENT', 'president': 'PRESIDENT', 'secretary': 'SECRETAIRE', 'rapporteur': 'RAPPORTEUR'}[field]
    assert api.get(f"/api/v1/reunions/{created.data['id']}/").data['capabilities']['can_manage'] is True
    assert post(api, type='WG', wg=outsider.pk).status_code == 403
    assert post(api, type='CTM', ctm=other.pk).status_code == 403
    assert post(api, type='PILOTAGE', ctm=ctm.pk).status_code == 403
    ct = post(api, type='CTM', ctm=ctm.pk)
    assert ct.status_code == (201 if level == 'ctm' else 403), ct.data


@pytest.mark.parametrize('field', ['president', 'vice_president', 'secretary', 'rapporteur'])
def test_pilotage_bureau_can_convene_pilotage_but_not_an_unrelated_sc(expert_factory, ctm_factory, field):
    leader = expert_factory()
    ComitePilotage.objects.create(**{field: leader})
    api = APIClient(); api.force_authenticate(leader.user)
    caps = api.get('/api/v1/reunions/capabilities/').data
    assert {x['value'] for x in caps['types']} == {'PILOTAGE', 'ASSEMBLEE'}
    response = post(api, type='PILOTAGE')
    assert response.status_code == 201, response.data
    assert api.get(f"/api/v1/reunions/{response.data['id']}/").status_code == 200
    assert post(api, type='CTM', ctm=ctm_factory().pk).status_code == 403


@pytest.mark.parametrize('field', ['coordinator', 'vice_coordinator'])
def test_designated_ctc_coordination_can_convene_without_a_staff_flag(expert_factory, field):
    leader = expert_factory()
    TechnicalCell.objects.create(**{field: leader})
    api = APIClient(); api.force_authenticate(leader.user)
    response = post(api, type='CTC')
    assert response.status_code == 201, response.data


def test_a_selected_membership_label_does_not_grant_pilotage_creation(expert_factory):
    member = expert_factory()
    PilotageMembreship.objects.create(comite=ComitePilotage.objects.create(), expert=member, role='PRESIDENT')
    api = APIClient(); api.force_authenticate(member.user)
    assert api.get('/api/v1/reunions/capabilities/').data['can_plan'] is False
    assert post(api, type='PILOTAGE').status_code == 403


@pytest.mark.parametrize('organ,category,kind', [('ST', 'COORDINATION', 'CTC'), ('ST_POLE', 'POLE_HEAD', 'CTC'), ('COPIL', 'PRESIDENCY', 'PILOTAGE'), ('COPIL', 'SECRETARIAT', 'PILOTAGE')])
@pytest.mark.parametrize('expired', [False, True])
def test_only_current_confirmed_leadership_mandates_confer_creation(expert_factory, organ, category, kind, expired):
    leader = expert_factory()
    version = OrganisationVersion.objects.create(code='meeting-leaders', name='Recette', status='ACTIVE', source_document='Recette', activation_reference='Recette', gt_catalogue_reference='Recette', permissions_reference='Recette', circuit_reference='Recette')
    parent = Organe.objects.create(version=version, code='st-parent', type='ST', name='Secrétariat technique', source_reference='Recette') if organ == 'ST_POLE' else None
    body = Organe.objects.create(version=version, code='recette', type=organ, name='Recette', source_reference='Recette', parent=parent)
    post_record = PosteOrganisation.objects.create(organe=body, code='TEST-LEADER', category=category, title='Dirigeant confirmé', source_reference='Recette')
    MandatOrganisation.objects.create(expert=leader, poste=post_record, status='ACTIVE', function='Dirigeant confirmé', start_date=timezone.localdate()-timedelta(days=2), end_date=timezone.localdate()-timedelta(days=1) if expired else None, appointment_reference='ACTE-RECETTE')
    api = APIClient(); api.force_authenticate(leader.user)
    assert api.get('/api/v1/reunions/capabilities/').data['can_plan'] is (not expired)
    response = post(api, type=kind)
    assert response.status_code == (403 if expired else 201), response.data


def test_app_contains_one_responsive_planner_and_does_not_hide_it_from_presidents(client, expert_factory):
    expert = expert_factory()
    client.force_login(expert.user)
    response = client.get('/app/')
    assert response.status_code == 200
    text = response.content.decode()
    assert text.count('data-meeting-create') == 1
    assert 'id="app-meeting-dialog"' in text
    assert "classList.toggle('hidden', president)" not in text
    assert 'form-create-meet' not in text
