"""Contrat isolé de l'espace expert orienté tâche."""
from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.governance.models import Tache
from apps.meetings.models import Reunion
from apps.mobileapp.models import Notification
from apps.norms.models import NormeComment, NormeVersion


def _expert(expert_factory, user_factory, ctm, wg, suffix):
    user = user_factory(username=f'expert-workspace-{suffix}', is_expert=True)
    expert = expert_factory(user=user, ctm=ctm)
    return user, expert


@pytest.mark.django_db
def test_workspace_returns_only_officially_assigned_task_with_complete_context(
    user_factory, expert_factory, ctm_factory, wg_factory, norme_factory,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    norme = norme_factory(ctm=ctm, wg=wg, status='CTM_REVIEW')
    user, expert = _expert(expert_factory, user_factory, ctm, wg, 'owner')
    _, other = _expert(expert_factory, user_factory, ctm, wg, 'other')

    task = Tache.objects.create(
        working_group=wg,
        norme=norme,
        titre='Préparer le rapport technique',
        description='Consolider les observations sectorielles',
        assigned_to=expert,
        progress=40,
        deliverable_reference='Rapport consolidé PDF',
        expected_minutes=120,
    )
    Tache.objects.create(working_group=wg, norme=norme, titre='Tâche non affectée')
    Tache.objects.create(
        working_group=wg, norme=norme, titre="Tâche d'un autre expert", assigned_to=other,
    )
    NormeVersion.all_objects.create(
        norme=norme, version_number=1, title='Avant-projet', content='v1',
        version_author=other.user,
    )
    latest = NormeVersion.all_objects.create(
        norme=norme, version_number=2, title='Projet validé en revue',
        content='v2', summary='Corrections intégrées', version_author=user,
    )
    comment = NormeComment.objects.create(
        norme=norme, author=other, body='Ajouter les limites de mesure.',
    )
    meeting = Reunion.objects.create(
        type='WG', titre='Revue du projet', ctm=ctm, wg=wg, norme=norme,
        date=timezone.now() + timedelta(days=2), organisateur=expert,
    )
    notification = Notification.objects.create(
        user=user,
        title='Version à examiner',
        body='La version 2 est disponible.',
        notification_type='NORM_UPDATE',
        data={'norme_id': norme.pk, 'task_id': task.pk},
    )

    client = APIClient()
    client.force_authenticate(user=user)
    response = client.get('/api/v1/tasks/workspace/')

    assert response.status_code == 200
    assert response.data['summary']['assigned_tasks'] == 1
    assert [row['id'] for row in response.data['tasks']] == [task.pk]
    row = response.data['tasks'][0]
    assert row['assigned_task']['assignment_source'] == 'TACHE_ASSIGNED_TO'
    assert row['norme']['reference_number'] == norme.reference_number
    assert row['exact_version']['number'] == latest.version_number
    assert row['required_output']['reference'] == 'Rapport consolidé PDF'
    assert row['recipient']['type'] == 'WG'
    assert row['recipient']['id'] == wg.pk
    assert row['next_stage']['current']['code'] == 'CTM_REVIEW'
    assert row['next_stage']['next'][0]['code'] == 'LEGISTIC_REVIEW'
    assert row['notifications'][0]['id'] == str(notification.pk)
    history_types = {event['type'] for event in row['history']}
    assert {'TASK', 'VERSION', 'COMMENT', 'MEETING'} <= history_types
    assert any(comment.body in event.get('detail', '') for event in row['history'])
    assert any(meeting.titre == event['title'] for event in row['history'])


@pytest.mark.django_db
def test_workspace_and_updates_enforce_active_official_assignment(
    user_factory, expert_factory, ctm_factory, wg_factory,
):
    ctm = ctm_factory()
    wg = wg_factory(ctm=ctm)
    user, expert = _expert(expert_factory, user_factory, ctm, wg, 'actor')
    _, owner = _expert(expert_factory, user_factory, ctm, wg, 'owner2')
    task = Tache.objects.create(working_group=wg, titre='Tâche réservée', assigned_to=owner)
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.patch(
        f'/api/v1/tasks/tasks/{task.pk}/',
        {'status': 'NOT_A_REAL_STATUS', 'progress': 120},
        format='json',
    )
    assert response.status_code == 403
    assert client.get('/api/v1/tasks/workspace/').data['tasks'] == []

    task.assigned_to = expert
    task.save(update_fields=['assigned_to'])
    invalid = client.patch(
        f'/api/v1/tasks/tasks/{task.pk}/',
        {'status': 'NOT_A_REAL_STATUS', 'progress': 120},
        format='json',
    )
    assert invalid.status_code == 400
    response = client.patch(
        f'/api/v1/tasks/tasks/{task.pk}/',
        {'status': 'IN_PROGRESS', 'progress': 25},
        format='json',
    )
    assert response.status_code == 200
    task.refresh_from_db()
    assert task.status == 'IN_PROGRESS'
    assert task.progress == 25

    expert.status = 'INACTIVE'
    expert.save(update_fields=['status'])
    assert client.get('/api/v1/tasks/workspace/').status_code == 403
