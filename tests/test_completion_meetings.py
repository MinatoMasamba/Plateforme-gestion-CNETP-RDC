"""Régressions du parcours création, convocation et accès à la salle."""
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.governance.models import Affectation
from apps.meetings.models import Presence, Reunion, ReunionParticipant


@pytest.fixture
def meeting_actors(expert_factory, user_factory, ctm_factory, wg_factory):
    manager = expert_factory(user=user_factory(username='meeting-manager'))
    outsider = expert_factory(user=user_factory(username='meeting-outsider'))
    staff = expert_factory(user=user_factory(username='meeting-staff', is_ctc_staff=True))
    ctm = ctm_factory()
    group = wg_factory(ctm=ctm)
    ctm.secretary = manager
    ctm.save(update_fields=['secretary'])
    Affectation.objects.create(expert=manager, ctm=ctm, wg=group)
    return manager, outsider, staff, ctm, group


@pytest.mark.django_db
def test_create_and_join_now_invites_organizer_without_affectation(meeting_actors):
    _, _, staff, _, _ = meeting_actors
    api = APIClient()
    api.force_authenticate(staff.user)
    response = api.post('/api/v1/reunions/', {
        'type': 'CTC', 'titre': 'Séance immédiate de recette',
        'mode': 'SALLE', 'commencer_maintenant': True,
    }, format='json')
    assert response.status_code == 201, response.data
    meeting = Reunion.objects.get(pk=response.data['id'])
    assert abs((meeting.date - timezone.now()).total_seconds()) < 10
    assert meeting.room_name
    assert ReunionParticipant.objects.filter(reunion=meeting, expert=staff).exists()
    assert Presence.objects.filter(reunion=meeting, expert=staff, status='ABSENT').exists()
    assert response.data['capabilities']['can_join'] is True
    with patch('api.v1.meetings.views.generate_join_token', return_value={'url': 'wss://video.example.invalid', 'token': 'synthetic', 'room_name': meeting.room_name}):
        joined = api.post(f'/api/v1/reunions/{meeting.pk}/rejoindre/')
    assert joined.status_code == 200, joined.data


@pytest.mark.django_db
def test_planned_meeting_keeps_schedule_and_explains_join_window(meeting_actors, client):
    manager, _, _, _, group = meeting_actors
    api = APIClient()
    api.force_authenticate(manager.user)
    date = timezone.now() + timedelta(hours=2)
    created = api.post('/api/v1/reunions/', {
        'type': 'WG', 'titre': 'Séance planifiée de recette', 'wg': group.pk,
        'mode': 'SALLE', 'date': date.isoformat(),
    }, format='json')
    assert created.status_code == 201, created.data
    assert created.data['capabilities']['can_join'] is False
    assert api.post(f"/api/v1/reunions/{created.data['id']}/rejoindre/").status_code == 400
    client.force_login(manager.user)
    details = client.get(f"/meeting/{created.data['id']}/")
    assert details.status_code == 200
    assert details.context['peut_rejoindre'] is False
    assert 'ouvre' in details.context['join_unavailable_reason'].lower()


@pytest.mark.django_db
def test_non_manager_cannot_create_meeting(meeting_actors):
    _, outsider, _, _, group = meeting_actors
    api = APIClient()
    api.force_authenticate(outsider.user)
    response = api.post('/api/v1/reunions/', {
        'type': 'WG', 'titre': 'Interdite', 'wg': group.pk,
        'mode': 'SALLE', 'commencer_maintenant': True,
    }, format='json')
    assert response.status_code == 403
    assert not Reunion.objects.exists()
    assert api.get('/api/v1/reunions/capabilities/').data['can_plan'] is False


@pytest.mark.django_db
def test_officer_cannot_create_pilotage_by_attaching_owned_ctm(meeting_actors):
    manager, _, _, ctm, _ = meeting_actors
    api = APIClient()
    api.force_authenticate(manager.user)
    response = api.post('/api/v1/reunions/', {
        'type': 'PILOTAGE', 'titre': 'Hors habilitation', 'ctm': ctm.pk,
        'mode': 'SALLE', 'commencer_maintenant': True,
    }, format='json')
    assert response.status_code == 403
    assert not Reunion.objects.exists()
    values = {row['value'] for row in api.get('/api/v1/reunions/capabilities/').data['types']}
    assert values == {'CTM', 'WG'}


