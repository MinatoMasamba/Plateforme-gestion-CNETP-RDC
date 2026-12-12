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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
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
        from apps.norms.models import Norme, NormeVersion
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
            sessions[role] = client.cookies['sessionid'].value
        now = timezone.now()
        sc = CTM.objects.create(number=1000, name='Atelier temporaire de démonstration', description='Recette isolée',
            scope_mode='EXERCISE', opens_at=now-timedelta(minutes=5), closes_at=now+timedelta(hours=2))
        group = WG.objects.create(ctm=sc, number=1, name='GT matériaux · exercice', secretary=users['secretary'].expert_profile)
        for role in ('member', 'secretary'):
            Affectation.objects.create(expert=users[role].expert_profile, ctm=sc, wg=group)
        norm = Norme.objects.create(title='Matériaux de construction · dossier de recette', reference_number='DEMO-ATELIER-001',
            description='Exercice isolé : contributions et consolidation.', ctm=sc, wg=group)
        NormeVersion.objects.create(norme=norm, version_number=1, title='Version initiale',
            content_format='md',
            content='## Résistance des matériaux\n\n**Exigence** : vérifier les essais de résistance.\n\n*Méthode à examiner par le GT.*',
            version_author=users['secretary'])
        env = {**os.environ, 'PYTHONPATH': folder + os.pathsep + str(ROOT)}
        with (output / 'preview-server.log').open('w') as log:
            port = 18473
            server = subprocess.Popen([sys.executable, 'manage.py', 'runserver', f'127.0.0.1:{port}', '--noreload'],
                cwd=ROOT, env=env, stdout=log, stderr=log)
            try:
                ready = False
                for _ in range(100):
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
                exercise_browser(output, norm.pk, sessions, port)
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
                    page.wait_for_selector('[data-tn-add-note]:not([hidden])', timeout=30000)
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
        page.locator('[data-tn-add-note]').click()
        page.locator('[data-tn-submit-form] [name=whole_document]').check()
        page.locator('[data-tn-submit-form] [name=clause_reference]').fill('Article 4.2')
        page.locator('[data-tn-submit-form] [name=content]').fill('Préciser la méthode de mesure et la tolérance admise.')
        page.locator('[data-tn-submit-form] [name=justification]').fill('La tolérance doit permettre de reproduire les essais entre laboratoires.')
        with page.expect_response(lambda r: '/technical-notes/' in r.url and r.request.method == 'POST') as response:
            page.locator('[data-tn-submit-form] button[type=submit]').click()
        assert response.value.status == 201
        first_note_id = response.value.json()['id']
        page.wait_for_selector('.tn-note-card')
        page.locator('[data-tn-add-note]').click()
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
        page.locator('.tn-review textarea').fill('Précision retenue pour la prochaine consolidation.')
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


if __name__ == '__main__':
    main()
