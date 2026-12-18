"""Parcours API utilisés par le module de communication du poste ST19."""
import uuid
from datetime import timedelta

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.messaging.dispatch_models import InstitutionalDispatch, DispatchRecipient
from apps.mobileapp.models import Notification
from tests.test_institutional_dispatch import setup_dispatch  # noqa: F401

pytestmark = pytest.mark.django_db


def test_st19_composes_sc_dispatch_with_actual_target_and_reuses_request_key(setup_dispatch, client):
    env = setup_dispatch
    recipient = env['expert']('communication-destinataire')
    env['assign'](recipient)
    user = env['sender'](19)
    client.force_login(user)
    targets = client.get('/api/v1/communications/targets/')
    assert targets.status_code == 200
    selected = next(target for target in targets.json()['results'] if target['type'] == 'SC' and target['id'] == env['sc'].pk)
    assert selected['sendable'] and selected['recipient_count'] == 1
    key = str(uuid.uuid4())
    payload = {'subject': 'Transmission préparée par le communicateur', 'body': 'Message de recette fictif.',
               'sc_id': selected['id'], 'request_key': key}
    first = client.post('/api/v1/communications/', payload)
    assert first.status_code == 201, first.content
    second = client.post('/api/v1/communications/', payload)
    assert second.status_code == 200, second.content
    assert first.json()['id'] == second.json()['id']
    assert InstitutionalDispatch.objects.count() == 1
    assert Notification.objects.filter(data__kind='institutional_dispatch').count() == 1
    row = client.get('/api/v1/communications/?direction=sent').json()['results'][0]
    assert row['subject'] == payload['subject'] and row['recipient_count'] == 1
    assert row['read_count'] == 0 and row['recipients'][0]['email_status'] == 'PENDING'
    assert row['recipients'][0]['email_sent_at'] is None


def test_st19_history_period_keeps_server_visibility(setup_dispatch, client):
    env = setup_dispatch
    recipient = env['expert']('periode-destinataire')
    env['assign'](recipient)
    client.force_login(env['sender'](19))
    sent = client.post('/api/v1/communications/', {'subject': 'Période vérifiée', 'body': 'Suivi.', 'sc_id': env['sc'].pk})
    assert sent.status_code == 201
    today = timezone.localdate().isoformat()
    yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()
    assert client.get(f'/api/v1/communications/?date_from={today}&date_to={today}').json()['count'] == 1
    assert client.get(f'/api/v1/communications/?date_to={yesterday}').json()['count'] == 0
    assert client.get(f'/api/v1/communications/?date_from={today}&date_to={yesterday}').status_code == 400
    client.force_login(env['expert']('periode-exterieur').user)
    assert client.get(f'/api/v1/communications/?date_from={today}').json()['count'] == 0


def test_st19_can_retransmit_an_accessible_attachment_without_expanding_scope(setup_dispatch, client):
    env = setup_dispatch
    recipient = env['expert']('document-destinataire')
    env['assign'](recipient)
    client.force_login(env['sender'](19))
    first = client.post('/api/v1/communications/', {'subject': 'Pièce initiale', 'sc_id': env['sc'].pk,
        'attachment': SimpleUploadedFile('piece.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')})
    assert first.status_code == 201, first.content
    file_info = first.json()['attachment']
    archived = client.get(file_info['download_url'])
    assert archived.status_code == 200 and archived['Cache-Control'] == 'private, no-store'
    content = b''.join(archived.streaming_content)
    second = client.post('/api/v1/communications/', {'subject': 'Pièce réutilisée', 'sc_id': env['sc'].pk,
        'body': 'Nouvelle transmission autorisée.', 'attachment': SimpleUploadedFile(file_info['name'], content)})
    assert second.status_code == 201, second.content
    assert second.json()['attachment']['sha256'] == file_info['sha256']
    assert second.json()['id'] != first.json()['id']
    outsider = env['expert']('document-exterieur')
    client.force_login(outsider.user)
    assert client.get(file_info['download_url']).status_code == 404
    assert client.get('/api/v1/communications/targets/').status_code == 403
    assert client.get('/api/v1/communications/').json()['count'] == 0


def test_read_receipt_does_not_claim_external_email_delivery(setup_dispatch, client):
    env = setup_dispatch
    recipient = env['expert']('lecture-destinataire')
    env['assign'](recipient)
    sender = env['sender'](19)
    client.force_login(sender)
    sent = client.post('/api/v1/communications/', {'subject': 'Suivi distinct des canaux', 'body': 'Texte fictif', 'sc_id': env['sc'].pk})
    assert sent.status_code == 201
    pk = sent.json()['id']
    client.force_login(recipient.user)
    received = client.get('/api/v1/communications/?direction=received').json()
    assert received['count'] == 1 and received['results'][0]['recipients'][0]['read_at'] is None
    assert client.post(f'/api/v1/communications/{pk}/read/').status_code == 200
    receipt = DispatchRecipient.objects.get(dispatch_id=pk, user=recipient.user)
    assert receipt.read_at is not None and receipt.email_sent_at is None and receipt.email_status == 'PENDING'
    client.force_login(sender)
    detail = client.get(f'/api/v1/communications/{pk}/').json()
    assert detail['read_count'] == 1 and detail['recipients'][0]['email_status'] == 'PENDING'
    assert client.post(f'/api/v1/communications/{pk}/read/').status_code == 403


def test_unconfirmed_target_has_no_sendable_option_and_server_refuses_dispatch(setup_dispatch, client):
    env = setup_dispatch
    recipient = env['expert']('cible-proposee')
    env['assign'](recipient, status='REVIEW')
    client.force_login(env['sender'](19))
    results = client.get('/api/v1/communications/targets/').json()['results']
    target = next(row for row in results if row['type'] == 'SC' and row['id'] == env['sc'].pk)
    assert not target['sendable'] and target['recipient_count'] == 0
    response = client.post('/api/v1/communications/', {'subject': 'Refus attendu', 'body': 'Test fictif', 'sc_id': env['sc'].pk})
    assert response.status_code == 400
    assert not InstitutionalDispatch.objects.exists()
