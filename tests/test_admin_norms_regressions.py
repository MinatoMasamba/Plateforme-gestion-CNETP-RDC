import pytest
from django.urls import reverse

from apps.core.models import AuditLog
from apps.dashboard.console_views import _changes_summary


@pytest.mark.parametrize(('changes', 'expected'), [
    ({'status': {'old': 'DRAFT', 'new': 'PUBLISHED'}}, 'status: DRAFT → PUBLISHED'),
    ({'reason': 'Intervention expert'}, 'reason: Intervention expert'),
    ({'count': 3, 'active': True}, 'count: 3 · active: true'),
    ({'details': {'source': 'app'}}, 'details: {"source": "app"}'),
    ({'files': ['a', 'b']}, 'files: ["a", "b"]'),
    ('Événement historique', 'Événement historique'),
    (['Création', 'Validation'], '["Création", "Validation"]'),
    (None, ''),
])
def test_audit_summary_accepts_historical_json_formats(changes, expected):
    assert _changes_summary(changes) == expected


@pytest.mark.django_db
def test_business_journal_renders_mixed_metadata(client, user_factory):
    user = user_factory(is_staff=True, is_superuser=True)
    client.force_login(user)
    AuditLog.objects.create(
        user=user, action='UPDATE', content_type='Norme', object_id=1,
        object_repr='Norme du journal',
        changes={'source': 'Expert', 'status': {'old': 'DRAFT', 'new': 'PUBLISHED'},
                 'comment': '<script>interdit</script>'},
    )
    response = client.get(reverse('console:audit'), {'tab': 'business'})
    assert response.status_code == 200
    html = response.content.decode()
    assert 'source: Expert' in html
    assert 'DRAFT → PUBLISHED' in html
    assert '&lt;script&gt;interdit&lt;/script&gt;' in html


@pytest.mark.django_db
def test_norms_admin_add_and_change_forms_render(client, user_factory, norme_factory):
    user = user_factory(is_staff=True, is_superuser=True)
    client.force_login(user)
    norme = norme_factory(created_by=user)
    for url in [
        reverse('admin:norms_norme_changelist'),
        reverse('admin:norms_norme_add'),
        reverse('admin:norms_norme_change', args=[norme.pk]),
        reverse('admin:norms_normecomment_add'),
    ]:
        assert client.get(url).status_code == 200, url
    assert client.get(reverse('admin:norms_normeversion_add')).status_code == 403
