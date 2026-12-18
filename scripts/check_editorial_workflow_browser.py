"""Recette web isolée : aucune nomination ni écriture dans la base de travail.

Exécution : mon_env/bin/python scripts/check_editorial_workflow_browser.py
Les captures sont conservées dans reports/editorial_workflow/.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.request
import socket

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main(validate_consolidation=True):
    table_only = '--table-only' in sys.argv
    output = ROOT / 'reports/editorial_workflow'
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='cne-editorial-') as folder:
        work = Path(folder)
        (work / 'editorial_preview_settings.py').write_text(
            'from config.settings_test import *\n'
            'DEBUG = True\nALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]\n'
            f'DATABASES["default"]["NAME"] = {str(work / "preview.sqlite3")!r}\n'
            f'MEDIA_ROOT = {str(work / "media")!r}\n'
            f'TEMPORARY_SC_ARCHIVE_ROOT = {str(work / "archives")!r}\n'
            f'TEMPORARY_SC_WORK_ROOT = {str(work / "documents")!r}\n'
            'INEA_EXTERNAL_AI_ENABLED = False\n'
            'class NoMigrations(dict):\n'
            '    def __contains__(self, key): return True\n'
            '    def __getitem__(self, key): return None\n'
            'MIGRATION_MODULES = NoMigrations()\n', encoding='utf-8')
        sys.path.insert(0, folder)
        os.environ['DJANGO_SETTINGS_MODULE'] = 'editorial_preview_settings'
        import django
        django.setup()
        from django.core.management import call_command
        from django.test import Client
        from django.utils import timezone
        from datetime import timedelta
        from apps.core.models import User
        from apps.experts.models import Expert, Structure
        from apps.governance.models import CTM, WG, Affectation
        from apps.norms.models import Norme, NormeVersion, NormeTechnicalNote
        call_command('migrate', run_syncdb=True, verbosity=0)
        structure = Structure.objects.create(name='Structure de recette isolée', acronym='DEMO', category='ADMIN')
        users, sessions = {}, {}
        for role in ('member', 'secretary', 'admin'):
            user = User.objects.create_user(username=f'demo-{role}', email=f'{role}@example.invalid',
                first_name='Recette', last_name=role, is_expert=role != 'admin',
                is_staff=role == 'admin', is_superuser=role == 'admin')
            users[role] = user
            if role != 'admin':
                Expert.objects.create(user=user, structure=structure, status='ACTIVE')
            client = Client()
            client.force_login(user)
            if role != 'admin':
                app_response = client.get('/app/')
                if app_response.status_code != 200:
                    raise RuntimeError(f'Compte de recette {role} non authentifié pour /app/ (HTTP {app_response.status_code}).')
            sessions[role] = client.cookies['sessionid'].value
        now = timezone.now()
        sc = CTM.objects.create(number=1000, name='Atelier temporaire de démonstration', description='Recette isolée',
            scope_mode='EXERCISE', opens_at=now-timedelta(minutes=5), closes_at=now+timedelta(hours=2))
        group = WG.objects.create(ctm=sc, number=1, name='GT matériaux · exercice', secretary=users['secretary'].expert_profile)
        for role in ('member', 'secretary'):
            Affectation.objects.create(expert=users[role].expert_profile, ctm=sc, wg=group, status='ACTIVE')
        norm = Norme.objects.create(title='Matériaux de construction · dossier de recette', reference_number='DEMO-ATELIER-001',
            description='Exercice isolé : contributions et consolidation.', ctm=sc, wg=group, status='DRAFT')
        version = NormeVersion.objects.create(norme=norm, version_number=1, title='Version initiale',
            content_format='md',
            content='## Résistance des matériaux\n\n**Exigence** : vérifier les essais de résistance.\n\n*Méthode à examiner par le GT.*',
            version_author=users['secretary'])
        if table_only:
            note = NormeTechnicalNote.objects.create(norme=norm, version=version,
                author=users['member'].expert_profile, kind='OBSERVATION',
                clause_reference='Section 2.1', content='Ajouter un tableau des mesures.',
                justification='Les seuils doivent être comparables.',
                anchor={'scope': 'DOCUMENT', 'version_id': version.pk},
                source_snapshot={'reference': norm.reference_number, 'version_number': 1})
            from apps.norms.editorial import editorial_capabilities
            if not editorial_capabilities(users['secretary'], norm)['can_write']:
                raise RuntimeError(f'Fixture secrétaire sans droit de rédaction : {editorial_capabilities(users["secretary"], norm)}')
        env = {**os.environ, 'PYTHONPATH': folder + os.pathsep + str(ROOT)}
        with (output / 'preview-server.log').open('w') as log:
            with socket.socket() as port_probe:
                port_probe.bind(('127.0.0.1', 0))
                port = port_probe.getsockname()[1]
            server = subprocess.Popen([sys.executable, 'manage.py', 'runserver', f'127.0.0.1:{port}', '--noreload'],
                cwd=ROOT, env=env, stdout=log, stderr=log)
            try:
                ready = False
                for _ in range(300):
                    if server.poll() is not None:
                        raise RuntimeError('Serveur de recette arrêté : consulter preview-server.log')
                    try:
                        urllib.request.urlopen(f'http://127.0.0.1:{port}/', timeout=1)
                        ready = True
                        break
                    except OSError:
                        time.sleep(.2)
                if not ready:
                    raise RuntimeError('Serveur de recette inaccessible sur le port local dédié.')
                if table_only:
                    exercise_table_editor_browser(output, norm.pk, note.pk, version.pk, sessions['secretary'], port)
                    print(json.dumps({'result': 'PASS', 'feature': 'rich-text-table', 'rows': 2, 'columns': 3}, ensure_ascii=False))
                    return
                exercise_browser(output, norm.pk, sessions, port)
                if validate_consolidation:
                    assert norm.versions.count() == 2, 'La consolidation manuelle attendue est absente.'
                    assert norm.versions.latest('version_number').technical_notes.count() == 1
                from apps.governance.temporary_sc import close_and_archive
                CTM.objects.filter(pk=sc.pk).update(closes_at=timezone.now()-timedelta(seconds=1))
                sc.refresh_from_db()
                archive = close_and_archive(sc)
                assert archive.record_count > 0
                client = Client()
                client.force_login(users['member'])
                assert client.get(f'/api/v1/norms/{norm.pk}/').status_code in (403, 404)
                print(json.dumps({'result': 'PASS', 'notes': norm.technical_notes.count(),
                    'versions': norm.versions.count(), 'archive_records': archive.record_count}, ensure_ascii=False))
            finally:
                server.terminate()
                server.wait(timeout=10)


def exercise_browser(output, norm_id, sessions, port):
    from playwright.sync_api import sync_playwright
    base = f'http://127.0.0.1:{port}'
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True, args=['--no-sandbox'])

        def open_page(role, width=1440, query=None):
            context = browser.new_context(viewport={'width': width, 'height': 1000 if width > 600 else 844})
            context.add_cookies([{'name': 'sessionid', 'value': sessions[role], 'url': base}])
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(base + ('/dashboard/administration/sc-temporaires/' if role == 'admin' else f'/app/{query or f"?norme_id={norm_id}"}'),
                wait_until='domcontentloaded', timeout=60000)
            if role != 'admin':
                page.wait_for_function('typeof loadDocumentDetails === "function"')
                page.wait_for_timeout(8000)
                page.evaluate('''async id => { sidebarState.selectedDocId=id; await loadModule('notes'); await loadDocumentDetails(id); await initTechnicalNotesModule(id); }''', norm_id)
                page.wait_for_timeout(1000)
                page.evaluate("() => { loadModule('notes'); document.querySelector('[data-tn-panel=notes]')?.click(); }")
                try:
                    page.wait_for_selector('[data-tn-submit-form]', timeout=30000)
                except Exception:
                    page.screenshot(path=str(output / f'failure-{role}-{width}.png'))
                    print(json.dumps({'errors': errors, 'active_module': page.evaluate('sidebarState.activeTab'),
                        'summary': page.locator('[data-tn-summary]').text_content()}, ensure_ascii=False), flush=True)
                    raise
                page.wait_for_function("!document.querySelector('[data-tn-summary]').textContent.includes('Chargement')")
            return context, page

        context, page = open_page('member')
        assert page.locator('[data-tn-edit]').is_hidden()
        assert page.locator('[data-tn-save]').is_hidden()
        page.evaluate("document.querySelector('[data-tn-submit-form]').hidden = false")
        page.locator('[data-tn-submit-form] [name=whole_document]').check()
        page.locator('[data-tn-submit-form] [name=clause_reference]').fill('Article 4.2')
        page.locator('[data-tn-submit-form] [name=content]').fill('Préciser la méthode de mesure et la tolérance admise.')
        page.locator('[data-tn-submit-form] [name=justification]').fill('La tolérance doit permettre de reproduire les essais entre laboratoires.')
        with page.expect_response(lambda r: '/technical-notes/' in r.url and r.request.method == 'POST') as response:
            page.locator('[data-tn-submit-form] button[type=submit]').click()
        assert response.value.status == 201
        first_note_id = response.value.json()['id']
        page.wait_for_selector('.tn-note-card')
        page.evaluate("document.querySelector('[data-tn-submit-form]').hidden = false")
        page.locator('[data-tn-submit-form] [name=whole_document]').check()
        page.locator('[data-tn-submit-form] [name=kind]').select_option('RAS')
        with page.expect_response(lambda r: '/technical-notes/' in r.url and r.request.method == 'POST') as response:
            page.locator('[data-tn-submit-form] button[type=submit]').click()
        assert response.value.status == 201
        page.wait_for_function("document.querySelectorAll('.tn-note-card').length === 2")
        page.evaluate("window.CnetpNormNotes.openFromSelection('Résistance des matériaux', {index:0,length:24})")
        page.locator('[data-tn-submit-form] [name=kind]').select_option('PROPOSITION_ADAPTATION')
        page.locator('[data-tn-submit-form] [name=content]').fill('Réviser la formulation de l’exigence.')
        page.locator('[data-tn-submit-form] [name=justification]').fill('Le libellé doit être mesurable.')
        with page.expect_response(lambda r: '/technical-notes/' in r.url and r.request.method == 'POST') as response:
            page.locator('[data-tn-submit-form] button[type=submit]').click()
        assert response.value.status == 201
        selected_note = response.value.json()
        assert selected_note['anchor']['scope'] == 'SELECTION'
        assert selected_note['anchor']['excerpt'] == 'Résistance des matériaux'
        page.wait_for_function("CSS.highlights && CSS.highlights.has('tn-anchor')")
        selected_note_id = selected_note['id']
        page.locator('.tn-note-card').filter(has_text='Proposition d’adaptation').click()
        assert page.evaluate("CSS.highlights && CSS.highlights.has('tn-anchor')")
        page.screenshot(path=str(output / 'member-desktop.png'))
        context.close()


        context, page = open_page('secretary')
        notifications=page.request.get(base + '/api/v1/mobile/notifications/').json()
        rows=notifications.get('results',notifications if isinstance(notifications,list) else [])
        target=next(row for row in rows if row['notification_type']=='TECHNICAL_NOTE' and row['data'].get('note_id')==selected_note_id)
        assert target['data']['norme_id']==norm_id and target['data']['version']==1
        page.evaluate("loadModule('notifications')")
        notification_selector=f".notif-item[data-notif-id='{target['id']}']"
        page.wait_for_selector(notification_selector,timeout=30000)
        page.locator(notification_selector).click()
        page.wait_for_selector('.tn-note-card.is-active',timeout=30000)
        assert page.locator('.tn-note-card.is-active').text_content().find('Proposition')>=0
        assert page.evaluate("CSS.highlights && CSS.highlights.has('tn-anchor')")
        assert 'note_id='+str(selected_note_id) in page.url
        page.reload(wait_until='commit',timeout=60000)
        page.wait_for_selector('.tn-note-card.is-active',timeout=30000)
        assert 'note_id='+str(selected_note_id) in page.url
        page.locator('.tn-note-card').filter(has_text='Proposition d’adaptation').click()
        page.locator('.tn-review select').select_option('RETAINED')
        with page.expect_response(lambda r: '/review/' in r.url and r.request.method == 'POST') as response:
            page.locator('.tn-review button').click()
        assert response.value.status == 200
        page.wait_for_function("document.querySelector('.tn-note-card.is-active')?.textContent.includes('Prise en compte')")
        assert page.locator('#norm-inea-panel').count() == 0
        assert page.request.get(base + f'/api/v1/norms/{norm_id}/assistance-drafts/').status == 403
        page.screenshot(path=str(output / 'secretary-desktop.png'))
        # Une réponse à un avis ne crée pas de version : cette action explicite le fait.
        assert page.request.get(base + f'/api/v1/norms/{norm_id}/').json()['latest_version']['version_number'] == 1
        page.locator('[data-tn-edit]').click()
        page.locator('.tn-document-scroll [data-rt="table"]').click()
        page.wait_for_selector('.cnetp-rt-table-dialog[open]')
        page.locator('.cnetp-rt-table-dialog [name="rows"]').select_option('2')
        page.locator('.cnetp-rt-table-dialog [name="columns"]').select_option('3')
        assert page.locator('[data-table-preview]').text_content() == '2 lignes × 3 colonnes'
        page.screenshot(path=str(output / 'secretary-table-dialog.png'))
        page.locator('[data-table-insert]').click()
        page.wait_for_selector('.tn-document-scroll .cnetp-rt-editor .ql-editor table td')
        cells = page.locator('.tn-document-scroll .cnetp-rt-editor .ql-editor table td')
        assert cells.count() == 6
        cells.nth(0).fill('Exigence')
        cells.nth(1).fill('Méthode')
        page.screenshot(path=str(output / 'secretary-table-editor.png'))
        assert '| Exigence | Méthode |' in page.evaluate('window.CnetpNormNotesEditValue()')
        with page.expect_response(lambda r: '/create_version/' in r.url and r.request.method == 'POST') as response:
            page.locator('[data-tn-save]').click()
        assert response.value.status == 201
        assert len(response.value.json()['technical_note_ids']) == 1
        page.wait_for_function("!document.querySelector('[data-tn-save]').disabled")
        page.locator('[data-tn-compare]').click()
        page.wait_for_selector('[data-tn-diff]')
        assert page.locator('[data-tn-source-version]').is_visible()
        page.locator('[data-tn-source-version]').click()
        assert page.evaluate("CSS.highlights && CSS.highlights.has('tn-anchor')")
        context.close()
        context, page = open_page('member', 390)
        page.locator('[data-tn-panel=notes]').click()
        page.screenshot(path=str(output / 'member-mobile-notes.png'))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        page.locator('.tn-note-card').filter(has_text='Proposition d’adaptation').click()
        assert page.evaluate("CSS.highlights && CSS.highlights.has('tn-anchor')")
        page.screenshot(path=str(output / 'member-mobile-document.png'))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        context.close()
        context, page = open_page('admin')
        page.locator('input[name=name]').fill('Mission ciblée · essais de résistance')
        page.screenshot(path=str(output / 'temporary-sc-admin.png'))
        context.close()
        context, page = open_page('admin', 390)
        page.screenshot(path=str(output / 'temporary-sc-admin-mobile.png'))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        context.close()
        browser.close()
    (output / 'browser-errors.json').write_text(json.dumps(errors, ensure_ascii=False, indent=2))
    assert not errors, errors

def exercise_table_editor_browser(output, norm_id, note_id, version_id, session, port):
    from playwright.sync_api import sync_playwright
    base = f'http://127.0.0.1:{port}'
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True, args=['--no-sandbox'])
        context = browser.new_context(viewport={'width': 1440, 'height': 1000})
        context.add_cookies([{'name': 'sessionid', 'value': session, 'url': base}])
        page = context.new_page()
        page.on('pageerror', lambda error: print('PAGEERROR:', error, flush=True))
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        response = page.goto(base + f'/app/?norme_id={norm_id}&tab=notes&note_id={note_id}&version={version_id}',
            wait_until='commit', timeout=30000)
        if not response or response.status != 200:
            raise RuntimeError(f'Ouverture de /app/ redirigée ou refusée : {response.status if response else "aucune réponse"} · {page.url}')
        page.wait_for_selector('.tn-note-card.is-active', timeout=45000)
        page.screenshot(path=str(output / 'table-workbench-before-edit.png'))
        caps = page.request.get(base + f'/api/v1/norms/{norm_id}/technical-notes/').json().get('capabilities', {})
        if not caps.get('can_write'):
            raise RuntimeError(f'Le compte secrétaire de recette ne reçoit pas can_write : {caps}')
        page.wait_for_selector('[data-tn-edit]:not([hidden])', timeout=30000)
        page.locator('[data-tn-edit]').click()
        button = page.locator('.tn-document-scroll [data-rt="table"]')
        assert button.is_visible()
        page.screenshot(path=str(output / 'secretary-table-toolbar.png'))
        button.click()
        page.wait_for_selector('.cnetp-rt-table-dialog[open]')
        dialog = page.locator('.cnetp-rt-table-dialog[open]')
        dialog.locator('[name="rows"]').select_option('2')
        dialog.locator('[name="columns"]').select_option('3')
        assert dialog.locator('[data-table-preview]').text_content() == '2 lignes × 3 colonnes'
        page.screenshot(path=str(output / 'secretary-table-dialog.png'))
        dialog.locator('[data-table-cancel]').click()
        assert page.locator('.cnetp-rt-table-dialog[open]').count() == 0
        button.click()
        dialog.locator('[name="rows"]').select_option('2')
        dialog.locator('[name="columns"]').select_option('3')
        dialog.locator('[data-table-insert]').click()
        cells = page.locator('.tn-document-scroll .cnetp-rt-editor .ql-editor table td')
        page.wait_for_function("document.querySelectorAll('.tn-document-scroll .ql-editor table td').length === 6")
        cells.first.click()
        controls = page.locator('.tn-document-scroll [data-table-controls]')
        page.wait_for_function("!document.querySelector('.tn-document-scroll [data-table-controls]').hidden")
        page.screenshot(path=str(output / 'secretary-table-controls.png'))
        controls.locator('[data-rt="table-add-row"]').click()
        page.wait_for_function("document.querySelectorAll('.tn-document-scroll .ql-editor table td').length === 9")
        controls.locator('[data-rt="table-add-column"]').click()
        page.wait_for_function("document.querySelectorAll('.tn-document-scroll .ql-editor table td').length === 12")
        controls.locator('[data-rt="table-delete-row"]').click()
        page.wait_for_function("document.querySelectorAll('.tn-document-scroll .ql-editor table td').length === 9")
        controls.locator('[data-rt="table-delete-column"]').click()
        page.wait_for_function("document.querySelectorAll('.tn-document-scroll .ql-editor table td').length === 6")
        cells = page.locator('.tn-document-scroll .cnetp-rt-editor .ql-editor table td')
        cells.nth(0).fill('Mesure')
        cells.nth(1).fill('Acceptation')
        page.screenshot(path=str(output / 'secretary-table-editor.png'))
        source = page.evaluate('window.CnetpNormNotesEditValue()')
        assert '| Mesure | Acceptation |' in source, source
        response_info = {}
        with page.expect_response(lambda response: '/create_version/' in response.url and response.request.method == 'POST') as response:
            page.locator('[data-tn-save]').click()
        response_info = response.value.json()
        assert response.value.status == 201, response_info
        assert response_info['version_number'] == 2
        assert note_id in response_info['technical_note_ids']
        page.wait_for_function("!document.querySelector('[data-tn-save]').disabled")
        page.set_viewport_size({'width': 390, 'height': 844})
        page.screenshot(path=str(output / 'secretary-table-mobile.png'))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        context.close()



if __name__ == '__main__':
    main()
