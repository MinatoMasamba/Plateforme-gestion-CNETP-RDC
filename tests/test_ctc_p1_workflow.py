from datetime import date

import pytest
from django.test import Client
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import AuditLog
from apps.governance.models import CTCMembership, CTCProcessus, Tache, TechnicalCell
from apps.norms.models import NormeVersion
from apps.validation.models import (
    EcologicalReview, EconomicReview, ISOReview, IndustrialConsultation,
    LegisticReview, ScheduleReview,
)


pytestmark = pytest.mark.django_db


def _member(expert_factory, user_factory, role, username, structure=None):
    user = user_factory(username=username, email=f'{username}@example.test')
    expert = expert_factory(user=user, structure=structure)
    cell = TechnicalCell.objects.first() or TechnicalCell.objects.create(name='CTC de recette')
    CTCMembership.objects.create(ctc=cell, expert=expert, role=role)
    client = Client()
    client.force_login(user)
    return expert, client


def _process(norme_factory, **values):
    norme = norme_factory(status='LEGISTIC_REVIEW', circuit_version='LEGACY')
    defaults = {
        'received_at': timezone.now(),
        'indexed_at': timezone.now(),
        'sc_report_received_at': timezone.now(),
        'intake_validated_at': timezone.now(),
        'current_stage': 'INDUSTRIAL',
        'multi_review_started_at': timezone.now(),
        'all_reviews_completed': True,
        'all_reviews_completed_at': timezone.now(),
    }
    defaults.update(values)
    return CTCProcessus.objects.create(norme=norme, **defaults)


def test_sig_transition_requires_authorized_cartographer_and_evidence(
    expert_factory, user_factory, norme_factory,
):
    sig, sig_client = _member(expert_factory, user_factory, 'CARTOGRAPHER', 'sig')
    _, coordinator = _member(expert_factory, user_factory, 'COORDINATOR', 'sig-coord')
    process = _process(
        norme_factory,
        current_stage='GEOSPATIAL',
        requires_sig=True,
        all_reviews_completed=False,
        all_reviews_completed_at=None,
    )

    assert coordinator.post(
        f'/ctc/dossiers/{process.pk}/sig/', {'evidence': 'Couche contrôlée'},
    ).status_code == 403
    assert sig_client.post(f'/ctc/dossiers/{process.pk}/sig/', {}).status_code == 400

    response = sig_client.post(
        f'/ctc/dossiers/{process.pk}/sig/',
        {'evidence': 'Couche SIG-042 contrôlée le 02/12/2026'},
    )
    assert response.status_code == 200, response.content
    process.refresh_from_db()
    assert process.current_stage == 'MULTI_REVIEW'
    assert process.sig_completed_by == sig
    assert process.sig_evidence.startswith('Couche SIG-042')
    assert AuditLog.objects.filter(
        content_type='CTCProcessus',
        object_id=process.pk,
        changes__action='complete_sig',
    ).exists()


def test_final_validation_after_exams_is_persisted_instead_of_always_conflicting(
    expert_factory, user_factory, norme_factory,
):
    coordinator, client = _member(
        expert_factory, user_factory, 'COORDINATOR', 'validator',
    )
    process = _process(
        norme_factory,
        consolidation_completed_at=timezone.now(),
        consolidation_comment='Avis consolidés',
    )

    response = client.post(
        f'/ctc/dossiers/{process.pk}/validation/',
        {'action': 'validate', 'comment': 'Validation technique finale coordonnée'},
    )

    assert response.status_code == 200, response.content
    process.refresh_from_db()
    assert process.validated_by == coordinator
    assert process.validated_at
    assert process.validation_comment == 'Validation technique finale coordonnée'
    assert process.consolidation_comment == 'Avis consolidés'


def test_pilotage_transmission_requires_consolidation_then_final_validation(
    expert_factory, user_factory, norme_factory,
):
    coordinator, client = _member(
        expert_factory, user_factory, 'COORDINATOR', 'transmitter',
    )
    process = _process(norme_factory, industrial_completed_at=timezone.now())
    url = f'/ctc/dossiers/{process.pk}/transmettre-pilotage/'
    LegisticReview.objects.create(norme=process.norme, status='REVIEW_COMPLETED')
    ISOReview.objects.create(norme=process.norme, status='APPROVED')
    EcologicalReview.objects.create(norme=process.norme, status='APPROVED')
    EconomicReview.objects.create(norme=process.norme, status='APPROVED')
    ScheduleReview.objects.create(
        norme=process.norme,
        planner_status='APPROVED',
        scientist_status='APPROVED',
    )
    IndustrialConsultation.objects.create(
        norme=process.norme, status='APPROVED',
    )

    assert client.post(url).status_code == 400
    process.consolidation_completed_at = timezone.now()
    process.save(update_fields=['consolidation_completed_at'])
    assert client.post(url).status_code == 400

    process.validated_at = timezone.now()
    process.validated_by = coordinator
    process.save(update_fields=['validated_at', 'validated_by'])
    response = client.post(url)
    assert response.status_code == 200, response.content
    process.refresh_from_db()
    assert process.current_stage == 'SIGNED_OUT'
    assert process.transmitted_to_pilotage_at


