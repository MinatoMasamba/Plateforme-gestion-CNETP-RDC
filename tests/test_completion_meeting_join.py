"""Contrat commun liste/détail/mobile, sans accès LiveKit réel."""
from datetime import timedelta
from types import SimpleNamespace

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.meetings.models import ReunionParticipant
from apps.meetings.services.joining import join_availability
from tests.test_reunions_salle import _expert, _manager, _reunion


def test_join_window_and_reasons(settings):
    settings.REUNION_JOIN_WINDOW_MINUTES = 15
    now = timezone.now()
    meeting = SimpleNamespace(date=now + timedelta(minutes=15), mode='SALLE', status='PLANNED', cloture_salle=None)
    participant = SimpleNamespace(exclu_jusqua=None)
    assert join_availability(meeting, participant, now=now)['can_join']
    assert not join_availability(meeting, participant, now=now-timedelta(seconds=1))['can_join']
    for change in ({'mode': 'PRESENTIEL'}, {'status': 'COMPLETED'}, {'status': 'CANCELLED'}, {'cloture_salle': now-timedelta(seconds=1)}):
        blocked = SimpleNamespace(**(vars(meeting) | change))
        result = join_availability(blocked, participant, now=now)
        assert not result['can_join'] and result['reason']
    assert not join_availability(meeting, None, now=now)['can_join']
    participant.exclu_jusqua = now + timedelta(minutes=1)
    assert not join_availability(meeting, participant, now=now)['can_join']


@pytest.mark.django_db
def test_api_join_availability_and_publish_rights(monkeypatch, user_factory, ctm_factory, wg_factory):
    from apps.experts.models import Structure
    from api.v1.meetings import views
    structure = Structure.objects.create(name='Join availability', acronym='JAV', category='ADMIN')
    manager, _, wg = _manager(user_factory, ctm_factory, wg_factory, structure)
    invite = _expert(user_factory, 'join-invite', structure)
    outsider = _expert(user_factory, 'join-outsider', structure)
    meeting = _reunion(wg, manager)
    ReunionParticipant.objects.create(reunion=meeting, expert=invite, peut_parler=False, peut_video=False)
    monkeypatch.setattr(views, 'generate_join_token', lambda *args: {'url': 'wss://test.invalid', 'token': 'fictif'})
    client = APIClient()
    client.force_authenticate(invite.user)
    detail = client.get(f'/api/v1/reunions/{meeting.pk}/').data
    listing = client.get('/api/v1/reunions/').data
    entries = listing.get('results', listing) if isinstance(listing, dict) else listing
    availability = next(entry for entry in entries if entry['id'] == meeting.pk)['join_availability']
    assert availability == detail['join_availability']
    assert availability['can_join'] and detail['capabilities']['can_join']
    assert set(availability) == {'can_join', 'reason', 'opens_at'}
    response = client.post(f'/api/v1/reunions/{meeting.pk}/rejoindre/')
    assert response.status_code == 200
    assert response.data['peut_parler'] is False and response.data['peut_video'] is False
    meeting.date = timezone.now() + timedelta(hours=2)
    meeting.save(update_fields=['date'])
    assert not client.get(f'/api/v1/reunions/{meeting.pk}/').data['join_availability']['can_join']
    assert client.post(f'/api/v1/reunions/{meeting.pk}/rejoindre/').status_code == 400
    client.force_authenticate(outsider.user)
    assert client.get(f'/api/v1/reunions/{meeting.pk}/').status_code == 404
    assert client.post(f'/api/v1/reunions/{meeting.pk}/rejoindre/').status_code == 404


@pytest.mark.django_db
def test_web_lists_display_join_and_reason(client, user_factory, ctm_factory, wg_factory):
    from django.template.loader import render_to_string
    from django.test import RequestFactory
    from apps.experts.models import Structure
    structure = Structure.objects.create(name='Join UI', acronym='JUI', category='ADMIN')
    manager, _, wg = _manager(user_factory, ctm_factory, wg_factory, structure)
    meeting = _reunion(wg, manager)
    ReunionParticipant.objects.create(reunion=meeting, expert=manager)
    client.force_login(manager.user)
    # Route nommée : aucune dépendance à l'organisation des chemins publics.
    from django.urls import reverse
    response = client.get(reverse('web:meeting_list'))
    assert response.status_code == 200
    assert reverse('web:meeting_room', args=[meeting.pk]) in response.content.decode()
    request = RequestFactory().get('/')
    request.user = manager.user
    ctc = render_to_string('ctc/app/components/reunions_view.html', {'request': request, 'upcoming_meetings': [meeting]})
    assert '>Rejoindre</a>' in ctc
    meeting.date = timezone.now() + timedelta(hours=2)
    meeting.save(update_fields=['date'])
    response = client.get(reverse('web:meeting_list'))
    assert 'La salle ouvre le' in response.content.decode()
    assert reverse('web:meeting_room', args=[meeting.pk]) not in response.content.decode()
