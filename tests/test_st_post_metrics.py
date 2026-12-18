"""Indicateurs de poste et exposition des rapports aux 19 postes ST v3."""
import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.governance.models import MandatOrganisation, PosteOrganisation
from apps.governance.st_matrix import prepare_matrix
from apps.governance.st_operations_models import STAccessPolicy
from apps.governance.st_post_metrics import post_metrics
from apps.governance.st_spaces import allowed_views_for_post, menu_for_post


@pytest.fixture
def st_posts(expert_factory, user_factory):
    version = prepare_matrix()
    version.status = 'VALIDATED'
    version.save()
    STAccessPolicy.objects.update_or_create(pk=1, defaults={'version': version, 'enabled': True})
    users = {}

    def member(number):
        user = user_factory(username=f'post-{number}', email=f'post-{number}@cnetp.cd')
        expert = expert_factory(user=user)
        post = PosteOrganisation.objects.get(code=f'ST-V3-{number:02}')
        MandatOrganisation.objects.create(
            expert=expert, poste=post, function=post.title, status='ACTIVE',
            start_date=timezone.localdate(), appointment_reference=f'Recette {number}',
        )
        users[number] = user

    for number in (1, 6, 7, 9, 12, 15, 17, 18, 19):
        member(number)
    return users


@pytest.mark.django_db
def test_reports_are_exposed_to_the_19_posts(st_posts):
    posts = PosteOrganisation.objects.filter(code__startswith='ST-V3-').order_by('code')
    assert posts.count() == 19
    for post in posts:
        assert 'rapports' in allowed_views_for_post(post)
        assert len(menu_for_post(post)) <= 7
        if post.code not in ('ST-V3-10', 'ST-V3-11'):
            assert any(item['view'] == 'rapports' for item in menu_for_post(post))


@pytest.mark.django_db
def test_post_metrics_uses_the_mandate_scope(st_posts):
    metrics = post_metrics(st_posts[19], period_start='2026-01-01', period_end='2026-12-31')
    assert metrics['post']['code'] == 'ST-V3-19'
    assert metrics['period'] == {'start': '2026-01-01', 'end': '2026-12-31',
                                'label': 'du 2026-01-01 au 2026-12-31'}
    assert set(metrics['counts']) == {
        'dossiers', 'tasks', 'records', 'receptions', 'ged', 'legal',
        'reports', 'meetings', 'activity', 'journal',
    }
    assert metrics['counts']['legal'] is None
    assert len(metrics['sections']) == 5
    assert metrics['sections'][0]['title'] == 'Objet et périmètre'
    assert 'Indicateurs calculés côté serveur' in metrics['sections'][0]['content']


@pytest.mark.django_db
def test_api_metrics_and_blank_report_is_prefilled(st_posts, client):
    client.force_login(st_posts[19])
    response = client.get('/api/v1/st/reports/metrics/')
    assert response.status_code == 200
    assert response.json()['post']['code'] == 'ST-V3-19'
    created = client.post('/api/v1/st/reports/', {'title': 'Rapport de poste 19'}, content_type='application/json')
    assert created.status_code == 201, created.content
    sections = created.json()['versions'][0]['sections']
    assert len(sections) == 5
    assert sections[0]['title'] == 'Objet et périmètre'
    assert sections[0]['content']
    shell = client.get('/ctc/')
    assert shell.status_code == 200
    content = shell.content.decode()
    assert 'view-rapports' in content
    assert 'Mes rapports' in content
    assert '/api/v1/st/reports/metrics/' in content


@pytest.mark.django_db
def test_post_metrics_rejects_reversed_period(st_posts):
    with pytest.raises(ValidationError, match='fin de période'):
        post_metrics(st_posts[19], period_start='2026-12-31', period_end='2026-01-01')