def test_fec_decision_requires_companies_evidence_and_feedback(
    expert_factory, user_factory, norme_factory,
):
    fec, client = _member(expert_factory, user_factory, 'INDUSTRIAL', 'fec')
    process = _process(norme_factory)
    review = IndustrialConsultation.objects.create(norme=process.norme, expert=fec)
    url = f'/ctc/consultation-industrielle/{review.pk}/'

    assert client.post(
        url,
        {'status': 'APPROVED', 'companies': 'FEC-01', 'feedback': 'Retour'},
    ).status_code == 400
    response = client.post(url, {
        'status': 'APPROVED',
        'companies': 'FEC-01, FEC-02',
        'evidence': 'PV-CONS-2026-0042',
        'feedback': 'Faisabilité confirmée sous les réserves consignées.',
    })

    assert response.status_code == 200, response.content
    review.refresh_from_db()
    process.refresh_from_db()
    assert review.status == 'APPROVED'
    assert review.companies_consulted == ['FEC-01', 'FEC-02']
    assert review.evidence == 'PV-CONS-2026-0042'
    assert review.fec_feedback
    assert process.industrial_completed_at


def test_returned_dossier_resumes_without_erasing_versions_or_exam_decision(
    expert_factory, user_factory, norme_factory,
):
    coordinator, client = _member(
        expert_factory, user_factory, 'COORDINATOR', 'resume-coord',
    )
    process = _process(
        norme_factory,
        consolidation_completed_at=timezone.now(),
        consolidation_comment='Consolidation conservée',
        returned_to_sc_at=timezone.now(),
        returned_to_sc_by=coordinator,
        validation_comment='Points à corriger',
    )
    version = NormeVersion.objects.create(
        norme=process.norme,
        version_number=1,
        title='Version transmise',
        content='Contenu antérieur',
        summary='Avant renvoi',
        version_author=coordinator.user,
    )
    review = IndustrialConsultation.objects.create(
        norme=process.norme,
        expert=coordinator,
        status='PENDING',
        fec_feedback='Retour historique',
        companies_consulted=['Entreprise historique'],
        evidence='PV-AVANT-CORRECTION',
    )

    response = client.post(
        f'/ctc/dossiers/{process.pk}/validation/',
        {
            'action': 'resume',
            'comment': 'Corrections SC reçues et contrôlées',
            'correction_reference': 'SC-CORR-2026-008',
        },
    )
    assert response.status_code == 200, response.content
    process.refresh_from_db()
    review.refresh_from_db()
    version.refresh_from_db()
    assert process.resumed_from_sc_at
    assert process.returned_to_sc_at
    assert process.returned_to_sc_by == coordinator
    assert process.validation_comment == 'Points à corriger'
    assert process.consolidation_comment == 'Consolidation conservée'
    assert version.content == 'Contenu antérieur'
    assert review.evidence == 'PV-AVANT-CORRECTION'

    assert client.post(
        f'/ctc/dossiers/{process.pk}/validation/',
        {'action': 'validate', 'comment': 'Dossier corrigé validé'},
    ).status_code == 200
    process.refresh_from_db()
    assert process.validated_at
    assert process.returned_to_sc_at


def test_resuming_blocked_task_preserves_dossier_data_and_records_transition(
    expert_factory, user_factory, norme_factory,
):
    assigned, client = _member(expert_factory, user_factory, 'EXECUTIVE', 'task-owner')
    version = NormeVersion.objects.create(
        norme=norme_factory(),
        version_number=1,
        title='Version attachée',
        content='Ne pas supprimer',
    )
    task = Tache.objects.create(
        norme=version.norme,
        titre='Correction de dossier',
        description='Cause du blocage conservée',
        status='BLOCKED',
        progress=35,
        assigned_to=assigned,
        deliverable_reference='DEPOT-ORIGINAL-42',
        review_status='RETURNED',
        due_date=date(2026, 12, 15),
    )

    api_client = APIClient()
    api_client.force_authenticate(user=assigned.user)
    response = api_client.patch(
        f'/api/v1/tasks/tasks/{task.pk}/',
        {'status': 'IN_PROGRESS'},
        format='json',
    )
    assert response.status_code == 200, response.content
    task.refresh_from_db()
    version.refresh_from_db()
    assert task.status == 'IN_PROGRESS'
    assert task.description == 'Cause du blocage conservée'
    assert task.deliverable_reference == 'DEPOT-ORIGINAL-42'
    assert task.progress == 35
    assert task.norme_id == version.norme_id
    assert version.content == 'Ne pas supprimer'
    assert AuditLog.objects.filter(
        content_type='Tache',
        object_id=task.pk,
        changes__status__old='BLOCKED',
        changes__status__new='IN_PROGRESS',
    ).exists()
