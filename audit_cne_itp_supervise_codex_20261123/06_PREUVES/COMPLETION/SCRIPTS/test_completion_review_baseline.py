from pathlib import Path
import pytest
from django.test import Client
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from apps.experts.models import Structure
from apps.governance.models import CTCMembership, TechnicalCell, CTCProcessus
from apps.validation.models import ISOReview
from apps.norms.models import NormeVersion
@pytest.mark.django_db(transaction=True)
def test_review_baseline(live_server,user_factory,expert_factory,norme_factory):
    exp=expert_factory(user=user_factory(username='review-before',email='review@example.invalid',first_name='Auditeur fictif'),structure=Structure.objects.create(name='Structure fictive',acronym='ACGT',category='ADMIN'))
    CTCMembership.objects.create(ctc=TechnicalCell.objects.create(name='CTC fictive'),expert=exp,role='ISO_EXPERT')
    norme=norme_factory(title='Texte fictif à examiner',status='LEGISTIC_REVIEW');CTCProcessus.objects.create(norme=norme,current_stage='MULTI_REVIEW')
    ISOReview.objects.create(norme=norme,expert=exp)
    NormeVersion.objects.create(norme=norme,version_number=1,title=norme.title,content='Article 1 : texte pédagogique sans valeur officielle.',version_author=exp.user)
    c=Client();c.force_login(exp.user);cookie=c.cookies['sessionid'].value
    out=Path('/home/minato/project/audit_cne_itp_supervise_codex_20261123/06_PREUVES/COMPLETION/BASELINE')
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=b.new_context(viewport={'width':1440,'height':1000});ctx.add_cookies([{'name':'sessionid','value':cookie,'url':live_server.url}])
        def route(r):
            if r.request.url.startswith(live_server.url):
                if '/static/' in r.request.url:
                    rel=urlparse(r.request.url).path.split('/static/',1)[1];f=Path('/home/minato/project/templates/static')/rel
                    if f.is_file():r.fulfill(path=str(f));return
                r.continue_()
            else:r.abort()
        ctx.route('**/*',route);page=ctx.new_page();response=page.goto(live_server.url+f'/ctc/norme/{norme.pk}/lecture/',wait_until='domcontentloaded')
        assert response.status==200
        page.screenshot(path=str(out/'examen_iso_desktop.png'),full_page=False)
        page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(out/'examen_iso_mobile.png'),full_page=False)
        b.close()