@pytest.mark.django_db
@pytest.mark.parametrize('payload,error', [
    ({'type': 'WG', 'mode': 'SALLE', 'commencer_maintenant': True}, 'wg'),
    ({'type': 'CTM', 'mode': 'SALLE', 'commencer_maintenant': True}, 'ctm'),
    ({'type': 'CTC', 'mode': 'PRESENTIEL', 'commencer_maintenant': True}, 'mode'),
    ({'type': 'CTC', 'mode': 'SALLE'}, 'date'),
    ({'type': 'CTC', 'mode': 'EXTERNE', 'date': '2099-01-01T12:00:00Z'}, 'lien_reunion_virtuelle'),
])
def test_invalid_creation_has_no_partial_meeting(meeting_actors, payload, error):
    _, _, staff, _, _ = meeting_actors
    api = APIClient()
    api.force_authenticate(staff.user)
    response = api.post('/api/v1/reunions/', {'titre': 'Incomplète', **payload}, format='json')
    assert response.status_code == 400, response.data
    assert error in response.data
    assert not Reunion.objects.exists()


@pytest.mark.django_db
def test_organizer_sees_meeting_without_legacy_invitation(meeting_actors, client):
    manager, _, _, _, _ = meeting_actors
    meeting = Reunion.objects.create(type='CTC', titre='Réunion historique organisée',
        date=timezone.now() + timedelta(minutes=5), organisateur=manager, mode='SALLE')
    client.force_login(manager.user)
    response = client.get('/meeting/')
    assert response.status_code == 200
    assert meeting in response.context['upcoming']
    details = client.get(f'/meeting/{meeting.pk}/')
    assert details.status_code == 200
    assert details.context['peut_rejoindre'] is False
    assert not ReunionParticipant.objects.filter(reunion=meeting).exists()


@pytest.mark.django_db
def test_excluded_or_early_participant_cannot_open_room_page(meeting_actors, client):
    manager, _, _, _, _ = meeting_actors
    meeting = Reunion.objects.create(type='CTC', titre='Salle restreinte',
        date=timezone.now() + timedelta(hours=2), organisateur=manager, mode='SALLE')
    participant = ReunionParticipant.objects.create(reunion=meeting, expert=manager)
    client.force_login(manager.user)
    response = client.get(f'/app/salle/{meeting.pk}/')
    assert response.status_code == 302
    assert response.url.endswith(f'/meeting/{meeting.pk}/')
    meeting.date = timezone.now()
    meeting.save(update_fields=['date'])
    participant.exclu_jusqua = timezone.now() + timedelta(minutes=5)
    participant.save(update_fields=['exclu_jusqua'])
    details = client.get(f'/meeting/{meeting.pk}/')
    assert details.context['peut_rejoindre'] is False
    assert 'exclu' in details.context['join_unavailable_reason'].lower()


@pytest.mark.django_db
def test_invitation_candidates_are_scoped_and_require_manager(meeting_actors):
    manager, outsider, staff, _, _ = meeting_actors
    from apps.governance.models import CTCMembership, TechnicalCell
    from apps.mobileapp.models import Notification
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(name='Cellule fictive'), expert=manager, role='EXECUTIVE')
    meeting = Reunion.objects.create(type='CTC', titre='Invitation explicite de recette',
        date=timezone.now() + timedelta(minutes=5), organisateur=staff, mode='SALLE')
    ReunionParticipant.objects.create(reunion=meeting, expert=staff)
    api = APIClient()
    api.force_authenticate(staff.user)
    response = api.get(f'/api/v1/reunions/{meeting.pk}/invitation-candidates/')
    assert response.status_code == 200, response.data
    ids = {row['id'] for row in response.data['results']}
    assert manager.pk in ids and outsider.pk not in ids
    assert all('email' not in row for row in response.data['results'])
    invited = api.post(f'/api/v1/reunions/{meeting.pk}/participants/', {'expert': manager.pk}, format='json')
    assert invited.status_code == 201, invited.data
    assert Notification.objects.filter(user=manager.user, data__reunion_id=str(meeting.pk)).exists()
    api.force_authenticate(manager.user)
    assert api.get(f'/api/v1/reunions/{meeting.pk}/invitation-candidates/').status_code == 403
