from pathlib import Path
from urllib.parse import urlparse
import json
import pytest
from django.test import Client
from django.utils import timezone
from playwright.sync_api import sync_playwright
from apps.governance.models import MandatOrganisation,PosteOrganisation,CTCMembership,TechnicalCell,CTCProcessus
from apps.governance.st_matrix import prepare_matrix
from apps.governance.st_operations_models import STAccessPolicy
from apps.experts.models import Structure
from apps.validation.models import ISOReview
from apps.norms.models import NormeVersion
OUT=Path('/home/minato/project/audit_cne_itp_supervise_codex_20261123/06_PREUVES/COMPLETION/APRES');OUT.mkdir(exist_ok=True)
ROWS=[]
def browser_context(browser, server, cookie):
    ctx=browser.new_context(viewport={'width':1440,'height':1000})
    ctx.add_cookies([{'name':'sessionid','value':cookie,'url':server}])
    def route(r):
        if r.request.url.startswith(server):
            if '/static/' in r.request.url:
                rel=urlparse(r.request.url).path.split('/static/',1)[1]
                for root in ('templates/static','web/static'):
                    file=Path('/home/minato/project')/root/rel
                    if file.is_file():r.fulfill(path=str(file));return
            r.continue_()
        else:r.abort()
    ctx.route('**/*',route)
    return ctx

def capture(page,label):
    for theme in ('light','dark'):
        page.evaluate('(t)=>{document.documentElement.classList.toggle("dark",t==="dark");document.documentElement.dataset.theme=t}',theme)
        for device,w,h in [('desktop',1440,1000),('mobile',390,844)]:
            page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(150)
            page.screenshot(path=str(OUT/f'{label}_{theme}_{device}.png'),full_page=False)
            ROWS.append({'page':label,'theme':theme,'device':device,'overflow':page.evaluate('document.documentElement.scrollWidth>window.innerWidth'),'url':urlparse(page.url).path})
    page.set_viewport_size({'width':1440,'height':1000})
    page.evaluate('document.documentElement.classList.remove("dark")')

def open_view(page,server,view):
    response=page.goto(server+'/ctc/',wait_until='domcontentloaded');assert response.status==200
    page.wait_for_function("typeof window.switchView==='function'")
    page.evaluate('(v)=>window.switchView(v)',view)
    page.locator('#view-'+view).wait_for(state='visible')

