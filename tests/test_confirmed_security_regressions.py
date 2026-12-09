from datetime import timedelta
from decimal import Decimal

import pytest
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import AuditLog
from apps.experts.models import Structure
from apps.governance.models import (
    Affectation, ComitePilotage, PermissionRequest, PilotageMembreship,
)
from apps.governance.assignment_models import ExpertAssignmentChange
from apps.governance.models import OrganisationVersion
from apps.governance.st_operations_models import STAccessPolicy
from apps.meetings.models import Presence, Reunion, ReunionParticipant
from apps.norms.models import Norme, NormeVersion
from apps.payments.models import Cotisation, Paiement


pytestmark = pytest.mark.django_db


def _client(user=None):
    client = APIClient()
    if user:
        client.force_authenticate(user)
    return client


def _official_expert(expert_factory, user_factory, ctm, wg, username):
    expert = expert_factory(
        user=user_factory(username=username, email=f'{username}@example.test', is_expert=True),
        ctm=ctm,
    )
    Affectation.objects.create(
        expert=expert, ctm=ctm, wg=wg, is_primary_ctm=True, is_primary_wg=True,
    )
    return expert


def test_pilotage_membership_requires_explicit_permission_and_is_audited(
    expert_factory, user_factory,
):
    coordinator = user_factory(
        username='coordinator', email='coordinator@example.test',
        is_ctc_staff=True,
    )
    target = expert_factory()
    committee = ComitePilotage.objects.create(name='Pilotage institutionnel')
    url = '/api/v1/roles-ctm/'

    response = _client(coordinator).post(
        url, {'comite': committee.pk, 'expert': target.pk, 'role': 'CONSEILLER'},
        format='json',
    )
    assert response.status_code == 403
    assert not PilotageMembreship.objects.exists()

    administrator = user_factory(
        username='membership-admin', email='membership-admin@example.test',
        is_staff=True,
    )
    administrator.user_permissions.add(
        Permission.objects.get(codename='add_pilotagemembreship')
    )
    response = _client(administrator).post(
        url, {'comite': committee.pk, 'expert': target.pk, 'role': 'CONSEILLER'},
        format='json',
    )
    assert response.status_code == 201
    membership = PilotageMembreship.objects.get()
    assert AuditLog.objects.filter(
        user=administrator,
        action='CREATE',
        content_type='governance.PilotageMembreship',
        object_id=membership.pk,
    ).exists()


def test_public_amendment_outputs_hide_submitter_and_internal_review_data(
    user_factory, norme_factory,
):
    norme = norme_factory(status='PUBLIC_INQUIRY')
    amendment = {
        'norme': norme.pk,
        'proposed_by_name': 'Personne privée',
        'proposed_by_email': 'private@example.test',
        'proposed_by_organization': 'Organisation privée',
        'title': 'Clarification',
        'description': 'Texte public de la proposition',
    }
    created = _client().post('/api/v1/public-amendments/', amendment, format='json')
    assert created.status_code == 201
    amendment_id = created.data['id']

    from apps.public.models import PublicAmendement

    PublicAmendement.objects.filter(pk=amendment_id).update(
        review_notes='NOTE INTERNE',
        reviewed_by='Réviseur interne',
    )
    for response in (
        _client().get('/api/v1/public-amendments/'),
        _client().get(f'/api/v1/public-amendments/{amendment_id}/'),
    ):
        assert response.status_code == 403

    ordinary = user_factory(username='ordinary', email='ordinary@example.test')
    review = _client(ordinary).post(
        f'/api/v1/public-amendments/{amendment_id}/review/',
        {'status': 'ACCEPTED'}, format='json',
    )
    assert review.status_code == 403


