"""Transitions CTC complètes : avis actuels, phases et écritures atomiques."""
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.core.models import AuditLog
from apps.experts.models import Structure
from apps.governance.models import CTCMembership, CTCProcessus, TechnicalCell, PlatformFreeze
from apps.governance.ctc_workflow import validate_intake, transmit_to_pilotage
from apps.validation.models import (
    ISOReview, LegisticReview, EconomicReview, EcologicalReview,
    ScheduleReview, IndustrialConsultation,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def team(user_factory, expert_factory):
    cell = TechnicalCell.objects.create(name='CTC fictive')
    result = {}
    for role in ('COORDINATOR', 'VICE_COORDINATOR', 'INDUSTRIAL', 'PLANNER', 'SCIENTIFIC', 'LEGAL', 'ENVIRONMENTAL', 'ECONOMIST'):
        expert = expert_factory(user=user_factory(username='workflow-' + role, email=role.lower()+'@example.invalid'))
        CTCMembership.objects.create(ctc=cell, expert=expert, role=role)
        result[role] = expert
    for name, acronym in [('SG', 'SG'), ('ACGT', 'ACGT')]:
        structure = Structure.objects.create(name='Structure fictive '+name, acronym=acronym, category='ADMIN')
        expert = expert_factory(user=user_factory(username='workflow-'+name, email=name.lower()+'@example.invalid'), structure=structure)
        CTCMembership.objects.create(ctc=cell, expert=expert, role='ISO_EXPERT')
        result[name] = expert
    return result


def intake(norme):
    return CTCProcessus.objects.create(norme=norme, received_at=timezone.now(),
        indexed_at=timezone.now(), sc_report_received_at=timezone.now())


def complete_reviews(process, team):
    LegisticReview.objects.update_or_create(norme=process.norme, defaults={'legist':team['LEGAL'], 'status':'REVIEW_COMPLETED'})
    for model, expert in [(ISOReview, team['ACGT']), (EconomicReview, team['ECONOMIST']), (EcologicalReview, team['ENVIRONMENTAL'])]:
        model.objects.update_or_create(norme=process.norme, defaults={'expert':expert,'status':'APPROVED'})
    ScheduleReview.objects.update_or_create(norme=process.norme, defaults={
        'planner':team['PLANNER'], 'scientist':team['SCIENTIFIC'],
        'planner_status':'APPROVED', 'scientist_status':'APPROVED'})
    process.check_all_reviews()
    IndustrialConsultation.objects.update_or_create(norme=process.norme, defaults={'expert':team['INDUSTRIAL'],'status':'APPROVED'})
    process.industrial_completed_at = timezone.now()
    process.consolidation_completed_at = timezone.now()
    process.validated_at = timezone.now()
    process.validated_by = team['COORDINATOR']
    process.save(update_fields=[
        'industrial_completed_at', 'consolidation_completed_at',
        'validated_at', 'validated_by', 'updated_at',
    ])


@pytest.mark.parametrize('route', ['reception', 'validation'])
def test_both_intake_paths_create_every_review_and_assign_only_acgt(client,team,norme_factory,route):
    p=intake(norme_factory(status='LEGISTIC_REVIEW'))
    client.force_login(team['COORDINATOR'].user)
    payload={'action':'validate_intake'} if route=='reception' else {'action':'validate','comment':'Contrôle complet'}
    response=client.post(f'/ctc/dossiers/{p.pk}/{route}/',payload)
    assert response.status_code==200,response.content
    p.refresh_from_db()
    assert p.current_stage=='MULTI_REVIEW' and p.intake_validated_by==team['COORDINATOR']
    assert ISOReview.objects.get(norme=p.norme).expert==team['ACGT']
    assert LegisticReview.objects.filter(norme=p.norme).exists()
    assert ScheduleReview.objects.get(norme=p.norme).planner==team['PLANNER']


def test_nominal_reviews_to_pilotage_rechecks_current_opinions(team,norme_factory):
    p=validate_intake(intake(norme_factory(status='LEGISTIC_REVIEW')),team['COORDINATOR'])
    complete_reviews(p,team)
    p=transmit_to_pilotage(p,team['COORDINATOR'])
    p.norme.refresh_from_db()
    assert p.current_stage=='SIGNED_OUT' and p.norme.status=='PILOTAGE_REVIEW'
    assert AuditLog.objects.filter(object_id=p.pk,changes__action='transmit_pilotage').exists()
    with pytest.raises(ValidationError):transmit_to_pilotage(p,team['COORDINATOR'])


def test_rejected_fec_clears_completion_and_blocks_transmission(client,team,norme_factory):
    p=validate_intake(intake(norme_factory(status='LEGISTIC_REVIEW')),team['COORDINATOR'])
    complete_reviews(p,team)
    fec=IndustrialConsultation.objects.get(norme=p.norme)
    client.force_login(team['INDUSTRIAL'].user)
    response=client.post(f'/ctc/consultation-industrielle/{fec.pk}/',{'status':'REJECTED','feedback':'Réserves industrielles motivées'})
    assert response.status_code==200,response.content
    p.refresh_from_db();assert p.industrial_completed_at is None
    with pytest.raises(ValidationError):transmit_to_pilotage(p,team['COORDINATOR'])
    p.refresh_from_db();assert not p.signed_out_at


def test_rejected_current_review_cannot_be_hidden_by_cached_complete_flag(team,norme_factory):
    p=validate_intake(intake(norme_factory(status='LEGISTIC_REVIEW')),team['COORDINATOR']);complete_reviews(p,team)
    ISOReview.objects.filter(norme=p.norme).update(status='REJECTED')
    assert p.all_reviews_completed
    with pytest.raises(ValidationError):transmit_to_pilotage(p,team['COORDINATOR'])
    assert p.check_all_reviews() is False
    p.refresh_from_db();assert not p.all_reviews_completed and not p.signed_out_at


def test_returned_dossier_is_blocked_on_every_transition(client,team,norme_factory):
    p=validate_intake(intake(norme_factory(status='LEGISTIC_REVIEW')),team['COORDINATOR']);complete_reviews(p,team)
    p.validated_at = None
    p.validated_by = None
    p.save(update_fields=['validated_at', 'validated_by'])
    client.force_login(team['COORDINATOR'].user)
    assert client.post(f'/ctc/dossiers/{p.pk}/validation/',{'action':'return','comment':'Pièce SC à reprendre'}).status_code==200
    assert client.post(f'/ctc/dossiers/{p.pk}/transmettre-pilotage/').status_code==409
    p.refresh_from_db();assert not p.signed_out_at


def test_incompatible_macro_state_leaves_no_partial_signed_out(client,team,norme_factory):
    p=intake(norme_factory(status='DRAFT'));p.current_stage='MULTI_REVIEW';p.save();complete_reviews(p,team)
    client.force_login(team['COORDINATOR'].user)
    response=client.post(f'/ctc/dossiers/{p.pk}/transmettre-pilotage/')
    assert response.status_code==409,response.content
    p.refresh_from_db();p.norme.refresh_from_db()
    assert p.current_stage=='INDUSTRIAL' and not p.signed_out_at and p.norme.status=='DRAFT'


@pytest.mark.parametrize('role,field', [('PLANNER','planner'),('SCIENTIFIC','scientist')])
@pytest.mark.parametrize('phase',['RECEPTION','INDUSTRIAL','SIGNED_OUT'])
def test_methodology_cannot_change_opinion_outside_parallel_phase(client,team,norme_factory,role,field,phase):
    p=CTCProcessus.objects.create(norme=norme_factory(),current_stage=phase,all_reviews_completed=True)
    review=ScheduleReview.objects.create(norme=p.norme,planner=team['PLANNER'],scientist=team['SCIENTIFIC'],planner_status='APPROVED',scientist_status='APPROVED')
    client.force_login(team[role].user)
    response=client.post(f'/ctc/methodologie/{review.pk}/',{'status':'REJECTED','notes':'Avis corrigé motivé'})
    assert response.status_code==400,response.content
    review.refresh_from_db();assert getattr(review,field+'_status')=='APPROVED'


def test_methodology_rejects_ambiguous_completed_and_records_dates(client,team,norme_factory):
    p=CTCProcessus.objects.create(norme=norme_factory(),current_stage='MULTI_REVIEW')
    review=ScheduleReview.objects.create(norme=p.norme,scientist=team['SCIENTIFIC'])
    client.force_login(team['SCIENTIFIC'].user)
    assert client.post(f'/ctc/methodologie/{review.pk}/',{'status':'COMPLETED','notes':'Fini'}).status_code==400
    assert client.post(f'/ctc/methodologie/{review.pk}/',{'status':'APPROVED'}).status_code==400
    assert client.post(f'/ctc/methodologie/{review.pk}/',{'status':'APPROVED','notes':'Méthode vérifiée'}).status_code==200
    review.refresh_from_db();assert review.review_start_date and review.review_end_date


def test_intake_and_reviews_reject_phoenix_and_freeze(client,team,norme_factory):
    p=intake(norme_factory(circuit_version='PHOENIX'))
    client.force_login(team['COORDINATOR'].user)
    assert client.post(f'/ctc/dossiers/{p.pk}/validation/',{'action':'validate','comment':'Tentative'}).status_code==400
    freeze=PlatformFreeze.get_solo();freeze.is_locked=True;freeze.save()
    assert client.post(f'/ctc/dossiers/{p.pk}/transmettre-pilotage/').status_code==423


def test_legacy_reader_does_not_expose_phoenix_dossier(client, team, norme_factory):
    norme = norme_factory(circuit_version='PHOENIX')
    client.force_login(team['ACGT'].user)
    assert client.get(f'/ctc/norme/{norme.pk}/lecture/').status_code == 403


def test_unconfirmed_coordinator_post_cannot_validate_intake(user_factory, expert_factory):
    from django.core.exceptions import PermissionDenied
    from apps.governance.models import MandatOrganisation, PosteOrganisation
    from apps.governance.st_matrix import prepare_matrix
    from apps.governance.st_operations_models import STAccessPolicy
    from apps.governance.ctc_workflow import coordinator_context
    version = prepare_matrix()
    version.status = 'VALIDATED'
    version.save()
    STAccessPolicy.objects.update_or_create(pk=1, defaults={'version': version, 'enabled': True})
    post = PosteOrganisation.objects.get(code='ST-V3-01')
    post.status = 'PROPOSED'
    post.save()
    expert = expert_factory(user=user_factory(username='unconfirmed-coordinator'))
    MandatOrganisation.objects.create(expert=expert, poste=post, function=post.title,
        status='ACTIVE', start_date=timezone.localdate(), appointment_reference='Recette fictive')
    with pytest.raises(PermissionDenied):
        coordinator_context(expert)
