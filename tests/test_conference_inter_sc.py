import base64
import json
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.meetings.models import Conference, ConferenceAccess, ConferenceConnection, ConferenceSource, Reunion

pytestmark = pytest.mark.django_db


def test_conference_scope_lists_only_current_assignments(user_factory, expert_factory, ctm_factory, wg_factory):
    from apps.governance.models import Affectation
    from apps.meetings.conference_forms import ConferenceForm

    sc = ctm_factory()
    group = wg_factory(ctm=sc)
    current = expert_factory(user=user_factory(username='scope-current'))
    ended = expert_factory(user=user_factory(username='scope-ended'))
    future = expert_factory(user=user_factory(username='scope-future'))
    for expert, fields in [
        (current, {}), (ended, {'effective_to': timezone.localdate() - timedelta(days=1),
                             'effective_from': timezone.localdate() - timedelta(days=10)}),
        (future, {'effective_from': timezone.localdate() + timedelta(days=1)}),
    ]:
        Affectation.objects.create(expert=expert, ctm=sc, wg=group, **fields)
    data = ConferenceForm().scope_data()
    assert data['groups'][str(group.pk)] == str(sc.pk)
    assert data['members'][str(current.user_id)] == [{'sc': str(sc.pk), 'wg': str(group.pk)}]
    assert str(ended.user_id) not in data['members']
    assert str(future.user_id) not in data['members']


