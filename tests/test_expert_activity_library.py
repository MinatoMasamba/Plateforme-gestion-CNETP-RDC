import pytest
from django.urls import reverse
from django.utils import timezone

from apps.experts.models import Expert, Structure
from apps.governance.models import ActivitySession, CTCMembership, TechnicalCell
from apps.messaging.models import Message
from apps.norms.models import Norme, NormeComment, NormeVersion, NormeVote


pytestmark = pytest.mark.django_db


def _login_expert(client, user_factory, expert_factory):
    user = user_factory(username='expert-lib', email='expert-lib@cnetp.cd')
    expert = expert_factory(user=user)
    client.force_login(user)
    return user, expert


def test_personal_library_lists_created_norms_and_interventions(
    client, user_factory, expert_factory, norme_factory,
):
    user, expert = _login_expert(client, user_factory, expert_factory)
    norme = norme_factory(
        title='Norme personnelle',
        reference_number='PERSO-1',
        created_by=user,
    )
    NormeVersion.all_objects.create(
        norme=norme, version_number=1, title='V1', content='Texte',
        version_author=user,
    )
    NormeVote.objects.create(norme=norme, voter=expert, vote='FOR', justification='Favorable')
    NormeComment.objects.create(norme=norme, author=expert, body='À préciser')
    Message.objects.create(
        sender=user, content='Note de contrôle', is_technical_note=True,
        source_document=norme,
    )
    ActivitySession.objects.create(
        user=user, device_id='web', last_seen_at=timezone.now(), active_seconds=600,
    )

    response = client.get(reverse('web:expert_activity_library'))

    assert response.status_code == 200
    assert 'Norme personnelle' in response.content.decode()
    assert response.context['counts'] == {
        'creations': 1, 'editions': 1, 'votes': 1, 'comments': 1, 'notes': 1,
    }
    assert response.context['presence_today_minutes'] == 10
    assert response.context['rows'][0]['can_delete_norm'] is True


def test_expert_can_update_and_delete_own_comment_vote_and_note(
    client, user_factory, expert_factory, norme_factory,
):
    user, expert = _login_expert(client, user_factory, expert_factory)
    norme = norme_factory(created_by=user)
    comment = NormeComment.objects.create(norme=norme, author=expert, body='Ancien')
    vote = NormeVote.objects.create(norme=norme, voter=expert, vote='FOR')
    note = Message.objects.create(
        sender=user, content='Ancienne note', is_technical_note=True,
        source_document=norme,
    )

    response = client.post(
        reverse('web:expert_activity_comment_update', args=[comment.pk]),
        {'body': 'Nouveau commentaire'}, follow=True,
    )
    assert response.status_code == 200
    comment.refresh_from_db()
    assert comment.body == 'Nouveau commentaire'

    client.post(
        reverse('web:expert_activity_vote_update', args=[vote.pk]),
        {'vote': 'AGAINST', 'justification': 'Réserve technique'},
    )
    vote.refresh_from_db()
    assert vote.vote == 'AGAINST'
    assert vote.justification == 'Réserve technique'

    client.post(
        reverse('web:expert_activity_note_update', args=[note.pk]),
        {'content': 'Note actualisée'},
    )
    note.refresh_from_db()
    assert note.content == 'Note actualisée'

    client.post(reverse('web:expert_activity_comment_delete', args=[comment.pk]))
    client.post(reverse('web:expert_activity_vote_delete', args=[vote.pk]))
    client.post(reverse('web:expert_activity_note_delete', args=[note.pk]))
    assert not NormeComment.objects.filter(pk=comment.pk).exists()
    assert not NormeVote.objects.filter(pk=vote.pk).exists()
    assert not Message.objects.filter(pk=note.pk).exists()


def test_expert_cannot_modify_another_experts_intervention(
    client, user_factory, expert_factory, norme_factory,
):
    user, _ = _login_expert(client, user_factory, expert_factory)
    other_user = user_factory(username='other-expert')
    other_expert = expert_factory(user=other_user)
    norme = norme_factory()
    comment = NormeComment.objects.create(norme=norme, author=other_expert, body='À moi')

    response = client.post(
        reverse('web:expert_activity_comment_update', args=[comment.pk]),
        {'body': 'Tentative'},
    )

    assert response.status_code == 403
    comment.refresh_from_db()
    assert comment.body == 'À moi'


def test_expert_can_delete_only_own_early_draft_norms(
    client, user_factory, expert_factory, norme_factory,
):
    user, _ = _login_expert(client, user_factory, expert_factory)
    draft = norme_factory(created_by=user, status='DRAFT')
    published = norme_factory(created_by=user, status='PUBLISHED')
    foreign = norme_factory(created_by=user_factory(username='someone-else'))

    response = client.post(
        reverse('web:expert_activity_norm_delete', args=[published.pk]), follow=True,
    )
    assert response.status_code == 200
    assert Norme.all_objects.filter(pk=published.pk).exists()

    response = client.post(
        reverse('web:expert_activity_norm_delete', args=[foreign.pk]),
    )
    assert response.status_code == 403
    assert Norme.all_objects.filter(pk=foreign.pk).exists()

    client.post(reverse('web:expert_activity_norm_delete', args=[draft.pk]))
    assert not Norme.all_objects.filter(pk=draft.pk).exists()


def test_library_requires_login(client):
    response = client.get(reverse('web:expert_activity_library'))
    assert response.status_code == 302


def test_standalone_profile_rejects_a_simple_expert(
    client, user_factory, expert_factory,
):
    user, _ = _login_expert(client, user_factory, expert_factory)
    response = client.get(reverse('web:expert_profile'))
    assert response.status_code == 403
    assert client.post(reverse('web:expert_profile'), {'first_name': 'Interdit'}).status_code == 403
    user.refresh_from_db()
    assert user.first_name != 'Interdit'


def test_standalone_profile_allows_a_ctc_member(client, user_factory, expert_factory):
    _, expert = _login_expert(client, user_factory, expert_factory)
    CTCMembership.objects.create(
        expert=expert, ctc=TechnicalCell.objects.create(name='CTC'), role='COORDINATOR',
    )
    assert client.get(reverse('web:expert_profile')).status_code == 200


def test_activity_library_uses_the_expert_shell_and_canonical_urls(
    client, user_factory, expert_factory,
):
    _login_expert(client, user_factory, expert_factory)
    url = reverse('web:expert_activity_library')
    assert url == '/app/mes-activites/'
    assert reverse('web:expert_activity_comment_update', args=[3]).startswith(url)
    response = client.get(url)
    assert response.status_code == 200
    assert response.context['initial_module'] == 'activities'
    html = response.content.decode()
    assert 'id="expert-web-nav"' in html
    assert 'id="module-activities"' in html
    assert 'get_ctc_context' not in html
    assert 'sidebar_nav_config' not in response.context
    assert reverse('web:expert_profile') + '"' not in html
    old = client.get('/profil/mes-activites/')
    assert old.status_code == 302
    assert old['Location'] == url


def test_profile_query_opens_the_expert_profile_tab(client, user_factory, expert_factory):
    _login_expert(client, user_factory, expert_factory)
    response = client.get(reverse('web:app') + '?module=profil')
    assert response.status_code == 200
    assert response.context['initial_module'] == 'profil'


def test_app_profile_tab_exposes_activity_library_button(
    client, user_factory, expert_factory,
):
    _login_expert(client, user_factory, expert_factory)

    response = client.get(reverse('web:app'))

    assert response.status_code == 200
    html = response.content.decode()
    assert reverse('web:expert_activity_library') in html
    assert 'Mes activités' in html
