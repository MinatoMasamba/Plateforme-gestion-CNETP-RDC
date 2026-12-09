import pytest,json
from datetime import timedelta
from django.test import Client
from django.utils import timezone
from playwright.sync_api import sync_playwright
from apps.governance.models import MandatOrganisation,PosteOrganisation
from apps.governance.st_matrix import prepare_matrix
from apps.governance.st_operations_models import STAccessPolicy
from apps.meetings.models import Reunion,ReunionParticipant
from test_completion_after import browser_context,capture,OUT,ROWS

@pytest.mark.django_db(transaction=True)
def test_invitation_browser(live_server,user_factory,expert_factory):
    version=prepare_matrix();version.status='VALIDATED';version.save()
    STAccessPolicy.objects.update_or_create(pk=1,defaults={'version':version,'enabled':True})
    actors={}
    for number in (7,18):
        exp=expert_factory(user=user_factory(username=f'invitation-{number}',first_name=f'Invité fictif {number}',email=f'invitation-{number}@example.invalid'))
        post=PosteOrganisation.objects.get(code=f'ST-V3-{number:02}')
        MandatOrganisation.objects.create(expert=exp,poste=post,function=post.title,status='ACTIVE',start_date=timezone.localdate(),appointment_reference='Recette isolée')
        c=Client();c.force_login(exp.user);actors[number]=(exp,c.cookies['sessionid'].value)
    meeting=Reunion.objects.create(type='CTC',titre='Invitation de recette fictive',mode='SALLE',date=timezone.now(),organisateur=actors[7][0])
    ReunionParticipant.objects.create(reunion=meeting,expert=actors[7][0])
    future=Reunion.objects.create(type='CTC',titre='Réunion planifiée fictive',mode='SALLE',date=timezone.now()+timedelta(days=3),organisateur=actors[7][0])
    ReunionParticipant.objects.create(reunion=future,expert=actors[7][0])
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=browser_context(b,live_server.url,actors[7][1]);page=ctx.new_page()
        page.goto(live_server.url+f'/meeting/{meeting.pk}/',wait_until='domcontentloaded')
        select=page.locator('[data-meeting-invite] [name=expert]');select.locator(f'option[value="{actors[18][0].pk}"]').wait_for(state='attached')
        select.select_option(str(actors[18][0].pk));page.locator('[data-meeting-invite]').scroll_into_view_if_needed();capture(page,'reunion_invitation_preparee')
        with page.expect_response(lambda r:'/participants/' in r.url and r.request.method=='POST') as res:page.get_by_role('button',name='Envoyer l’invitation').click()
        assert res.value.status==201,res.value.text()
        page.wait_for_load_state('domcontentloaded');page.get_by_text('2 invités',exact=True).wait_for();capture(page,'reunion_invitation_enregistree')
        invited=browser_context(b,live_server.url,actors[18][1]);ip=invited.new_page();response=ip.goto(live_server.url+f'/meeting/{meeting.pk}/',wait_until='domcontentloaded');assert response.status==200
        ip.get_by_role('link',name='Rejoindre la salle',exact=True).click();ip.wait_for_url('**/salle/**');ip.get_by_text("Le service de visioconférence n'est pas configuré.",exact=True).wait_for();capture(ip,'reunion_invite_acces')
        response=page.goto(live_server.url+f'/meeting/{future.pk}/',wait_until='domcontentloaded');assert response.status==200
        assert page.get_by_role('link',name='Rejoindre la salle',exact=True).count()==0
        page.get_by_text('Salle non ouverte',exact=True).wait_for();capture(page,'reunion_planifiee_attente')
        b.close()
    assert ReunionParticipant.objects.filter(reunion=meeting,expert=actors[18][0]).exists()
    assert not any(r['overflow'] for r in ROWS)
    (OUT/'manifest_invitations.json').write_text(json.dumps(ROWS,ensure_ascii=False,indent=2))
