from pathlib import Path
from urllib.parse import urlparse
import json
import pytest
from datetime import timedelta
from django.test import Client
from django.utils import timezone
from playwright.sync_api import sync_playwright
from apps.governance.models import MandatOrganisation,PosteOrganisation,CTCMembership,TechnicalCell,CTCProcessus
from apps.governance.st_matrix import prepare_matrix
from apps.governance.st_operations_models import STAccessPolicy
from apps.meetings.models import Reunion,ReunionParticipant
from apps.validation.models import ISOReview
OUT=Path('/home/minato/project/audit_cne_itp_supervise_codex_20261123/06_PREUVES/COMPLETION/BASELINE')
@pytest.mark.django_db(transaction=True)
def test_baseline(live_server,user_factory,expert_factory,norme_factory):
    version=prepare_matrix();version.status='VALIDATED';version.save()
    STAccessPolicy.objects.update_or_create(pk=1,defaults={'version':version,'enabled':True})
    actors={}
    for number in (1,7,15,19):
        exp=expert_factory(user=user_factory(username=f'completion-baseline-{number}',email=f'completion-{number}@example.invalid',first_name=f'Auditeur fictif {number}'))
        post=PosteOrganisation.objects.get(code=f'ST-V3-{number:02}')
        MandatOrganisation.objects.create(expert=exp,poste=post,function=post.title,status='ACTIVE',start_date=timezone.localdate(),appointment_reference='Recette fictive isolée')
        c=Client();c.force_login(exp.user);actors[number]=(exp,c.cookies['sessionid'].value)
    meeting=Reunion.objects.create(type='CTC',titre='Réunion fictive de recette',mode='SALLE',date=timezone.now()+timedelta(hours=2),organisateur=actors[7][0],ordre_jour='Ordre du jour sans valeur officielle')
    ReunionParticipant.objects.create(reunion=meeting,expert=actors[7][0])
    rows=[]
    cases=[(15,'finance','/ctc/','financial'),(7,'ctc_reunions','/ctc/','reunions'),(7,'liste_reunions','/meeting/',None),(7,'details_reunion',f'/meeting/{meeting.pk}/',None),(1,'coordination','/ctc/','coordination'),(19,'communication','/ctc/','communication')]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        for number,label,path,view in cases:
            context=browser.new_context(viewport={'width':1440,'height':1000})
            context.add_cookies([{'name':'sessionid','value':actors[number][1],'url':live_server.url}])
            def route_handler(route):
                url=route.request.url
                if url.startswith(live_server.url):
                    if '/static/' in url:
                        rel=urlparse(url).path.split('/static/',1)[1]
                        files=[Path('/home/minato/project/templates/static')/rel,Path('/home/minato/project/web/static')/rel]
                        file=next((x for x in files if x.is_file()),None)
                        if file:route.fulfill(path=str(file));return
                    route.continue_()
                else:route.abort()
            context.route('**/*',route_handler)
            page=context.new_page();response=page.goto(live_server.url+path,wait_until='domcontentloaded')
            assert response.status==200 and urlparse(page.url).path==path,(label,response.status,page.url)
            if view:
                page.wait_for_function("typeof window.switchView==='function'")
                page.evaluate('(v)=>window.switchView(v)',view)
                page.locator('#view-'+view).wait_for(state='visible')
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT/f'{label}_desktop.png'),full_page=False)
            page.set_viewport_size({'width':390,'height':844})
            page.screenshot(path=str(OUT/f'{label}_mobile.png'),full_page=False)
            rows.append({'page':label,'path':path,'http':response.status,'mobile_overflow':page.evaluate('document.documentElement.scrollWidth>window.innerWidth')})
            print('BASELINE',label,flush=True);context.close()
        browser.close()
    (OUT/'manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
