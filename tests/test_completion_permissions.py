"""Contrats de confidentialité publique et décisions légistiques autorisées."""
from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import AuditLog
from apps.governance.models import CTCMembership, CTCProcessus, PlatformFreeze, TechnicalCell
from apps.public.models import PublicAmendement
from apps.validation.models import LegisticReview

pytestmark = pytest.mark.django_db


def contribution(norme, **kwargs):
    return PublicAmendement.objects.create(
        norme=norme, proposed_by_name='Contributeur fictif',
        proposed_by_email='contribution@example.invalid', title='Observation',
        description='Observation de recette sans valeur officielle', **kwargs,
    )


@pytest.fixture
def legal_actors(expert_factory, user_factory):
    cell = TechnicalCell.objects.create(name='CTC de recette')
    def member(role, name, staff=False):
        expert = expert_factory(user=user_factory(username=name, email=f'{name}@example.invalid', is_ctc_staff=staff))
        CTCMembership.objects.create(ctc=cell, expert=expert, role=role)
        return expert
    return member('LEGAL', 'juriste'), member('LEGAL', 'autre-juriste'), member('IT_ADMIN', 'informaticien', True)


@pytest.fixture
def legal_review(legal_actors, norme_factory):
    jurist, _, _ = legal_actors
    norme = norme_factory(status='LEGISTIC_REVIEW')
    process = CTCProcessus.objects.create(norme=norme, current_stage='MULTI_REVIEW')
    review = LegisticReview.objects.create(norme=norme, legist=jurist, status='IN_REVIEW')
    return review, process


@pytest.mark.parametrize('path', ['', 'by_norm/?norme_id=1', 'pending_review/', 'statistics/'])
def test_public_read_endpoints_do_not_expose_contributors_anonymously(norme_factory, path):
    contribution(norme_factory())
    response = APIClient().get('/api/v1/public-amendments/' + path)
    assert response.status_code in (401, 403)
    assert b'contribution@example.invalid' not in response.content


def test_public_detail_and_internal_queue_reject_ordinary_account(norme_factory, user_factory):
    item = contribution(norme_factory())
    api = APIClient()
    assert api.get(f'/api/v1/public-amendments/{item.pk}/').status_code in (401, 403)
    api.force_authenticate(user=user_factory(username='ordinaire'))
    assert api.get(f'/api/v1/public-amendments/{item.pk}/').status_code == 403
    assert api.get('/api/v1/public-amendments/pending_review/').status_code == 403


@pytest.mark.parametrize('specialized', [False, True])
@pytest.mark.parametrize('phase', ['DRAFT', 'LEGISTIC_REVIEW', 'PUBLISHED'])
def test_every_public_creation_path_rejects_outside_inquiry(norme_factory, specialized, phase):
    norme = norme_factory(status=phase)
    payload = {'norme_id' if specialized else 'norme': norme.pk, 'proposed_by_name': 'Fictif',
               'proposed_by_email': 'fictif@example.invalid', 'title': 'Audit', 'description': 'Observation'}
    url = '/api/v1/public-amendments/' + ('submit_for_norm/' if specialized else '')
    assert APIClient().post(url, payload, format='json').status_code == 400
    assert not PublicAmendement.objects.exists()


@pytest.mark.parametrize('specialized', [False, True])
def test_both_public_creation_paths_accept_open_legacy_inquiry(norme_factory, specialized):
    norme = norme_factory(status='PUBLIC_INQUIRY', public_inquiry_start=timezone.localdate(), public_inquiry_end=timezone.localdate())
    payload = {'norme_id' if specialized else 'norme': norme.pk, 'proposed_by_name': 'Fictif',
               'proposed_by_email': 'fictif@example.invalid', 'title': 'Audit', 'description': 'Observation'}
    response = APIClient().post('/api/v1/public-amendments/' + ('submit_for_norm/' if specialized else ''), payload, format='json')
    assert response.status_code == 201, response.content
    assert PublicAmendement.objects.get().status == 'PENDING'


@pytest.mark.parametrize('field,offset', [('public_inquiry_start', 1), ('public_inquiry_end', -1)])
def test_public_creation_respects_existing_inquiry_dates(norme_factory, field, offset):
    norme = norme_factory(status='PUBLIC_INQUIRY', **{field: timezone.localdate() + timedelta(days=offset)})
    response = APIClient().post('/api/v1/public-amendments/', {'norme': norme.pk, 'proposed_by_name': 'Fictif',
        'proposed_by_email': 'fictif@example.invalid', 'title': 'Audit', 'description': 'Observation'}, format='json')
    assert response.status_code == 400
    assert not PublicAmendement.objects.exists()


@pytest.fixture
def public_coordinator(user_factory, expert_factory):
    user = user_factory(username='coordonnateur-public', first_name='Auditeur', last_name='Fictif')
    expert = expert_factory(user=user)
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(name='CTC modération'), expert=expert, role='COORDINATOR')
    return user


