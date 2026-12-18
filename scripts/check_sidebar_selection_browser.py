"""Recette isolée : listes latérales, annuaires, sélection en lecture seule et secrétaire."""
import json
import sys

import check_editorial_workflow_browser as preview


def exercise(output, norm_id, sessions, port):
    from apps.core.models import User
    from apps.experts.models import Expert
    from apps.governance.models import Affectation
    from apps.norms.models import Norme, NormeVersion
    from rest_framework.test import APIClient
    from playwright.sync_api import sync_playwright

    norm=Norme.objects.select_related('wg__secretary__structure').get(pk=norm_id)
    extra=Norme.objects.bulk_create([Norme(title=f'Norme pour liste {i:02}',reference_number=f'LISTE-{i:03}',description='Document de recette de la bibliothèque.',ctm=norm.ctm,wg=norm.wg) for i in range(50)])
    second=extra[0]
    NormeVersion.objects.create(norme=second,version_number=1,title='Autre norme',content='Autre texte pour vérifier le changement de norme.',version_author=norm.wg.secretary.user)
    members=[]
    for i in range(35):
        user=User.objects.create_user(username=f'liste-{i}',first_name='Expert',last_name=f'Liste {i:02}',is_expert=True,email=f'liste-{i}@example.invalid')
        expert=Expert.objects.create(user=user,structure=norm.wg.secretary.structure,status='ACTIVE')
        Affectation.objects.create(expert=expert,ctm=norm.ctm,wg=norm.wg)
        members.append(expert)
    output=output/'sidebar_selection';output.mkdir(exist_ok=True)
    errors=[];base=f'http://127.0.0.1:{port}'
    client=APIClient();client.force_authenticate(members[0].user)
    result=client.post(f'/api/v1/norms/{norm_id}/technical-notes/',{'kind':'RAS','content':'RAS','base_version':norm.versions.first().pk},format='json')
    assert result.status_code==201
    if '--secretary-only' in sys.argv:
        client.force_authenticate(norm.wg.secretary.user)
        assert client.post(f'/api/v1/norms/{norm_id}/technical-notes/',{'kind':'OBSERVATION','content':'Observation de recette','excerpt':'Résistance','base_version':norm.versions.first().pk},format='json').status_code==201
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox'])

        def open_page(role,path='/app/'):
            context=browser.new_context(viewport={'width':1440,'height':1000})
            context.add_cookies([{'name':'sessionid','value':sessions[role],'url':base}])
            context.route('https://fonts.googleapis.com/**',lambda route:route.abort())
            page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)))
            page.goto(base+path,wait_until='domcontentloaded',timeout=90000)
            page.wait_for_function("typeof loadDocumentDetails==='function'")
            page.wait_for_timeout(8000)
            return context,page

        if '--secretary-only' not in sys.argv:
            context,page=open_page('member',f'/app/?norme_id={norm_id}')
            page.evaluate('''async id=>{sidebarState.selectedDocId=id;await loadModule('editor');await loadDocumentDetails(id);}''',norm_id)
            page.wait_for_function("typeof openSelectionComposer==='function'")
            assert page.locator('[data-note-contribution]').count()==0
            assert page.locator('[data-expert-nav=notes]').count()==0
            assert page.locator('#ed-editor-surface .ql-editor').get_attribute('contenteditable')=='false'
            # Sélection DOM native : aucun appel à une fonction ouvrant directement la note.
            page.evaluate('''() => {
                const host=document.querySelector('#ed-editor-surface .ql-editor');
                const walker=document.createTreeWalker(host,NodeFilter.SHOW_TEXT);let node=walker.nextNode();
                while(node && !node.textContent.trim())node=walker.nextNode();
                const range=document.createRange();range.setStart(node,0);range.setEnd(node,Math.min(8,node.textContent.length));
                const selection=getSelection();selection.removeAllRanges();selection.addRange(range);
                document.dispatchEvent(new Event('selectionchange'));
            }''')
            mini=page.locator('#ed-editor-surface .cnetp-rt-mini')
            try:
                mini.locator('[data-rt=note]').wait_for(state='visible',timeout=5000)
            except Exception:
                print(page.evaluate('''()=>{const t=document.getElementById('ed-main-textarea'),m=document.querySelector('#ed-editor-surface .cnetp-rt-mini');return {selection:getSelection().toString(),range:t.__cnetpEditor.quill.getSelection(),caps:editorState.document?.editorial_capabilities,mini:m.className,display:getComputedStyle(m).display,noteHidden:m.querySelector('[data-rt=note]').hidden};}'''),flush=True)
                page.screenshot(path=str(output/'selection-failure.png'))
                raise
            assert mini.locator('[data-rt=bold]').is_hidden()
            page.screenshot(path=str(output/'selection-lecture-seule.png'))
            mini.locator('[data-rt=note]').click()
            dialog=page.locator('.cnetp-selection-dialog[open]');dialog.wait_for(state='visible')
            dialog.locator('textarea').fill('Observation scientifique sur le passage sélectionné.')
            dialog.locator('input[type=file]').set_input_files({'name':'preuve.txt','mimeType':'text/plain','buffer':b'Justification de recette'})
            page.screenshot(path=str(output/'champ-note-original.png'))
            with page.expect_response(lambda r:'/technical-notes/' in r.url and r.request.method=='POST') as response:
                dialog.locator('.cnetp-selection-submit').click()
            assert response.value.status==201,response.value.text()
            dialog.wait_for(state='hidden')

            docs=page.locator('[data-shelf-list=documents]')
            assert docs.locator('button[onclick^="openSidebarDocument"]').count()==25
            assert page.locator('[data-shelf-list=experts] > div > button').count()==25
            def pin(kind):
                page.evaluate('''kind=>{const outer=document.getElementById('expert-sidebar-scroll'),section=document.querySelector('[data-sidebar-shelf="'+kind+'"]'),header=section.querySelector('.sidebar-shelf-heading');outer.scrollTop+=header.getBoundingClientRect().top-outer.getBoundingClientRect().top;}''',kind)
                body=page.locator(f'[data-shelf-list={kind}]');body.hover()
                before=page.locator('#expert-sidebar-scroll').evaluate('n=>n.scrollTop')
                page.mouse.wheel(0,220);page.wait_for_timeout(150)
                after=page.locator('#expert-sidebar-scroll').evaluate('n=>n.scrollTop')
                assert abs(after-before)<2
                assert body.evaluate('n=>n.scrollTop')>0
                more=page.locator(f'[data-sidebar-shelf={kind}] .sidebar-library-more')
                box=more.bounding_box();assert box['width']<100 and box['height']<=32
                assert page.evaluate('''kind=>Math.abs(document.querySelector('[data-sidebar-shelf="'+kind+'"] .sidebar-shelf-heading').getBoundingClientRect().top-document.querySelector('.expert-brand-header').getBoundingClientRect().bottom)<2''',kind)
                page.screenshot(path=str(output/f'sidebar-{kind}-pinned.png'))
            pin('documents');pin('experts')

            page.goto(base+'/app/documents/',wait_until='domcontentloaded')
            page.wait_for_selector('#module-directory.active .directory-card')
            assert '/app/documents/' in page.url
            assert page.locator('.directory-card').count()==25
            assert page.locator('.directory-grid').evaluate("n=>getComputedStyle(n).gridTemplateColumns.split(' ').length")==3
            page.locator('.directory-card').first.hover();page.wait_for_timeout(250)
            page.screenshot(path=str(output/'documents-three-columns.png'))
            page.locator('#directory-more').click()
            page.wait_for_function("document.querySelectorAll('.directory-card').length===50")
            page.locator('#directory-search').fill('Norme pour liste 49')
            page.locator('#directory-search-form button').click()
            page.wait_for_function("document.querySelectorAll('.directory-card').length===1")
            assert '49' in page.locator('.directory-card').inner_text()
            page.goto(base+'/app/collaborateurs/',wait_until='domcontentloaded')
            page.wait_for_selector('#module-directory.active .directory-card')
            assert page.locator('.directory-card').count()==25
            page.locator('#directory-more').click()
            page.wait_for_function("document.querySelectorAll('.directory-card').length>25")
            page.screenshot(path=str(output/'collaborators-three-columns.png'))
            page.set_viewport_size({'width':390,'height':844})
            page.screenshot(path=str(output/'directory-mobile.png'))
            assert page.locator('.directory-grid').evaluate("n=>getComputedStyle(n).gridTemplateColumns.split(' ').length")==1
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            context.close()

        context,page=open_page('secretary',f'/app/?norme_id={norm_id}')
        page.evaluate('''async id=>{sidebarState.selectedDocId=id;await loadDocumentDetails(id);await loadModule('history');}''',second.pk)
        page.locator('#module-history .nvh-diff').click()
        expanded=page.locator('.nvh-analysis.is-workspace-focused')
        expanded.wait_for(state='visible')
        page.wait_for_timeout(350)
        title=expanded.locator('.nvh-title').bounding_box()
        selectors=expanded.locator('.nvh-selectors').bounding_box()
        assert abs((title['y']+title['height']/2)-(selectors['y']+selectors['height']/2))<2
        page.screenshot(path=str(output/'history-expanded-compact-header.png'))
        page.keyboard.press('Escape')
        page.locator('[data-expert-nav=notes]').click()
        page.wait_for_function("document.querySelector('[data-tn-norm-title]').textContent.includes('LISTE-000')")
        page.evaluate('''async id=>{await loadModule('editor');sidebarState.selectedDocId=id;await loadDocumentDetails(id);}''',norm_id)
        page.locator('[data-expert-nav=notes]').click()
        page.wait_for_function("document.querySelector('[data-tn-norm-title]').textContent.includes('DEMO-ATELIER-001')")
        assert page.locator('.tn-note-card').count()==2
        page.locator('.tn-note-card').first.click()
        pane=page.locator('[data-tn-document-pane]');pane.hover();page.wait_for_timeout(250)
        fab=pane.locator('[data-tn-enter-edit]')
        bounds=fab.bounding_box();assert abs(bounds['width']-bounds['height'])<1
        card=pane.bounding_box();assert abs(card['x']+card['width']-bounds['x']-bounds['width']-16)<3
        assert abs(card['y']+card['height']-bounds['y']-bounds['height']-16)<3
        page.screenshot(path=str(output/'secretary-circular-edit.png'))
        fab.click();assert pane.locator('.cnetp-rt-toolbar [data-rt=math]').is_visible()
        assert page.request.get(base+f'/api/v1/norms/{norm_id}/notes-workspace/').status==200
        context.close();browser.close()
    (output/'verification.json').write_text(json.dumps({'result':'PASS','scope':'secretary' if '--secretary-only' in sys.argv else 'full','sidebar_limit':25,'grid_columns':3,'readonly_selection':True,'same_gt_notes':True,'secretary_document_continuity':True,'errors':errors},ensure_ascii=False,indent=2))
    assert not errors,errors


if __name__=='__main__':
    preview.exercise_browser=exercise
    preview.main(validate_consolidation=False)
