import pytest
from django.test import Client
from playwright.sync_api import sync_playwright
from tests.test_institutional_dispatch import setup_dispatch
from test_completion_after import browser_context,capture,OUT,ROWS,open_view
from apps.messaging.dispatch_models import InstitutionalDispatch

@pytest.mark.django_db(transaction=True)
def test_communication_browser(live_server,setup_dispatch):
    env=setup_dispatch;member=env['expert']('Destinataire-fictif');env['assign'](member)
    user=env['sender'](19);c=Client();c.force_login(user);cookie=c.cookies['sessionid'].value
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=browser_context(b,live_server.url,cookie);page=ctx.new_page();open_view(page,live_server.url,'communication')
        page.locator('[data-comm-fields]').wait_for(state='visible')
        page.wait_for_function('!document.querySelector("[data-comm-fields]").disabled')
        page.locator('[data-comm-target]').select_option(f'SC:{env["sc"].pk}')
        page.locator('[data-comm-subject]').fill('Transmission de recette fictive')
        page.locator('[data-comm-body]').fill('Message pédagogique à une cible confirmée de recette.')
        capture(page,'communication_composition')
        with page.expect_response(lambda r:'/api/v1/communications/' in r.url and r.request.method=='POST') as res:page.locator('[data-comm-send]').click()
        assert res.value.status==201,res.value.text()
        page.locator('[data-comm-list]').get_by_text('Transmission de recette fictive',exact=True).wait_for()
        page.locator('[data-comm-list] button').first.click();page.locator('[data-comm-detail]').wait_for(state='visible')
        capture(page,'communication_envoyee')
        b.close()
    assert InstitutionalDispatch.objects.count()==1
    row=InstitutionalDispatch.objects.get();assert row.recipients.get().email_sent_at is None