def test_scope_filters_do_not_automatically_invite_members(client, user_factory, expert_factory, ctm_factory, wg_factory):
    from apps.governance.models import Affectation

    admin = user_factory(is_staff=True, is_superuser=True)
    guest = expert_factory(user=user_factory(username='scope-guest'))
    sc = ctm_factory()
    group = wg_factory(ctm=sc)
    Affectation.objects.create(expert=guest, ctm=sc, wg=group)
    client.force_login(admin)
    url = reverse('console:conferences')
    response = client.get(url)
    assert response.status_code == 200
    assert 'id_sous_commissions' in response.content.decode()
    data = {'titre': 'Conférence filtrée', 'ordre_jour': 'Échanges',
            'date': (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M'),
            'sous_commissions': [sc.pk], 'groupes_travail': [group.pk]}
    assert client.post(url, data).status_code == 302
    conference = Conference.objects.get(reunion__titre=data['titre'])
    assert list(conference.accesses.values_list('user_id', flat=True)) == [admin.pk]
    assert not conference.reunion.participants.exists()
    data.update(titre='Invité explicite', experts=[guest.user_id])
    assert client.post(url, data).status_code == 302
    conference = Conference.objects.get(reunion__titre=data['titre'])
    assert conference.accesses.filter(user=guest.user, role='EXPERT').exists()


@pytest.fixture
def conference(user_factory):
    owner = user_factory(username='conference-admin', is_staff=True, is_superuser=True)
    guest = user_factory(username='conference-observer')
    expert_user = user_factory(username='conference-expert')
    meeting = Reunion.objects.create(type='ASSEMBLEE', mode='SALLE', titre='Conférence inter-SC',
        date=timezone.now(), status='PLANNED', ordre_jour='Présentation\nÉchanges', enregistrement_actif=False)
    c = Conference.objects.create(reunion=meeting, created_by=owner)
    mod = ConferenceAccess.objects.create(conference=c, user=owner, role='MODERATOR', admission='ADMITTED')
    observer = ConferenceAccess.objects.create(conference=c, user=guest, role='OBSERVER')
    expert = ConferenceAccess.objects.create(conference=c, user=expert_user, role='EXPERT')
    return c, mod, observer, expert


def post(client, c, action, **kwargs):
    return client.post(reverse('web:conference_api', args=[c.reunion_id]), json.dumps({'action': action, **kwargs}), content_type='application/json')


def test_administration_entry_and_creation(client, user_factory):
    user = user_factory(username='plain-account')
    client.force_login(user)
    assert client.get(reverse('console:conferences')).status_code == 403
    admin = user_factory(username='console-super', is_staff=True, is_superuser=True)
    client.force_login(admin)
    assert 'Conférences inter-SC' in client.get(reverse('console:home')).content.decode()
    response = client.post(reverse('console:conferences'), {'titre': 'Plénière inter-SC',
        'date': (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M'),
        'ordre_jour': 'Présentation', 'observateurs': [user.pk], 'salle_attente': 'on'})
    assert response.status_code == 302
    c = Conference.objects.get(reunion__titre='Plénière inter-SC')
    assert c.reunion.mode == 'SALLE' and c.reunion.type == 'ASSEMBLEE' and c.reunion.room_name
    assert list(c.accesses.values_list('user_id', 'role')) == [(admin.pk, 'MODERATOR'), (user.pk, 'OBSERVER')]
    assert c.reunion.participants.count() == 0  # Aucun profil expert créé pour ouvrir un droit.
    assert c.reunion.sessions.count() == 0


def test_no_cross_conference_access_and_legacy_route(client, user_factory, conference):
    c, mod, observer, _ = conference
    outsider = user_factory(username='not-invited')
    client.force_login(outsider)
    assert client.get(reverse('web:conference_room', args=[c.reunion_id])).status_code == 403
    assert post(client, c, 'token').status_code == 403
    client.force_login(mod.user)
    response = client.get(reverse('web:meeting_room', args=[c.reunion_id]))
    assert response.status_code == 200 and 'conference-room.js' in response.content.decode()
    client.force_login(observer.user)
    assert client.get(reverse('web:conference_room', args=[c.reunion_id])).status_code == 200


def test_admission_required_and_observer_server_restrictions(client, conference):
    c, mod, observer, expert = conference
    client.force_login(observer.user)
    assert post(client, c, 'token').status_code == 403
    assert post(client, c, 'request_admission').json()['admission'] == 'WAITING'
    assert post(client, c, 'admit', access=expert.pk).status_code == 403
    client.force_login(mod.user)
    assert post(client, c, 'admit', access=observer.pk).status_code == 200
    client.force_login(observer.user)
    for action, fields in [('message', {'text': 'injection'}), ('hand', {'raised': True}),
                           ('source', {'identity': mod.identity, 'kind': 'camera'}),
                           ('create_source', {'label': 'cam'}), ('record', {}), ('open', {}), ('close', {})]:
        assert post(client, c, action, **fields).status_code == 403
    state = client.get(reverse('web:conference_api', args=[c.reunion_id])).json()
    assert 'messages' not in state and 'sources' not in state and not state['can_share']
    assert c.messages.count() == 0


def test_moderation_target_scoped_and_time_window(client, conference):
    c, mod, observer, _ = conference
    other = Conference.objects.create(reunion=Reunion.objects.create(type='ASSEMBLEE', titre='Autre', date=timezone.now(), mode='SALLE'))
    target = ConferenceAccess.objects.create(conference=other, user=observer.user, role='OBSERVER')
    client.force_login(mod.user)
    assert post(client, c, 'admit', access=target.pk).status_code == 404
    assert post(client, c, 'source', identity='unknown', kind='camera').status_code == 400
    assert post(client, c, 'source', identity=mod.identity, kind='camera').status_code == 200
    c.refresh_from_db()
    assert c.source_principale == mod.identity
    c.reunion.date = timezone.now() + timedelta(days=1)
    c.reunion.save()
    client.force_login(observer.user)
    assert post(client, c, 'request_admission').status_code == 403


def decode_payload(token):
    part = token.split('.')[1]
    return json.loads(base64.urlsafe_b64decode(part + '=' * (-len(part) % 4)))


def test_media_tokens_source_and_observer_grants(settings, conference):
    from apps.meetings.services.conferences import token_for
    from django.core.exceptions import PermissionDenied
    c, mod, observer, expert = conference
    settings.LIVEKIT_URL = 'wss://example.invalid'
    settings.LIVEKIT_API_KEY = 'test-key'
    settings.LIVEKIT_API_SECRET = 'test-secret-at-least-thirty-two-chars'
    observer.admission = 'ADMITTED'
    observer.save()
    data = decode_payload(token_for(c, observer)['token'])
    assert data['sub'].startswith('conference-user-')
    assert data['video']['canPublish'] is False and data['video']['canPublishData'] is False
    assert not data['video']['canPublishSources']
    source = ConferenceSource.objects.create(conference=c, owner=mod.user, label='Téléphone', expires_at=timezone.now()+timedelta(hours=1))
    data = decode_payload(token_for(c, mod, source)['token'])
    assert data['sub'] == source.identity and data['video']['canPublishSources'] == ['camera']
    assert data['video']['canPublishData'] is False
    with pytest.raises(PermissionDenied):
        token_for(c, observer, source)
    source.expires_at = timezone.now()-timedelta(seconds=1)
    with pytest.raises(PermissionDenied):
        token_for(c, mod, source)
    expert.admission = 'ADMITTED'
    data = decode_payload(token_for(c, expert)['token'])
    assert data['video']['canPublishSources'] == ['camera', 'microphone']


def test_source_pairing_authenticated_and_expires(client, conference):
    c, mod, observer, _ = conference
    client.force_login(mod.user)
    response = post(client, c, 'create_source', label='Caméra de salle')
    assert response.status_code == 200
    assert client.get(response.json()['url']).status_code == 200
    source = c.sources.get()
    assert source.owner == mod.user
    client.force_login(observer.user)
    assert client.get(response.json()['url']).status_code == 404
    assert c.reunion.sessions.count() == 0 and c.reunion.presences.count() == 0


def test_close_vs_leave_and_capture_not_simulated(client, conference, settings):
    c, mod, _, _ = conference
    settings.LIVEKIT_URL = ''
    client.force_login(mod.user)
    assert post(client, c, 'open').status_code == 200
    assert post(client, c, 'record').status_code == 403
    assert c.reunion.enregistrements.count() == 0
    assert post(client, c, 'close').status_code == 200
    c.reunion.refresh_from_db()
    assert c.reunion.status == 'COMPLETED' and c.reunion.cloture_salle
    assert post(client, c, 'token').status_code == 403


def test_chat_real_data_and_xss_escaped(client, conference):
    c, mod, _, expert = conference
    client.force_login(mod.user)
    assert post(client, c, 'admit', access=expert.pk).status_code == 200
    client.force_login(expert.user)
    assert post(client, c, 'message', text='<script>alert(1)</script>').status_code == 200
    assert post(client, c, 'hand', raised=True).status_code == 200
    state = client.get(reverse('web:conference_api', args=[c.reunion_id])).json()
    assert state['messages'][0]['text'] == '<script>alert(1)</script>'
    expert.refresh_from_db()
    assert expert.main_levee
    assert post(client, c, 'message', text='x'*2001).status_code == 400


def test_signed_media_event_counts_sources_without_expert_presence(conference):
    from api.v1.meetings.webhook import _process_event
    from types import SimpleNamespace
    c, _, observer, _ = conference
    c.reunion.room_name = 'conference-test-webhook'
    c.reunion.save()
    for identity, sid in [('camera-test', 'source-sid'), (observer.identity, 'observer-sid')]:
        event = SimpleNamespace(event='participant_joined', room=SimpleNamespace(name=c.reunion.room_name), participant=SimpleNamespace(identity=identity, sid=sid))
        _process_event(event)
        _process_event(event)
    assert ConferenceConnection.objects.filter(conference=c).count() == 2
    assert c.reunion.sessions.count() == 0 and c.reunion.presences.count() == 0


def test_recording_private_access_and_traversal(client, conference, tmp_path, settings):
    from apps.meetings.models import Enregistrement
    c, mod, observer, _ = conference
    settings.LIVEKIT_EGRESS_OUTPUT_DIR = str(tmp_path/'private')
    path=tmp_path/'secret.mp4'
    path.write_bytes(b'private')
    row=Enregistrement.objects.create(reunion=c.reunion, fichier=str(path), debut=timezone.now(), statut='TERMINE')
    url=reverse('web:conference_recording',args=[c.reunion_id,row.pk])
    client.force_login(mod.user)
    assert client.get(url).status_code == 404
    client.force_login(observer.user)
    assert client.get(url).status_code == 403


def test_public_account_login_safe_return(client, user_factory):
    user_factory(username='observer-login', email='observer@example.invalid', password='testpass123')
    target = reverse('web:conference_centre')
    response = client.post(reverse('web:user_login') + '?next=' + target,
                           {'email': 'observer@example.invalid', 'password': 'testpass123'})
    assert response.status_code == 302 and response.url == target
    client.logout()
    response = client.post(reverse('web:user_login') + '?next=https://outside.invalid/',
                           {'email': 'observer@example.invalid', 'password': 'testpass123'})
    assert response.status_code == 302 and response.url == reverse('web:home')


def test_early_open_preserves_programmed_date(client, conference):
    from apps.meetings.services.conferences import availability
    c, mod, observer, _ = conference
    programmed = timezone.now() + timedelta(days=1)
    c.reunion.date = programmed
    c.reunion.save()
    client.force_login(mod.user)
    assert post(client, c, 'open').status_code == 200
    c.reunion.refresh_from_db()
    assert c.reunion.date == programmed
    assert availability(c, observer)['can_join']


def test_failed_capture_is_not_exposed_as_available(conference):
    from types import SimpleNamespace
    from api.v1.meetings.webhook import _process_event
    from apps.meetings.models import Enregistrement
    c, _, _, _ = conference
    c.reunion.room_name = 'conference-egress-test'
    c.reunion.save()
    row = Enregistrement.objects.create(reunion=c.reunion, egress_id='failed-egress', fichier='/private/missing.mp4', debut=timezone.now())
    _process_event(SimpleNamespace(event='egress_ended', room=None, egress_info=SimpleNamespace(room_name=c.reunion.room_name, egress_id=row.egress_id, status=4)))
    row.refresh_from_db()
    assert row.statut == 'ECHEC'


def test_document_import_and_private_download(client, user_factory, settings, tmp_path):
    from django.core.files.uploadedfile import SimpleUploadedFile
    settings.CONFERENCE_DOCUMENT_ROOT = tmp_path
    admin = user_factory(username='document-owner', is_staff=True, is_superuser=True)
    observer = user_factory(username='document-observer')
    client.force_login(admin)
    response = client.post(reverse('console:conferences'), {
        'titre': 'Séance avec documents', 'date': (timezone.now() + timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
        'ordre_jour': 'Présentation', 'documents': 'https://example.org/support.pdf',
        'observateurs': [observer.pk], 'fichiers': [SimpleUploadedFile('ordre-du-jour.pdf', b'%PDF-1.4\nTest', content_type='application/pdf')]})
    assert response.status_code == 302
    c = Conference.objects.get(reunion__titre='Séance avec documents')
    links = c.reunion.document_links
    assert links[0]['url'] == 'https://example.org/support.pdf'
    assert links[1]['title'] == 'ordre-du-jour.pdf'
    assert (tmp_path / links[1]['storage_name']).is_file()
    url = reverse('web:conference_document', args=[c.reunion_id, links[1]['id']])
    response = client.get(url)
    assert response.status_code == 200
    assert response['Content-Disposition'].startswith('attachment;')
    assert b''.join(response.streaming_content).startswith(b'%PDF')
    client.force_login(observer)
    assert client.get(url).status_code == 403
    outsider = user_factory(username='document-outsider')
    client.force_login(outsider)
    assert client.get(url).status_code == 403
    client.logout()
    assert client.get(url).status_code == 302


def test_document_validation_keeps_form_values(client, user_factory):
    from django.core.files.uploadedfile import SimpleUploadedFile
    admin = user_factory(username='invalid-upload-owner', is_staff=True, is_superuser=True)
    client.force_login(admin)
    response = client.post(reverse('console:conferences'), {
        'titre': 'Fichier refusé', 'date': (timezone.now() + timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
        'ordre_jour': 'Présentation', 'fichiers': SimpleUploadedFile('script.html', b'<script>test</script>')})
    assert response.status_code == 200 and 'Formats acceptés' in response.content.decode()
    assert 'Fichier refusé' in response.content.decode()
    assert not Conference.objects.filter(reunion__titre='Fichier refusé').exists()