def test_ctc_flag_alone_cannot_read_or_moderate_contributors(norme_factory, user_factory):
    item = contribution(norme_factory())
    api = APIClient()
    api.force_authenticate(user=user_factory(username='flag-only', is_ctc_staff=True))
    assert api.get('/api/v1/public-amendments/').status_code == 403
    assert api.post(f'/api/v1/public-amendments/{item.pk}/review/',
        {'status': 'REJECTED', 'review_notes': 'Motif'}, format='json').status_code == 403
    item.refresh_from_db()
    assert item.status == 'PENDING'


def test_public_moderation_keeps_original_and_records_actual_reviewer(norme_factory, public_coordinator):
    item = contribution(norme_factory())
    user = public_coordinator
    api = APIClient(); api.force_authenticate(user=user)
    response = api.post(f'/api/v1/public-amendments/{item.pk}/review/', {'status': 'REJECTED', 'review_notes': 'Motif de recette', 'reviewed_by': 'Identité usurpée'}, format='json')
    assert response.status_code == 200, response.content
    item.refresh_from_db()
    assert item.reviewed_by == user.get_full_name()
    assert item.description == 'Observation de recette sans valeur officielle'
    assert AuditLog.objects.filter(user=user, content_type='public.PublicAmendement', object_id=item.pk).exists()
    assert api.post(f'/api/v1/public-amendments/{item.pk}/review/', {'status': 'ACCEPTED', 'review_notes': 'Nouvel avis'}, format='json').status_code == 409
    assert api.patch(f'/api/v1/public-amendments/{item.pk}/', {'description': 'Altéré'}, format='json').status_code == 405
    assert api.delete(f'/api/v1/public-amendments/{item.pk}/').status_code == 405


def test_public_moderation_requires_motive_and_respects_freeze(norme_factory, public_coordinator):
    item = contribution(norme_factory())
    api = APIClient(); api.force_authenticate(user=public_coordinator)
    url = f'/api/v1/public-amendments/{item.pk}/review/'
    assert api.post(url, {'status': 'REJECTED'}, format='json').status_code == 400
    freeze = PlatformFreeze.get_solo(); freeze.is_locked = True; freeze.save()
    assert api.post(url, {'status': 'REJECTED', 'review_notes': 'Motivé'}, format='json').status_code == 423
    item.refresh_from_db(); assert item.status == 'PENDING'


@pytest.mark.parametrize('action', ['validate-ctc', 'assign-self', 'complete_review', 'reject_review'])
def test_ctc_flag_is_not_a_legal_decision_or_assignment(legal_review, legal_actors, action):
    review, _ = legal_review
    _, _, technician = legal_actors
    api = APIClient(); api.force_authenticate(user=technician.user)
    response = api.post(f'/api/v1/legistic-reviews/{review.pk}/{action}/', {'comments': 'Avis motivé'}, format='json')
    assert response.status_code == 403, response.content
    review.refresh_from_db(); assert review.status == 'IN_REVIEW'


