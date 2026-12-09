import json
from pathlib import Path
from urllib.parse import urlparse
import pytest
from playwright.sync_api import sync_playwright
from django.test import Client
from apps.governance.models import CTCMembership,TechnicalCell,CTCProcessus
from apps.experts.models import Structure
from apps.validation.models import ISOReview,EcologicalReview,EconomicReview,ScheduleReview,IndustrialConsultation
ROLES=[('coordonnateur_principal','COORDINATOR','CAB'),('coordonnateur_adjoint','VICE_COORDINATOR','SG'),('assistant_executif','EXECUTIVE','CAB'),('veille_acgt','ISO_EXPERT','ACGT'),('veille_sg','ISO_EXPERT','SG'),('expert_juridique','LEGAL','CAB'),('sauvegardes_ci','ENVIRONMENTAL','CI'),('planification_recons','PLANNER','RECO'),('economiste_foner','ECONOMIST','FONER'),('scientifique_inbtp','SCIENTIFIC','INBTP'),('gaf','ACCOUNTANT','CAB'),('responsable_enquetes','ENQUIRY_MANAGER','CAB'),('liaison_fec','INDUSTRIAL','FEC'),('communicateur','COMMUNICATOR','CAB'),('sig_beau','CARTOGRAPHER','BEAU'),('sig_ovd','CARTOGRAPHER','OVD'),('operateur_saisie','DATA_ENTRY','SG'),('it_btc','IT_ADMIN','BTC'),('it_sg_itp','IT_ADMIN','SG')]
OUT=Path('/home/minato/project/audit_cne_itp_supervise_codex_20261123/06_PREUVES')

@pytest.mark.django_db(transaction=True)
def test_nineteen_legacy_browser_roles(live_server,client,user_factory,expert_factory,norme_factory):
    cell=TechnicalCell.objects.create(name='Cellule audit fictive')
    actors=[]
    for i,(sub,role,acronym) in enumerate(ROLES,1):
        structure=Structure.objects.create(name=f'Structure fictive {i}',acronym=acronym,category='ADMIN')
        exp=expert_factory(user=user_factory(username=f'audit-role-{i}',email=f'role-{i}@example.invalid',first_name=f'Auditeur {i}',is_ctc_staff=True),structure=structure)
        CTCMembership.objects.create(ctc=cell,expert=exp,role=role)
        session_client=Client()
        session_client.force_login(exp.user)
        actors.append((sub,exp,session_client.cookies['sessionid'].value))
    norme=norme_factory(title='Dossier synthétique sans valeur officielle',status='LEGISTIC_REVIEW')
    CTCProcessus.objects.create(norme=norme,current_stage='MULTI_REVIEW')
    ISOReview.objects.create(norme=norme,expert=actors[3][1])
    EcologicalReview.objects.create(norme=norme,expert=actors[6][1])
    EconomicReview.objects.create(norme=norme,expert=actors[8][1])
    ScheduleReview.objects.create(norme=norme,planner=actors[7][1],scientist=actors[9][1])
    IndustrialConsultation.objects.create(norme=norme,expert=actors[12][1])
    results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        for i,(sub,exp,session_cookie) in enumerate(actors,1):
            ctx=browser.new_context(viewport={'width':1440,'height':1000})
            ctx.add_cookies([{'name':'sessionid','value':session_cookie,'url':live_server.url}])
            def routes(route):
                url=route.request.url
                if url.startswith(live_server.url):
                    if '/static/' in url:
                        rel=urlparse(url).path.split('/static/',1)[1]
                        candidates=[Path('/home/minato/project/templates/static')/rel,Path('/home/minato/project/web/static')/rel]
                        path=next((x for x in candidates if x.is_file()),None)
                        if path:
                            route.fulfill(path=str(path));return
                    route.continue_()
                else:route.abort()
            ctx.route('**/*',routes)
            page=ctx.new_page()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            response=page.goto(live_server.url+'/ctc/',wait_until='domcontentloaded')
            page.locator('body').wait_for()
            page.wait_for_timeout(150)
            print('UI',i,sub,urlparse(page.url).path,flush=True)
            assert response.status==200 and urlparse(page.url).path=='/ctc/', (sub,response.status,urlparse(page.url).path)
            row={'role':sub,'http_status':response.status,'url_path':urlparse(page.url).path,'js_errors':errors,'desktop_screenshot':f'CAPTURES/{i:02}_{sub}_desktop.png'}
            page.screenshot(path=str(OUT/row['desktop_screenshot']),full_page=False)
            if sub in ('veille_acgt','veille_sg','planification_recons','scientifique_inbtp','liaison_fec'):
                try:
                    page.evaluate("window.switchView('assignations')")
                    page.wait_for_timeout(300)
                    row['assignations_buttons']=page.locator('button:visible').all_text_contents()
                    row['decision_buttons_visible']=page.get_by_role('button',name='Accepter',exact=True).count()
                    page.screenshot(path=str(OUT/f'CAPTURES/{i:02}_{sub}_assignations.png'),full_page=False)
                except Exception as e:row['assignations_error']=type(e).__name__
            page.set_viewport_size({'width':390,'height':844})
            page.screenshot(path=str(OUT/f'CAPTURES/{i:02}_{sub}_mobile.png'),full_page=False)
            row['mobile_horizontal_overflow']=page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
            results.append(row)
            ctx.close()
        browser.close()
    (OUT/'RESULTATS_TESTS/ui_19_roles.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    assert len(results)==19
