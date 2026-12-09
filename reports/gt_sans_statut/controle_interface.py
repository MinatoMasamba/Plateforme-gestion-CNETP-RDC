"""Contrôle navigateur en lecture des GT, sans création de dossier ni modification métier."""
import django,json,os,sys
from pathlib import Path
sys.path.insert(0,'/home/minato/project');os.environ['DJANGO_SETTINGS_MODULE']='config.settings_test';django.setup()
from django.test import Client
from apps.core.models import User
from playwright.sync_api import sync_playwright
c=Client();c.force_login(User.objects.get(username='superuser',email__iexact='sourceacademique@gmail.com'))
base='http://127.0.0.1:8001';out=Path('/home/minato/project/reports/gt_sans_statut');results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True);ctx=b.new_context(viewport={'width':1440,'height':1000});ctx.route('https://**/*',lambda r:r.abort());ctx.add_cookies([{'name':'sessionid','value':c.cookies['sessionid'].value,'url':base}]);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base+'/ctc/',wait_until='domcontentloaded',timeout=120000)
 root=page.locator('[data-post6-admin]');root.wait_for(state='visible')
 response=ctx.request.get(base+'/api/v1/st/receptions/catalogue/');assert response.status==200;data=response.json();assert len(data['groups'])==35 and all('status' not in g for g in data['groups'])
 root.locator('[data-admin-tab=reception]').click();form=root.locator('[data-admin-reception-form]');sc=next(s for s in data['scs'] if s['code']=='SC-IT');gt=next(g for g in data['groups'] if g['code']=='SC-IT-GT1')
 form.locator(f'[name=sc_id] option[value="{sc["id"]}"]').wait_for(state='attached');form.locator('[name=sc_id]').select_option(str(sc['id']));form.locator('[name=group_id]').select_option(str(gt['id']))
 labels=form.locator('[name=group_id] option').all_text_contents();assert len(labels)==6 and all('proposé' not in s and 'à confirmer' not in s for s in labels)
 form.locator('[name=group_id]').scroll_into_view_if_needed();page.screenshot(path=str(out/'reception_gt_desktop.png'),animations='disabled');page.set_viewport_size({'width':390,'height':844});form.locator('[name=group_id]').scroll_into_view_if_needed();page.screenshot(path=str(out/'reception_gt_mobile.png'),animations='disabled');assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
 results['reception']={'catalogue_http':200,'gt_count':35,'no_status':True,'mobile_overflow':False,'sc_it_options':labels}
 page.set_viewport_size({'width':1440,'height':1000});response=page.goto(base+'/pilotage/organisation/configuration/gt/',wait_until='domcontentloaded',timeout=120000);assert response.status==200
 assert page.locator('form [name=status]').count()==0
 assert 'Statut et traçabilité' not in page.locator('body').inner_text()
 page.screenshot(path=str(out/'formulaire_gt_desktop.png'),animations='disabled');results['gt_form']={'http':response.status,'status_field':False}
 response=page.goto(base+f'/pilotage/organisation/configuration/gt/{gt["id"]}/',wait_until='domcontentloaded',timeout=120000);assert response.status==200
 assert page.locator('form [name=status]').count()==0
 assert 'Statut' not in page.locator('.pf-summary dt').all_text_contents()
 page.screenshot(path=str(out/'edition_gt_desktop.png'),animations='disabled');page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(out/'edition_gt_mobile.png'),animations='disabled');assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2');page.set_viewport_size({'width':1440,'height':1000})
 results['gt_edit']={'http':response.status,'status_field':False,'status_summary':False,'mobile_overflow':False}
 response=page.goto(base+'/pilotage/organisation/gestion/',wait_until='domcontentloaded',timeout=120000);assert response.status==200
 section=page.get_by_role('heading',name='Groupes de travail',exact=True).locator('..');headers=section.get_by_role('columnheader').all_text_contents();assert 'Statut' not in headers
 section.scroll_into_view_if_needed();page.screenshot(path=str(out/'gestion_gt_desktop.png'),animations='disabled');page.set_viewport_size({'width':390,'height':844});section.scroll_into_view_if_needed();page.screenshot(path=str(out/'gestion_gt_mobile.png'),animations='disabled')
 results['management']={'http':response.status,'gt_headers':headers};results['javascript_errors']=errors;assert not errors
 (out/'verification_interface.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));b.close()
print('PASS : réception, formulaire GT, tableau de gestion sans statut, captures desktop et mobile.')
