"""Recette isolée des dirigeants, contributions et agrandissement des normes."""
import json

import check_editorial_workflow_browser as preview


def exercise(output, norm_id, sessions, port=1112):
    from django.test import Client
    from apps.core.models import User
    from apps.experts.models import Expert
    from apps.governance.models import WG, Affectation
    from apps.norms.models import Norme
    from playwright.sync_api import sync_playwright

    norm = Norme.objects.get(pk=norm_id)
    user = User.objects.create_user(username='demo-rapporteur', is_expert=True)
    expert = Expert.objects.create(user=user, structure=norm.wg.secretary.structure, status='ACTIVE')
    WG.objects.filter(pk=norm.wg_id).update(rapporteur=expert)
    Affectation.objects.create(expert=expert, ctm=norm.ctm, wg=norm.wg)
    client = Client(); client.force_login(user)
    sessions['rapporteur'] = client.cookies['sessionid'].value
    output = output / 'leadership'; output.mkdir(exist_ok=True)
    base = f'http://127.0.0.1:{port}'
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True, args=['--no-sandbox'])

        def open_page(role, width=1440):
            context = browser.new_context(viewport={'width': width, 'height': 1000 if width > 600 else 844})
            context.add_cookies([{'name': 'sessionid', 'value': sessions[role], 'url': base}])
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(base + f'/app/?norme={norm_id}', wait_until='domcontentloaded')
            page.wait_for_function('typeof loadDocumentDetails === "function"')
            page.wait_for_timeout(8000)
            page.evaluate('''async ({id, leader}) => {
                sidebarState.selectedDocId=id;await loadModule('editor');await loadDocumentDetails(id);
            }''', {'id': norm_id, 'leader': role != 'member'})
            if role == 'secretary':
                toolbar = page.locator('#ed-editor-surface .cnetp-rt-toolbar')
                assert toolbar.is_visible()
                assert toolbar.locator('[data-rt=math]').is_visible()
                assert toolbar.locator('[data-rt=image]').is_visible()
                toolbar.locator('[data-rt=math]').click()
                page.locator('.cnetp-math-dialog[open]').wait_for(state='visible')
                page.screenshot(path=str(output / 'secretary-math-tools.png'))
                page.keyboard.press('Escape')
            if role != 'member':
                page.evaluate('''async id => {await loadModule('notes');await initTechnicalNotesModule(id);}''', norm_id)
            page.wait_for_timeout(1000)
            return context, page

        context, page = open_page('member')
        assert page.locator('[data-expert-nav=notes]').count() == 0
        assert page.request.get(base + f'/api/v1/norms/{norm_id}/notes-workspace/').status == 403
        page.evaluate("loadModule('notes')")
        assert page.locator('#module-notes').evaluate("node => !node.classList.contains('active')")
        for kind in ('OBSERVATION', 'RAS'):
            page.locator('[data-note-contribution]').click()
            dialog = page.locator('#technical-note-contribution')
            dialog.wait_for(state='visible')
            dialog.locator('[name=kind]').select_option(kind)
            if kind != 'RAS':
                dialog.locator('[name=content]').fill('Préciser les conditions des essais.')
                dialog.locator('[name=justification]').fill('Garantir la reproductibilité des essais entre laboratoires.')
            with page.expect_response(lambda r: '/technical-notes/' in r.url and r.request.method == 'POST') as response:
                dialog.locator('[type=submit]').click()
            assert response.value.status == 201, response.value.text()
            dialog.wait_for(state='hidden')
        page.locator('[data-note-contribution]').click()
        page.locator('#technical-note-contribution').wait_for(state='visible')
        page.screenshot(path=str(output / 'member-contribution.png'))
        page.keyboard.press('Escape')
        assert page.locator('#technical-note-contribution').is_hidden()
        page.set_viewport_size({'width': 390, 'height': 844})
        assert page.locator('[data-bottom-tab=notes]').count() == 0
        page.locator('[data-note-contribution]').click()
        page.locator('#technical-note-contribution').wait_for(state='visible')
        page.screenshot(path=str(output / 'member-mobile.png'))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        context.close()

        context, page = open_page('secretary')
        assert page.locator('[data-tn-add-note]').count() == 0
        page.locator('.tn-note-card').first.click()
        assert page.locator('.tn-detail-meta').count() == 0
        assert page.locator('.tn-review textarea').count() == 0
        page.locator('.tn-review select').select_option('RETAINED')
        with page.expect_response(lambda r: '/review/' in r.url and r.request.method == 'POST') as response:
            page.locator('.tn-review button').click()
        assert response.value.status == 200
        page.wait_for_function("document.querySelector('.tn-note-card.is-active')?.textContent.includes('Prise en compte')")
        pane = page.locator('[data-tn-document-pane]')
        before = pane.bounding_box()
        font = pane.locator('h3').evaluate('node => getComputedStyle(node).fontSize')
        page.locator('[data-tn-document]').click(position={'x': 100, 'y': 100})
        page.wait_for_selector('.tn-document-pane.is-workspace-focused')
        page.wait_for_timeout(350)
        after = pane.bounding_box()
        assert after['width'] > before['width']
        assert pane.locator('h3').evaluate('node => getComputedStyle(node).fontSize') == font
        page.screenshot(path=str(output / 'secretary-expanded.png'))
        pane.locator('[data-editor-restore]').click()
        page.wait_for_function("!document.querySelector('.tn-document-pane.is-workspace-focused')")
        page.locator('[data-tn-document]').click(position={'x': 100, 'y': 100})
        page.wait_for_timeout(350)
        pane.locator('[data-tn-enter-edit]').click()
        toolbar = pane.locator('.cnetp-rt-toolbar')
        assert toolbar.is_visible()
        for command in ('math', 'image', 'bold', 'italic', 'underline'):
            assert toolbar.locator(f'[data-rt={command}]').is_visible()
        toolbar.locator('[data-rt=math]').click()
        page.locator('.cnetp-math-dialog[open]').wait_for(state='visible')
        page.screenshot(path=str(output / 'secretary-expanded-math.png'))
        page.keyboard.press('Escape')
        assert pane.locator('.cnetp-rt-toolbar').is_visible()
        with page.expect_response(lambda r: '/create_version/' in r.url and r.request.method == 'POST') as response:
            pane.locator('[data-tn-save]').click()
        assert response.value.status == 201, response.value.text()
        assert len(response.value.json()['technical_note_ids']) == 1
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('.tn-document-pane.is-workspace-focused')")
        assert not page.locator('#workspace-viewport').evaluate('node => node.inert')
        context.close()

        context, page = open_page('rapporteur')
        assert page.locator('[data-tn-edit]').is_hidden()
        page.locator('[data-tn-document]').click(position={'x': 100, 'y': 100})
        page.wait_for_timeout(350)
        assert page.locator('[data-tn-enter-edit]').is_hidden()
        assert page.locator('[data-tn-save]').is_hidden()
        page.screenshot(path=str(output / 'rapporteur-expanded.png'))
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('.tn-document-pane.is-workspace-focused')")
        page.set_viewport_size({'width': 390, 'height': 844})
        page.locator('.tn-note-card').first.click()
        page.locator('[data-tn-document]').click(position={'x': 80, 'y': 100})
        page.wait_for_timeout(350)
        assert page.locator('.tn-document-pane.is-workspace-focused').is_visible()
        assert page.locator('[data-tn-enter-edit]').is_hidden()
        page.screenshot(path=str(output / 'rapporteur-mobile-expanded.png'))
        page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('.tn-document-pane.is-workspace-focused')")
        context.close()

        browser.close()
    (output / 'errors.json').write_text(json.dumps(errors, ensure_ascii=False, indent=2))
    assert not errors, errors


if __name__ == '__main__':
    preview.exercise_browser = exercise
    preview.main()
