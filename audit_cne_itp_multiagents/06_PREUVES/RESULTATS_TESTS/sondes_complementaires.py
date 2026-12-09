import sys
sys.path.insert(0,'/home/minato/project/tests')
from test_audit_probes import actor
import pytest
from rest_framework.test import APIClient
from django.utils import timezone
from apps.governance.models import CTCProcessus,PlatformFreeze
from apps.validation.models import LegisticReview,EconomicReview,ScheduleReview

@pytest.mark.django_db
def test_public_pending_review_is_anonymous(norme_factory):
    from apps.public.models import PublicAmendement
    PublicAmendement.objects.create(norme=norme_factory(),proposed_by_name='Fictif',proposed_by_email='fictif@example.invalid',title='Audit',description='Synthétique')
    response=APIClient().get('/api/v1/public-amendments/pending_review/')
    assert response.status_code==200,response.content
    assert response.json()[0]['proposed_by_email']=='fictif@example.invalid'

@pytest.mark.django_db
def test_legistic_validates_during_freeze_outside_phase(client,expert_factory,user_factory,norme_factory):
    exp=actor(expert_factory,user_factory,'IT_ADMIN',staff=True)
    process=CTCProcessus.objects.create(norme=norme_factory(),current_stage='SIGNED_OUT')
    review=LegisticReview.objects.create(norme=process.norme)
    freeze=PlatformFreeze.get_solo();freeze.is_locked=True;freeze.save()
    client.force_login(exp.user)
    response=client.post(f'/api/v1/legistic-reviews/{review.pk}/validate-ctc/',{'comments':'Fictif'},content_type='application/json')
    assert response.status_code==200,response.content
    review.refresh_from_db();assert review.status=='REVIEW_COMPLETED'

@pytest.mark.django_db
def test_partial_transmission_persists_after_macro_failure(client,expert_factory,user_factory,norme_factory):
    exp=actor(expert_factory,user_factory,'COORDINATOR')
    process=CTCProcessus.objects.create(norme=norme_factory(status='DRAFT'),current_stage='INDUSTRIAL',all_reviews_completed=True,industrial_completed_at=timezone.now())
    client.force_login(exp.user)
    client.raise_request_exception=False
    response=client.post(f'/ctc/dossiers/{process.pk}/transmettre-pilotage/')
    assert response.status_code==500,response.content
    process.refresh_from_db();process.norme.refresh_from_db()
    assert process.current_stage=='SIGNED_OUT' and process.signed_out_at
    assert process.norme.status=='DRAFT'

@pytest.mark.django_db
def test_economic_approves_without_numbers_or_notes(client,expert_factory,user_factory,norme_factory):
    exp=actor(expert_factory,user_factory,'ECONOMIST')
    norme=norme_factory();CTCProcessus.objects.create(norme=norme,current_stage='MULTI_REVIEW')
    review=EconomicReview.objects.create(norme=norme,expert=exp)
    client.force_login(exp.user)
    response=client.post(f'/ctc/revue/economique/{review.pk}/',{'status':'APPROVED'})
    assert response.status_code==200,response.content
    review.refresh_from_db();assert review.status=='APPROVED' and not review.comments and review.lifecycle_cost_usd is None

@pytest.mark.django_db
def test_scientific_modification_after_signed_out(client,expert_factory,user_factory,norme_factory):
    exp=actor(expert_factory,user_factory,'SCIENTIFIC')
    norme=norme_factory();process=CTCProcessus.objects.create(norme=norme,current_stage='SIGNED_OUT',all_reviews_completed=True)
    review=ScheduleReview.objects.create(norme=norme,scientist=exp,scientist_status='APPROVED',planner_status='APPROVED')
    client.force_login(exp.user)
    response=client.post(f'/ctc/methodologie/{review.pk}/',{'status':'REJECTED','notes':'Refus après sortie fictif'})
    assert response.status_code==200,response.content
    process.refresh_from_db();review.refresh_from_db()
    assert review.scientist_status=='REJECTED' and process.all_reviews_completed and process.current_stage=='SIGNED_OUT'