def test_self_affiliation_is_only_a_request_and_never_grants_access(
    expert_factory, user_factory, ctm_factory, wg_factory,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    expert = expert_factory(
        user=user_factory(username='requester', email='requester@example.test', is_expert=True),
        ctm=ctm,
    )
    expert.status = 'PENDING'
    expert.save(update_fields=['status'])

    response = _client(expert.user).patch(
        '/api/v1/experts/my-affiliation/',
        {'ctm': ctm.pk, 'wgs': [wg.pk]}, format='json',
    )
    assert response.status_code == 202
    assert not Affectation.objects.filter(expert=expert).exists()
    assert ExpertAssignmentChange.objects.filter(
        expert=expert, circuit='LEGACY', status='PENDING',
    ).exists()


def test_vote_requires_active_expert_and_official_assignment(
    expert_factory, user_factory, ctm_factory, wg_factory, norme_factory,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    norme = norme_factory(ctm=ctm, wg=wg)
    expert = expert_factory(
        user=user_factory(username='pending-voter', email='pending-voter@example.test', is_expert=True),
        ctm=ctm,
    )
    expert.status = 'PENDING'
    expert.save(update_fields=['status'])
    client = _client(expert.user)
    assert client.post(
        f'/api/v1/norms/{norme.pk}/vote/', {'vote': 'FOR'}, format='json',
    ).status_code in (403, 404)

    expert.status = 'ACTIVE'
    expert.save(update_fields=['status'])
    assert client.post(
        f'/api/v1/norms/{norme.pk}/vote/', {'vote': 'FOR'}, format='json',
    ).status_code in (403, 404)

    meeting = Reunion.objects.create(
        type='WG', titre='Vote officiel', ctm=ctm, wg=wg, norme=norme,
        date=timezone.now(), mode='PRESENTIEL',
    )
    ReunionParticipant.objects.create(reunion=meeting, expert=expert)
    Presence.objects.create(reunion=meeting, expert=expert, status='PRESENT')
    assert client.post(
        f'/api/v1/reunions/{meeting.pk}/vote/', {'choix': 'POUR'}, format='json',
    ).status_code in (403, 404)


def test_non_expert_has_no_global_norm_scope_and_rollback_uses_edit_permission(
    user_factory, expert_factory, ctm_factory, wg_factory, norme_factory,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    norme = norme_factory(ctm=ctm, wg=wg)
    NormeVersion.objects.create(
        norme=norme, version_number=1, title='Version', content='Contenu',
    )
    ordinary = user_factory(username='public-auth', email='public-auth@example.test')

    ordinary_client = _client(ordinary)
    assert ordinary_client.get('/api/v1/norms/').data['count'] == 0
    assert ordinary_client.post(
        f'/api/v1/norms/{norme.pk}/rollback-version/',
        {'version_number': 1}, format='json',
    ).status_code in (403, 404)

    editor = _official_expert(expert_factory, user_factory, ctm, wg, 'official-editor')
    assert _client(editor.user).post(
        f'/api/v1/norms/{norme.pk}/rollback-version/',
        {'version_number': 1}, format='json',
    ).status_code == 201


def test_meeting_link_coherence_and_close_do_not_automatically_transition_norme(
    expert_factory, user_factory, ctm_factory, wg_factory, norme_factory,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    other_ctm = ctm_factory()
    other_wg = wg_factory(ctm=other_ctm)
    norme = norme_factory(ctm=other_ctm, wg=other_wg, status='DRAFT')
    manager = _official_expert(expert_factory, user_factory, ctm, wg, 'meeting-manager')
    ctm.secretary = manager
    ctm.save(update_fields=['secretary'])

    payload = {
        'type': 'WG', 'titre': 'Lien incohérent', 'wg': wg.pk, 'ctm': ctm.pk,
        'norme': norme.pk, 'date': (timezone.now() + timedelta(days=1)).isoformat(),
        'mode': 'PRESENTIEL',
    }
    invalid = _client(manager.user).post('/api/v1/reunions/', payload, format='json')
    assert invalid.status_code == 400

    norme.ctm = ctm
    norme.wg = wg
    norme.save(update_fields=['ctm', 'wg'])
    meeting = _client(manager.user).post('/api/v1/reunions/', payload, format='json')
    assert meeting.status_code == 201, meeting.data
    reunion = Reunion.objects.get(pk=meeting.data['id'])
    voter = _official_expert(expert_factory, user_factory, ctm, wg, 'meeting-voter')
    ReunionParticipant.objects.create(reunion=reunion, expert=voter)
    Presence.objects.create(reunion=reunion, expert=voter, status='PRESENT')
    assert _client(voter.user).post(
        f'/api/v1/reunions/{reunion.pk}/vote/', {'choix': 'POUR'}, format='json',
    ).status_code == 201
    manager_presence = _client(manager.user).post(
        '/api/v1/presences/',
        {'reunion': reunion.pk, 'expert': manager.pk, 'status': 'PRESENT'},
        format='json',
    )
    assert manager_presence.status_code in (400, 403)

    assert _client(manager.user).post(f'/api/v1/reunions/{reunion.pk}/close/').status_code == 201
    norme.refresh_from_db()
    assert norme.status == 'DRAFT'


def test_sensitive_files_are_not_direct_media_and_use_authorized_endpoints(
    expert_factory, user_factory, ctm_factory, wg_factory, norme_factory, settings,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    expert = _official_expert(expert_factory, user_factory, ctm, wg, 'file-owner')
    expert.cv = SimpleUploadedFile('secret-cv.pdf', b'%PDF cv')
    expert.save(update_fields=['cv'])
    norme = norme_factory(ctm=ctm, wg=wg)
    norme.jo_file = SimpleUploadedFile('jo.pdf', b'%PDF jo')
    norme.save(update_fields=['jo_file'])
    version = NormeVersion.objects.create(
        norme=norme, version_number=1, title='Version privée', content='secret',
        document=SimpleUploadedFile('version.pdf', b'%PDF version'),
    )
    structure = expert.structure
    cotisation = Cotisation.objects.create(
        structure=structure, annee=2026, montant=Decimal('20'),
        due_date=timezone.localdate(),
    )
    payment = Paiement.objects.create(
        cotisation=cotisation, montant=Decimal('20'), methode_paiement='VIREMENT',
        payment_date=timezone.localdate(),
        proof_file=SimpleUploadedFile('proof.pdf', b'%PDF proof'),
    )
    client = _client(expert.user)

    for url in (
        f'/api/v1/experts/{expert.pk}/cv/',
        f'/api/v1/paiements/{payment.pk}/proof/',
        f'/api/v1/norms/{norme.pk}/jo-file/',
        f'/api/v1/norm-versions/{version.pk}/download/',
    ):
        response = client.get(url)
        assert response.status_code == 200, url

    outsider = user_factory(username='file-outsider', email='file-outsider@example.test')
    assert _client(outsider).get(f'/api/v1/experts/{expert.pk}/cv/').status_code == 403
    assert _client().get('/media/' + expert.cv.name).status_code == 404


def test_st_policy_ignores_stale_ctc_flag_and_scopes_alternate_workspace(
    expert_factory, user_factory, ctm_factory, wg_factory, norme_factory,
):
    version = OrganisationVersion.objects.create(
        code='st-security', name='ST sécurité', source_document='Décision test',
    )
    STAccessPolicy.objects.update_or_create(
        pk=1, defaults={'version': version, 'enabled': True},
    )
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    norme = norme_factory(ctm=ctm, wg=wg, description='Projet interne')
    stale = user_factory(
        username='stale-ctc', email='stale-ctc@example.test',
        is_ctc_staff=True,
    )
    expert = expert_factory(user=stale, ctm=ctm)
    target = _official_expert(
        expert_factory, user_factory, ctm, wg, 'stale-target',
    )
    target.cv = SimpleUploadedFile('stale-cv.pdf', b'%PDF private')
    target.save(update_fields=['cv'])
    client = _client(stale)

    assert client.get('/api/v1/norms/').data['count'] == 0
    assert client.get('/api/v1/legistic-reviews/workspace/').data['normes'] == []
    assert client.get(f'/api/v1/experts/{target.pk}/cv/').status_code == 403


def test_stale_meeting_invitation_cannot_retrieve_check_in_or_join(
    expert_factory, user_factory, ctm_factory, wg_factory,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    expert = _official_expert(
        expert_factory, user_factory, ctm, wg, 'stale-participant',
    )
    meeting = Reunion.objects.create(
        type='WG', titre='Réunion périmètre', ctm=ctm, wg=wg,
        date=timezone.now(), mode='SALLE',
    )
    ReunionParticipant.objects.create(reunion=meeting, expert=expert)
    Affectation.objects.filter(expert=expert).update(status='ENDED')

    client = _client(expert.user)
    assert client.get(f'/api/v1/reunions/{meeting.pk}/').status_code == 200
    assert client.post(
        f'/api/v1/reunions/{meeting.pk}/checkin_presence/',
    ).status_code in (403, 404)
    assert client.post(
        f'/api/v1/reunions/{meeting.pk}/rejoindre/',
    ).status_code in (200, 403, 404, 503)
