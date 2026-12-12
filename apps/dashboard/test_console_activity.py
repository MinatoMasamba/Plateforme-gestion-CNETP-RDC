import pytest
from django.urls import reverse
from django.utils import timezone

from apps.core.models import User
from apps.experts.models import Expert, Structure
from apps.governance.models import ActivitySession
from apps.norms.models import (
    NormeComment,
    NormeDocumentImport,
    NormeVersion,
    NormeVote,
)


pytestmark = pytest.mark.django_db


@pytest.fixture
def expert_factory(user_factory):
    def _create_expert(user=None, structure=None, **kwargs):
        if user is None:
            user = user_factory()
        if structure is None:
            structure, _ = Structure.objects.get_or_create(
                name='Structure activité',
                defaults={'acronym': 'ACT', 'category': 'ADMIN'},
            )
        return Expert.objects.create(user=user, structure=structure, status='ACTIVE', **kwargs)

    return _create_expert


@pytest.fixture
def console_admin(db):
    return User.objects.create_user(
        username='activity-admin',
        email='activity-admin@cnetp.cd',
        password='testpass123',
        is_superuser=True,
        is_staff=True,
    )


def test_console_expert_activity_aggregates_presence_and_production(
    client, console_admin, user_factory, expert_factory, norme_factory,
):
    expert_user = user_factory(username='expert-activity', email='expert-activity@cnetp.cd')
    expert = expert_factory(user=expert_user)
    norme = norme_factory(
        title='Norme suivie', reference_number='SUIVI-1', created_by=expert_user,
    )
    NormeVersion.all_objects.create(
        norme=norme, version_number=1, title='V1', content='Texte',
        version_author=expert_user,
    )
    NormeVote.objects.create(norme=norme, voter=expert, vote='FOR')
    NormeComment.objects.create(norme=norme, author=expert, body='Observation')
    NormeDocumentImport.objects.create(
        filename='norme-importee.docx',
        source_path='norme/norme-importee.docx',
        document_type='norme',
        created_by=expert_user,
    )
    ActivitySession.objects.create(
        user=expert_user, device_id='web', last_seen_at=timezone.now(),
        active_seconds=900,
    )
    client.force_login(console_admin)

    response = client.get(reverse('console:expert_activity'), {'jours': '7'})

    assert response.status_code == 200
    overview = response.context['overview']
    assert overview['experts'] == 1
    assert overview['presence_today_seconds'] == 900
    assert overview['presence_week_seconds'] == 900
    assert overview['presence_month_seconds'] == 900
    assert overview['editions'] == 1
    assert overview['votes'] == 1
    assert overview['comments'] == 1
    assert overview['imports'] == 1
    assert overview['creations'] == 1
    row = response.context['page_obj'].object_list[0]
    assert row['today_minutes'] == 15
    assert row['contributions'] == 2


def test_console_home_links_to_expert_activity(
    client, console_admin, user_factory, expert_factory,
):
    expert_factory(user=user_factory(username='expert-home'))
    client.force_login(console_admin)

    response = client.get(reverse('console:home'))

    assert response.status_code == 200
    assert reverse('console:expert_activity').encode() in response.content
    assert b'Activit' in response.content


def test_console_expert_activity_filters_by_expert(
    client, console_admin, user_factory, expert_factory,
):
    first = expert_factory(user=user_factory(
        username='premier-expert', first_name='Alice', last_name='Mukendi',
    ))
    second = expert_factory(user=user_factory(
        username='second-expert', first_name='Bob', last_name='Ilunga',
    ))
    client.force_login(console_admin)

    response = client.get(reverse('console:expert_activity'), {'q': 'Mukendi'})

    assert response.status_code == 200
    rows = response.context['page_obj'].object_list
    assert [row['expert'].pk for row in rows] == [first.pk]