@pytest.mark.django_db(transaction=True)
def test_after(live_server,user_factory,expert_factory,norme_factory):
    version=prepare_matrix();version.status='VALIDATED';version.save()
    STAccessPolicy.objects.update_or_create(pk=1,defaults={'version':version,'enabled':True})
    actors={}
    for number in (1,7,13,15,19):
        exp=expert_factory(user=user_factory(username=f'completion-after-{number}',email=f'completion-{number}@example.invalid',first_name=f'Auditeur fictif {number}'))
        post=PosteOrganisation.objects.get(code=f'ST-V3-{number:02}')
        MandatOrganisation.objects.create(expert=exp,poste=post,function=post.title,status='ACTIVE',start_date=timezone.localdate(),appointment_reference='Recette fictive isolée')
        c=Client();c.force_login(exp.user);actors[number]=(exp,c.cookies['sessionid'].value)
    iso_exp=expert_factory(user=user_factory(username='iso-after',email='iso@example.invalid'),structure=Structure.objects.create(name='Structure fictive',acronym='ACGT',category='ADMIN'))
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(name='CTC fictive'),expert=iso_exp,role='ISO_EXPERT')
    norme=norme_factory(title='Texte fictif à examiner',status='LEGISTIC_REVIEW');CTCProcessus.objects.create(norme=norme,current_stage='MULTI_REVIEW')
    review=ISOReview.objects.create(norme=norme,expert=iso_exp)
    NormeVersion.objects.create(norme=norme,version_number=1,title=norme.title,content='Article 1 : texte pédagogique sans valeur officielle.',version_author=iso_exp.user)
    c=Client();c.force_login(iso_exp.user);iso_cookie=c.cookies['sessionid'].value
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=browser_context(b,live_server.url,actors[15][1]);page=ctx.new_page();open_view(page,live_server.url,'financial')
        page.locator('[data-finance-create]').click();form=page.locator('[data-finance-form]')
        for k,v in {'reference':'QA-125','title':'Écriture de recette fictive','amount':'125.50','operation_date':'2026-11-25','source_reference':'Justificatif pédagogique'}.items():form.locator('[name='+k+']').fill(v)
        form.locator('[name=movement]').select_option('DEPENSE');form.locator('[name=currency]').select_option('USD')
        with page.expect_response(lambda r:'/api/v1/st/records/' in r.url and r.request.method=='POST') as res:form.locator('button[type=submit]').click()
        assert res.value.status==201,res.value.text()
        page.get_by_text('Écriture de recette fictive',exact=True).wait_for();capture(page,'finance_saisie')
        head=browser_context(b,live_server.url,actors[13][1]);hp=head.new_page();open_view(hp,live_server.url,'financial')
        hp.get_by_text('Contrôler cette version',exact=True).click();hp.locator('[name=comment]').fill('Contrôle indépendant sur justificatif fictif')
        hp.locator('[name=decision]').select_option('CONFIRMED')
        with hp.expect_response(lambda r:'/confirm/' in r.url and r.request.method=='POST') as res:hp.get_by_role('button',name='Enregistrer le contrôle').click()
        assert res.value.status==200,res.value.text();capture(hp,'finance_confirmation')
        page.reload();page.locator('[data-finance-total=DEPENSE]').get_by_text('125,50',exact=False).wait_for();capture(page,'finance_confirmee')
        mctx=browser_context(b,live_server.url,actors[7][1]);mp=mctx.new_page();open_view(mp,live_server.url,'reunions')
        planner=mp.locator('[data-meeting-planner]');planner.wait_for(state='visible');planner.locator('[name=type]').select_option('CTC')
        planner.locator('[name=mode]').select_option('SALLE');planner.locator('[name=timing]').select_option('now');planner.locator('[name=titre]').fill('Réunion immédiate fictive')
        capture(mp,'reunions_creation')
        with mp.expect_response(lambda r:'/api/v1/reunions/' in r.url and r.request.method=='POST') as res:planner.locator('[data-meeting-submit]').click()
        assert res.value.status==201,res.value.text()
        mp.wait_for_url('**/meeting/**');mp.get_by_role('link',name='Rejoindre',exact=False).first.wait_for();capture(mp,'reunion_creee')
        created_url=mp.url
        mp.goto(live_server.url+'/meeting/',wait_until='domcontentloaded');mp.get_by_text('Réunion immédiate fictive',exact=True).wait_for();capture(mp,'liste_reunions_apres_creation')
        mp.locator('[data-meeting-open-planner]').click();mp.locator('[data-meeting-planner]').wait_for(state='visible');capture(mp,'liste_reunions_formulaire')
        mp.goto(created_url,wait_until='domcontentloaded')
        mp.get_by_role('link',name='Rejoindre',exact=False).first.click();mp.wait_for_url('**/salle/**');mp.locator('#status-message').wait_for();mp.wait_for_timeout(1000);capture(mp,'reunion_salle')
        ictx=browser_context(b,live_server.url,iso_cookie);ip=ictx.new_page();response=ip.goto(live_server.url+f'/ctc/norme/{norme.pk}/lecture/',wait_until='domcontentloaded');assert response.status==200
        ip.locator('[data-review-form]').wait_for();capture(ip,'examen_iso_avant_decision')
        ip.locator('[name=notes]').fill('Comparaison pédagogique effectuée. Avis fictif motivé.');ip.locator('[name=iso_references]').fill('ISO — référence pédagogique')
        with ip.expect_response(lambda r:'/ctc/revue/' in r.url and r.request.method=='POST') as res:ip.get_by_role('button',name='Accepter l’examen').click()
        assert res.value.status==200,res.value.text()
        ip.locator('[data-review-reload]').click();ip.locator('[name=notes]').wait_for();capture(ip,'examen_iso_enregistre')
        b.close()
    review.refresh_from_db();assert review.status=='APPROVED' and review.iso_references=='ISO — référence pédagogique'
    (OUT/'manifest.json').write_text(json.dumps(ROWS,ensure_ascii=False,indent=2))
    assert not any(row['overflow'] for row in ROWS),ROWS
