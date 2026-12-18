"""Recette isolée de la consultation des transmissions du poste 19."""
from pathlib import Path

import pytest
from django.conf import settings
from playwright.sync_api import expect, sync_playwright

from tests.test_institutional_dispatch import setup_dispatch  # noqa: F401


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
def test_st19_history_filters_export_and_mobile(setup_dispatch, live_server, client):
    env = setup_dispatch
    recipient = env['expert']('ui-destinataire-st19')
    env['assign'](recipient)
    user = env['sender'](19)
    client.force_login(user)
    sent = client.post('/api/v1/communications/', {
        'subject': 'Transmission de recette ST19', 'body': 'Suivi contrôlé.', 'sc_id': env['sc'].pk,
    })
    assert sent.status_code == 201
    capture = Path(settings.BASE_DIR) / 'reports/design/ctc-poste-19-communication'
    capture.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        for name, width, height in [('ordinateur', 1440, 900), ('mobile', 390, 844)]:
            context = browser.new_context(viewport={'width': width, 'height': height}, locale='fr-FR',
                is_mobile=width < 500, has_touch=width < 500, accept_downloads=True)
            context.route('https://**/*', lambda route: route.abort())
            context.add_cookies([{'name': settings.SESSION_COOKIE_NAME,
                'value': client.cookies[settings.SESSION_COOKIE_NAME].value, 'url': live_server.url}])
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            assert page.goto(live_server.url + '/ctc/#communication', wait_until='domcontentloaded').status == 200
            panel = page.locator('[data-communication-workspace]')
            panel.locator('[data-comm-list] .comm-row').first.wait_for(timeout=30000)
            assert panel.locator('[data-comm-list] .comm-row').count() == 1
            assert 'Transmission de recette ST19' in panel.locator('[data-comm-list]').inner_text()
            assert 'Source : transmissions accessibles' in panel.locator('[data-comm-source]').inner_text()
            panel.locator('[data-comm-list] .comm-row').first.click()
            expect(panel.locator('[data-comm-detail]')).to_contain_text('Lectures confirmées dans la plateforme')
            panel.locator('[data-comm-close]').click()
            with page.expect_download() as info:
                panel.locator('[data-comm-export]').click()
            downloaded = info.value
            assert downloaded.suggested_filename == 'transmissions-ctc-page-visible.csv'
            assert 'Transmission de recette ST19' in Path(downloaded.path()).read_text()
            panel.locator('[data-comm-from]').fill('2099-01-01')
            expect(panel.locator('[data-comm-list] .comm-row')).to_have_count(0)
            assert panel.locator('[data-comm-export]').is_disabled()
            panel.locator('[data-comm-from]').fill('')
            panel.locator('[data-comm-list] .comm-row').first.wait_for()
            page.screenshot(path=capture / f'{name}.png', full_page=True)
            assert panel.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
            assert not errors, errors
            context.close()
        browser.close()
