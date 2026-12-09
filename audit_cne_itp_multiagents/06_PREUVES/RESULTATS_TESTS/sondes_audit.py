"""Sondes d'audit : assertions du comportement observé, pas tests de conformité."""
import sys
sys.path.insert(0,'/home/minato/project/tests')
import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from apps.governance.models import CTCMembership,TechnicalCell,CTCProcessus
from apps.validation.models import ScheduleReview,IndustrialConsultation,LegisticReview,ISOReview
from web.ctc_views import _initialize_ctc_reviews
from test_st_ged import ged,prepared
from apps.governance import st_ged

def actor(expert_factory,user_factory,role,acronym='TEST',staff=False):
    from apps.experts.models import Structure
    structure=Structure.objects.create(name='Structure fictive '+role,acronym=acronym,category='ADMIN')
    exp=expert_factory(user=user_factory(username='audit_'+role,email='fictif@example.invalid',is_ctc_staff=staff),structure=structure)
    CTCMembership.objects.create(ctc=TechnicalCell.objects.first() or TechnicalCell.objects.create(),expert=exp,role=role)
    return exp

@pytest.mark.django_db
def test_public_anonymous_exposes_synthetic_email(norme_factory):
    from apps.public.models import PublicAmendement
    row=PublicAmendement.objects.create(norme=norme_factory(),proposed_by_name='Personne fictive',proposed_by_email='contribution@example.invalid',title='Essai fictif',description='Audit isolé')
    client=APIClient()
    response=client.get(f'/api/v1/public-amendments/{row.pk}/')
    assert response.status_code==200
    assert response.json()['proposed_by_email']=='contribution@example.invalid'

@pytest.mark.django_db
def test_public_standard_create_accepts_draft(norme_factory):
    norme=norme_factory(status='DRAFT')
    response=APIClient().post('/api/v1/public-amendments/',{'norme':norme.pk,'proposed_by_name':'Fictif','proposed_by_email':'fictif@example.invalid','title':'Audit','description':'Dossier hors enquête'},format='json')
    assert response.status_code==201, response.content
    assert norme.public_amendments.count()==1

@pytest.mark.django_db
def test_methodology_accepts_modification_after_industrial(client,expert_factory,user_factory,norme_factory):
    exp=actor(expert_factory,user_factory,'PLANNER')
    norme=norme_factory();process=CTCProcessus.objects.create(norme=norme,current_stage='INDUSTRIAL',all_reviews_completed=True)
    review=ScheduleReview.objects.create(norme=norme,planner=exp,planner_status='APPROVED',scientist_status='APPROVED')
    client.force_login(exp.user)
    response=client.post(f'/ctc/methodologie/{review.pk}/',{'status':'REJECTED','notes':'Correction fictive'})
    assert response.status_code==200,response.content
    process.refresh_from_db();review.refresh_from_db()
    assert review.planner_status=='REJECTED' and process.current_stage=='INDUSTRIAL' and process.all_reviews_completed

@pytest.mark.django_db
def test_scientist_completed_is_not_completed(client,expert_factory,user_factory,norme_factory):
    exp=actor(expert_factory,user_factory,'SCIENTIFIC')
    norme=norme_factory();CTCProcessus.objects.create(norme=norme,current_stage='MULTI_REVIEW')
    review=ScheduleReview.objects.create(norme=norme,scientist=exp,planner_status='APPROVED')
    client.force_login(exp.user)
    response=client.post(f'/ctc/methodologie/{review.pk}/',{'status':'COMPLETED','notes':'Terminé'})
    assert response.status_code==200,response.content
    review.refresh_from_db();assert not review.is_completed

@pytest.mark.django_db
def test_fec_reject_after_approve_still_transmits(client,expert_factory,user_factory,norme_factory):
    fec=actor(expert_factory,user_factory,'INDUSTRIAL')
    coord=actor(expert_factory,user_factory,'COORDINATOR')
    norme=norme_factory(status='LEGISTIC_REVIEW')
    process=CTCProcessus.objects.create(norme=norme,current_stage='INDUSTRIAL',all_reviews_completed=True)
    review=IndustrialConsultation.objects.create(norme=norme,expert=fec)
    client.force_login(fec.user)
    url=f'/ctc/consultation-industrielle/{review.pk}/'
    assert client.post(url,{'status':'APPROVED'}).status_code==200
    assert client.post(url,{'status':'REJECTED','feedback':'Refus fictif'}).status_code==200
    client.force_login(coord.user)
    response=client.post(f'/ctc/dossiers/{process.pk}/transmettre-pilotage/')
    assert response.status_code==200,response.content
    process.refresh_from_db();review.refresh_from_db()
    assert process.current_stage=='SIGNED_OUT' and review.status=='REJECTED'

