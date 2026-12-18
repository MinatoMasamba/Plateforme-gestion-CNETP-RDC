from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.governance.models import (
    ActivityAlert, CTCMembership, GroupeCible, Organe, OrganisationVersion,
    Tache, TechnicalCell,
)
from apps.meetings.models import Presence, Reunion
from apps.norms.models import Norme
from web.executive_statistics import build_executive_dashboard

pytestmark = pytest.mark.django_db


def _coordinator(expert):
    cell = TechnicalCell.objects.create(name='Coordination exécutive test')
    CTCMembership.objects.create(ctc=cell, expert=expert, role='COORDINATOR')
    return cell


def _current_scope():
    version = OrganisationVersion.objects.create(
        code='executive-test', name='Organisation exécutive test',
        source_document='Document test',
    )
    sc = Organe.objects.create(
        version=version, code='SC-EXE', name='Sous-commission exécutive',
        type=Organe.Type.SC, source_reference='Source test',
    )
    group = GroupeCible.objects.create(
        sc=sc, code='GT-EXE', name='Groupe exécutif',
        activity='PRODUCTION', source_reference='Source test',
    )
    return version, sc, group


def test_executive_dashboard_requires_aggregate_access(client, expert_factory):
    outsider = expert_factory()
    client.force_login(outsider.user)

    response = client.get(reverse('web:executive_dashboard'))

    assert response.status_code == 403


def test_executive_dashboard_aggregates_the_six_sections(client, expert_factory, ctm_factory, wg_factory):
    expert = expert_factory()
    _coordinator(expert)
    version, sc, group = _current_scope()
    ctm = ctm_factory(number=91, name='CTM exécutif')
    wg = wg_factory(ctm=ctm, number=91, name='WG exécutif')
    norme = Norme.objects.create(
        title='Norme exécutive', reference_number='EXE-001',
        description='Test', ctm=ctm, wg=wg, status='PILOTAGE_REVIEW',
    )
    due = timezone.localdate() + timedelta(days=20)
    task = Tache.objects.create(
        target_group=group, norme=norme, titre='Préparer le dossier',
        assigned_to=expert, due_date=due, weight=4, progress=60,
        status='IN_PROGRESS', review_status='ACCEPTED',
    )
    reunion = Reunion.objects.create(
        type='CTM', titre='Réunion exécutive', date=timezone.now(),
        status='COMPLETED',
    )
    Presence.objects.create(reunion=reunion, expert=expert, status='PRESENT')
    ActivityAlert.objects.create(
        severity='ACTION', status='OPEN', kind='LATE',
        message='Retard de production', expert=expert, task=task, norme=norme,
    )

    result = build_executive_dashboard(
        timezone.localdate() - timedelta(days=60), timezone.localdate(),
    )

    assert result['meta']['organization'] == version.name
    assert result['overview']['task_count'] == 1
    assert result['overview']['open_tasks'] == 1
    assert result['overview']['norms_in_progress'] == 1
    assert result['overview']['meetings'] == 1
    assert result['overview']['presence_rate'] == 100.0
    assert result['overview']['open_alerts'] == 1
    assert result['performance']['rows'][0]['code'] == sc.code
    assert result['performance']['rows'][0]['production'] == 60.0
    assert result['norms']['pipeline_total'] == 1
    assert result['attendance']['types'][0]['rate'] == 100.0
    assert result['compliance']['alerts_by_severity']['action'] == 1


def test_executive_dashboard_page_exposes_chart_contract(client, expert_factory):
    expert = expert_factory()
    _coordinator(expert)
    client.force_login(expert.user)

    response = client.get(reverse('web:executive_dashboard'))

    assert response.status_code == 200
    body = response.content.decode()
    for chart_id in (
        'exec-gauge-chart', 'exec-radar-chart', 'exec-task-donut',
        'exec-performance-chart', 'exec-scatter-chart', 'exec-pipeline-chart',
        'exec-gantt-chart', 'exec-attendance-donut', 'exec-threshold-chart',
        'exec-heatmap-chart', 'exec-load-chart', 'exec-capacity-chart',
        'exec-specialties-chart', 'exec-compliance-chart',
    ):
        assert f'id="{chart_id}"' in body
    assert 'Tableau de bord exécutif' in body
    assert 'executive-dashboard-data' in body


def test_empty_executive_dashboard_states_are_explicit(client, expert_factory):
    expert = expert_factory()
    _coordinator(expert)
    client.force_login(expert.user)

    response = client.get(reverse('web:executive_dashboard'))

    assert response.status_code == 200
    assert response.context['executive']['overview']['task_count'] == 0
    assert response.context['executive']['overview']['presence_rate'] is None
    assert 'Non configuré' in response.content.decode()