def test_assigned_legal_role_can_validate_without_broad_staff_flag(legal_review, legal_actors):
    review, _ = legal_review
    jurist, _, _ = legal_actors
    assert not jurist.user.is_ctc_staff
    api = APIClient(); api.force_authenticate(user=jurist.user)
    response = api.post(f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/', {'comments': 'Avis légistique motivé'}, format='json')
    assert response.status_code == 200, response.content
    review.refresh_from_db(); assert review.status == 'REVIEW_COMPLETED'
    assert api.post(f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/', {'comments': 'Remplacement'}, format='json').status_code == 409
    review.refresh_from_db(); assert review.comments == 'Avis légistique motivé'


def test_legal_role_cannot_take_or_validate_another_jurists_review(legal_review, legal_actors):
    review, _ = legal_review
    _, other, _ = legal_actors
    api = APIClient(); api.force_authenticate(user=other.user)
    for action in ['assign-self', 'validate-ctc']:
        assert api.post(f'/api/v1/legistic-reviews/{review.pk}/{action}/', {'comments': 'Motivé'}, format='json').status_code == 403


@pytest.mark.parametrize('phase', ['RECEPTION', 'INDUSTRIAL', 'SIGNED_OUT'])
def test_legal_decision_requires_active_parallel_phase(legal_review, legal_actors, phase):
    review, process = legal_review
    process.current_stage = phase; process.save()
    api = APIClient(); api.force_authenticate(user=legal_actors[0].user)
    response = api.post(f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/', {'comments': 'Motivé'}, format='json')
    assert response.status_code == 409
    review.refresh_from_db(); assert review.status == 'IN_REVIEW'


def test_legal_decision_respects_freeze_and_circuit(legal_review, legal_actors):
    review, _ = legal_review
    api = APIClient(); api.force_authenticate(user=legal_actors[0].user)
    url = f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/'
    freeze = PlatformFreeze.get_solo(); freeze.is_locked = True; freeze.save()
    assert api.post(url, {'comments': 'Motivé'}, format='json').status_code == 423
    freeze.is_locked = False; freeze.save()
    review.norme.circuit_version = 'PHOENIX'; review.norme.save()
    assert api.post(url, {'comments': 'Motivé'}, format='json').status_code == 409
    review.refresh_from_db(); assert review.status == 'IN_REVIEW'


def test_legal_review_cannot_be_approved_via_generic_patch(legal_review, legal_actors):
    api = APIClient(); api.force_authenticate(user=legal_actors[2].user)
    review, _ = legal_review
    response = api.patch(f'/api/v1/legistic-reviews/{review.pk}/', {'status': 'APPROVED'}, format='json')
    assert response.status_code == 405
    review.refresh_from_db(); assert review.status == 'IN_REVIEW'


def test_generic_review_creation_cannot_inject_a_final_decision(legal_actors, user_factory, expert_factory, norme_factory):
    cell = TechnicalCell.objects.first()
    coordinator = expert_factory(user=user_factory(username='coord-legal', is_ctc_staff=True))
    CTCMembership.objects.create(ctc=cell, expert=coordinator, role='COORDINATOR')
    norme = norme_factory(status='LEGISTIC_REVIEW')
    CTCProcessus.objects.create(norme=norme, current_stage='MULTI_REVIEW')
    api = APIClient(); api.force_authenticate(user=coordinator.user)
    response = api.post('/api/v1/legistic-reviews/', {'norme': norme.pk, 'legist': legal_actors[0].pk, 'status': 'APPROVED', 'approval_date': '2020-01-01'}, format='json')
    assert response.status_code == 201, response.content
    review = LegisticReview.objects.get(norme=norme)
    assert review.status == 'PENDING' and review.approval_date is None


def test_reading_workspace_does_not_promote_norms(client, norme_factory, expert_factory):
    norme = norme_factory(status='DRAFT')
    expert = expert_factory(); client.force_login(expert.user)
    assert client.get('/api/v1/legistic-reviews/workspace/').status_code == 200
    norme.refresh_from_db(); assert norme.status == 'DRAFT'


def test_confirmed_st_jurist_can_validate_without_legacy_membership(legal_review, legal_actors):
    from apps.governance.models import MandatOrganisation, PosteOrganisation
    from apps.governance.st_matrix import prepare_matrix
    from apps.governance.st_operations_models import STAccessPolicy
    review, _ = legal_review
    jurist = legal_actors[0]
    CTCMembership.objects.filter(expert=jurist).delete()
    version = prepare_matrix(); version.status = 'VALIDATED'; version.save()
    STAccessPolicy.objects.update_or_create(pk=1, defaults={'version': version, 'enabled': True})
    post = PosteOrganisation.objects.get(code='ST-V3-13')
    MandatOrganisation.objects.create(expert=jurist, poste=post, function=post.title,
        status='ACTIVE', start_date=timezone.localdate(), appointment_reference='Recette explicite')
    api = APIClient(); api.force_authenticate(user=jurist.user)
    response = api.post(f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/', {'comments': 'Avis du mandat confirmé'}, format='json')
    assert response.status_code == 200, response.content


@pytest.mark.parametrize('phase', [4, 6, 7])
def test_set_step_cannot_replace_dedicated_institutional_decisions(expert_factory, user_factory, norme_factory, phase):
    coord = expert_factory(user=user_factory(username='coordinateur-etapes'))
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(), expert=coord, role='COORDINATOR')
    norme = norme_factory(status='ADOPTED')
    api = APIClient(); api.force_authenticate(user=coord.user)
    response = api.post('/api/v1/legistic-reviews/set-step/', {'norme_id': norme.pk, 'step': phase}, format='json')
    assert response.status_code == 403, response.content
    norme.refresh_from_db(); assert norme.status == 'ADOPTED'


def test_set_step_uses_intake_prerequisites_instead_of_macro_shortcut(expert_factory, user_factory, norme_factory):
    coord = expert_factory(user=user_factory(username='coordinateur-entree'))
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(), expert=coord, role='COORDINATOR')
    norme = norme_factory(status='CTM_REVIEW')
    process = CTCProcessus.objects.create(norme=norme)
    api = APIClient(); api.force_authenticate(user=coord.user)
    response = api.post('/api/v1/legistic-reviews/set-step/', {'norme_id': norme.pk, 'step': 3}, format='json')
    assert response.status_code == 400, response.content
    norme.refresh_from_db(); process.refresh_from_db()
    assert norme.status == 'CTM_REVIEW' and process.current_stage == 'RECEPTION'
    assert not process.intake_validated_at


def test_set_step_cannot_transmit_without_current_fec_approval(expert_factory, user_factory, norme_factory):
    coord = expert_factory(user=user_factory(username='coordinateur-sortie'))
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(), expert=coord, role='COORDINATOR')
    norme = norme_factory(status='LEGISTIC_REVIEW')
    process = CTCProcessus.objects.create(norme=norme, current_stage='INDUSTRIAL', all_reviews_completed=True,
        industrial_completed_at=timezone.now())
    api = APIClient(); api.force_authenticate(user=coord.user)
    response = api.post('/api/v1/legistic-reviews/set-step/', {'norme_id': norme.pk, 'step': 5}, format='json')
    assert response.status_code == 400, response.content
    process.refresh_from_db(); norme.refresh_from_db()
    assert not process.signed_out_at and norme.status == 'LEGISTIC_REVIEW'