@pytest.mark.django_db
def test_returned_dossier_can_still_transmit(client,expert_factory,user_factory,norme_factory):
    coord=actor(expert_factory,user_factory,'COORDINATOR')
    process=CTCProcessus.objects.create(norme=norme_factory(status='LEGISTIC_REVIEW'),current_stage='INDUSTRIAL',all_reviews_completed=True,industrial_completed_at=timezone.now())
    client.force_login(coord.user)
    assert client.post(f'/ctc/dossiers/{process.pk}/validation/',{'action':'return','comment':'Retour fictif SC'}).status_code==200
    response=client.post(f'/ctc/dossiers/{process.pk}/transmettre-pilotage/')
    assert response.status_code==200,response.content
    process.refresh_from_db();assert process.returned_to_sc_at and process.signed_out_at

@pytest.mark.django_db
def test_dashboard_intake_does_not_initialize_reviews(client,expert_factory,user_factory,norme_factory):
    coord=actor(expert_factory,user_factory,'COORDINATOR')
    process=CTCProcessus.objects.create(norme=norme_factory(),received_at=timezone.now(),indexed_at=timezone.now(),sc_report_received_at=timezone.now())
    client.force_login(coord.user)
    response=client.post(f'/ctc/dossiers/{process.pk}/validation/',{'action':'validate','comment':'Entrée fictive'})
    assert response.status_code==200,response.content
    process.refresh_from_db();assert process.current_stage=='MULTI_REVIEW'
    assert not ISOReview.objects.filter(norme=process.norme).exists()
    assert not ScheduleReview.objects.filter(norme=process.norme).exists()

@pytest.mark.django_db
def test_iso_assignment_to_sg_cannot_be_decided(client,expert_factory,user_factory,norme_factory):
    sg=actor(expert_factory,user_factory,'ISO_EXPERT',acronym='SG')
    norme=norme_factory();CTCProcessus.objects.create(norme=norme,current_stage='MULTI_REVIEW')
    _initialize_ctc_reviews(norme)
    review=ISOReview.objects.get(norme=norme);assert review.expert_id==sg.pk
    client.force_login(sg.user)
    response=client.post(f'/ctc/revue/iso/{review.pk}/',{'status':'APPROVED'})
    assert response.status_code==403,response.content

@pytest.mark.django_db
def test_non_jurist_staff_can_validate_other_legistic(client,expert_factory,user_factory,norme_factory):
    exp=actor(expert_factory,user_factory,'IT_ADMIN',staff=True)
    norme=norme_factory();CTCProcessus.objects.create(norme=norme,current_stage='MULTI_REVIEW')
    review=LegisticReview.objects.create(norme=norme)
    client.force_login(exp.user)
    response=client.post(f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/',{'comments':'Validation par IT fictif'},content_type='application/json')
    assert response.status_code==200,response.content
    review.refresh_from_db();assert review.status=='REVIEW_COMPLETED' and review.legist_id is None

@pytest.mark.django_db
def test_three_ged_versions_and_intake(ged,client):
    g=ged;values=prepared(g)
    entries=[]
    for number in range(1,4):
        values['base_version_id']=entries[-1].version_id if entries else 0
        entry=st_ged.index(g.writer,g.process.pk,**values)
        entries.append(entry)
    assert [entry.version.version_number for entry in entries]==[1,2,3]
    st_ged.confirm(g.head,entries[-1].pk,'CONFIRMED','Trois versions synthétiques vérifiées')
    client.force_login(g.coordinator)
    response=client.post(f'/ctc/dossiers/{g.process.pk}/reception/',{'action':'validate_intake'})
    assert response.status_code==200,response.content
    g.process.refresh_from_db();assert g.process.current_stage=='MULTI_REVIEW'
    assert ISOReview.objects.filter(norme=g.process.norme).exists()
    assert {p.kind for p in g.receipt.pieces.all()}=={'PROJECT','VOTE','REPORT'}
