"""Recette SC-IT : invitations explicites, périmètres WG et pièces privées."""
import hashlib
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APIClient

from apps.documents.models import GroupDocument
from apps.governance.models import Affectation
from apps.meetings.models import Reunion, ReunionParticipant

pytestmark = pytest.mark.django_db


@pytest.fixture
def actors(expert_factory, user_factory, ctm_factory, wg_factory, settings, tmp_path):
    settings.GROUP_DOCUMENT_ROOT = tmp_path / 'private'
    sc = ctm_factory()
    a, b = wg_factory(ctm=sc), wg_factory(ctm=sc)
    experts = [expert_factory(user=user_factory(username=f'scit-{i}', is_expert=True)) for i in range(4)]
    president, secretary, one, two = experts
    sc.scientific_president = president
    sc.save()
    a.secretary = secretary
    a.save()
    for expert, group in [(president, None), (secretary, a), (one, a), (two, b)]:
        Affectation.objects.create(expert=expert, ctm=sc, wg=group)
    return sc, a, b, president, secretary, one, two


def test_plenary_invitee_can_return_but_outsider_cannot(actors, client):
    sc, a, b, president, secretary, one, two = actors
    meeting = Reunion.objects.create(type='ASSEMBLEE', titre='Recette plénière', mode='SALLE', date=timezone.now(), organisateur=secretary)
    ReunionParticipant.objects.create(reunion=meeting, expert=one, peut_parler=True, peut_video=True)
    client.force_login(one.user)
    assert 'Recette plénière' in client.get('/meeting/').content.decode()
    assert client.get(f'/meeting/{meeting.pk}/').context['peut_rejoindre']
    assert client.get(f'/app/salle/{meeting.pk}/').status_code == 200
    # Deux délivrances successives : retour dans la même salle autorisée.
    with patch('api.v1.meetings.views.generate_join_token', return_value={'url':'wss://example.invalid', 'token':'fictif', 'room_name':'same-room'}):
        for _ in range(2):
            assert client.post(f'/api/v1/reunions/{meeting.pk}/rejoindre/').status_code == 200
    client.force_login(two.user)
    assert client.post(f'/api/v1/reunions/{meeting.pk}/rejoindre/').status_code == 404


def test_group_schedule_now_and_role_boundaries(actors):
    sc, a, b, president, secretary, one, two = actors
    api = APIClient()
    for actor in [president, one, two]:
        api.force_authenticate(actor.user)
        assert not api.get('/api/v1/reunions/capabilities/').data['can_plan']
        assert api.post('/api/v1/reunions/', {'type':'WG','titre':'Refus','wg':a.pk,'mode':'SALLE','commencer_maintenant':True}, format='json').status_code == 403
    api.force_authenticate(secretary.user)
    for immediate in [False, True]:
        payload = {'type':'WG', 'titre':'Recette WG', 'wg':a.pk, 'mode':'SALLE', 'commencer_maintenant':immediate}
        if not immediate:
            payload['date'] = (timezone.now() + timedelta(days=1)).isoformat()
        response = api.post('/api/v1/reunions/', payload, format='json')
        assert response.status_code == 201, response.data
        pk = response.data['id']
        meeting = Reunion.objects.get(pk=pk)
        assert meeting.participants.filter(expert=one).exists()
        assert not meeting.participants.filter(expert=two).exists()
        api.force_authenticate(one.user)
        detail = api.get(f'/api/v1/reunions/{pk}/')
        assert detail.status_code == 200
        assert detail.data['join_availability']['can_join'] is immediate
        api.force_authenticate(two.user)
        assert api.get(f'/api/v1/reunions/{pk}/').status_code == 404
        api.force_authenticate(secretary.user)
    assert api.post('/api/v1/reunions/', {'type':'WG','titre':'Hors groupe','wg':b.pk,'mode':'SALLE','commencer_maintenant':True}, format='json').status_code == 403


def test_group_document_round_trip_and_other_group_denied(actors, client):
    sc, a, b, president, secretary, one, two = actors
    content = b'%PDF-1.4\nRecette SC-IT - document de travail\n%%EOF'
    client.force_login(one.user)
    response = client.post(f'/wgs/{a.pk}/travail/', {'title':'Document témoin', 'file':SimpleUploadedFile('temoin.pdf', content, content_type='application/pdf')})
    assert response.status_code == 302
    document = GroupDocument.objects.get()
    assert document.sha256 == hashlib.sha256(content).hexdigest()
    for actor in [secretary, president]:
        client.force_login(actor.user)
        page = client.get(f'/wgs/{a.pk}/travail/')
        assert 'Document témoin' in page.content.decode()
        downloaded = client.get(f'/group-documents/{document.pk}/download/')
        assert downloaded.status_code == 200
        assert b''.join(downloaded.streaming_content) == content
        assert 'no-store' in downloaded['Cache-Control']
    client.force_login(two.user)
    assert client.get(f'/wgs/{a.pk}/travail/').status_code == 403
    assert client.get(f'/group-documents/{document.pk}/download/').status_code == 404
    client.force_login(president.user)
    assert client.post(f'/wgs/{a.pk}/travail/', {'title':'Hors droit'}).status_code == 403


def test_upload_failure_is_explained_and_does_not_create_document(actors, client):
    sc, a, b, president, secretary, one, two = actors
    client.force_login(one.user)
    for name, data, expected in [('faux.pdf', b'<html>incorrect</html>', 'Format refusé'), ('vide.txt', b'', 'vide')]:
        response = client.post(f'/wgs/{a.pk}/travail/', {'title':'Refus', 'file':SimpleUploadedFile(name, data)})
        assert response.status_code == 400
        assert expected in response.content.decode()
    with patch('web.group_workspace_views.save_upload', side_effect=OSError('disk unavailable')):
        response = client.post(f'/wgs/{a.pk}/travail/', {'title':'Échec', 'file':SimpleUploadedFile('piece.txt', b'texte')})
        assert response.status_code == 400
        assert 'Le dépôt a échoué' in response.content.decode()
    assert not GroupDocument.objects.exists()
