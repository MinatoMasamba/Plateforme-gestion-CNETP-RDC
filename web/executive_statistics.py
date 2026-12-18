"""Agrégats du tableau de bord exécutif du Comité de Pilotage."""
import re
from collections import Counter, defaultdict
from datetime import date, timedelta

from django.db.models import Q
from django.utils import timezone

from apps.experts.models import Expert
from apps.governance.activity_supervision import (
    build_exceptions, calculate_scope_metrics, task_state,
)
from apps.governance.models import (
    ActivityAlert, CTM, GroupeCible, MandatOrganisation, Organe, Tache,
    WorkExpectation,
)
from apps.governance.phoenix_models import AffectationSousCommission
from apps.governance.phoenix_runtime import current_organisation_version
from apps.meetings.models import (
    Presence, ProcessusVerbaux, ReglePresence, Reunion,
)
from apps.norms.models import Norme

TASK_STATUS_LABELS = dict(Tache._meta.get_field('status').choices)
NORM_STATUS_LABELS = dict(Norme.STATUS_CHOICES)
MEETING_TYPE_LABELS = dict(Reunion.TYPE_CHOICES)
PRESENCE_LABELS = dict(Presence.STATUS_CHOICES)
ALERT_SEVERITY_LABELS = dict(ActivityAlert.Severity.choices)
ALERT_STATUS_LABELS = dict(ActivityAlert.Status.choices)
OPEN_ALERT_STATUSES = {'OPEN', 'HANDLED', 'BLOCKED', 'POSTPONEMENT'}
NORM_STATUS_ORDER = [code for code, _ in Norme.STATUS_CHOICES]
NORM_PIPELINE_ORDER = [
    'DRAFT', 'INTERNAL_REVIEW', 'CTM_REVIEW', 'LEGISTIC_REVIEW',
    'PUBLIC_INQUIRY', 'PILOTAGE_REVIEW', 'FINAL_REVIEW', 'ADOPTED',
    'HOMOLOGATED', 'PUBLISHED', 'ARCHIVED',
]
TASK_STATUS_COLORS = {
    'PLANNED': '#94a3b8',
    'IN_PROGRESS': '#0095c9',
    'BLOCKED': '#db3832',
    'ON_HOLD': '#fff24b',
    'COMPLETED': '#15803d',
}
NORM_STATUS_COLORS = {
    'DRAFT': '#94a3b8', 'INTERNAL_REVIEW': '#38bdf8', 'CTM_REVIEW': '#0095c9',
    'LEGISTIC_REVIEW': '#6366f1', 'PUBLIC_INQUIRY': '#a855f7',
    'PILOTAGE_REVIEW': '#f59e0b', 'FINAL_REVIEW': '#fb7185',
    'ADOPTED': '#16a34a', 'HOMOLOGATED': '#15803d',
    'PUBLISHED': '#047857', 'ARCHIVED': '#475569',
}
COMPLIANCE_THRESHOLDS = {
    'qualite': 85, 'completude': 80, 'avancement': 80,
    'presence': 75, 'engagement': 80,
}


def _pct(numerator, denominator):
    if not denominator:
        return None
    return round(float(numerator) * 100 / float(denominator), 1)


def _average(values):
    values = [value for value in values if value is not None]
    if not values:
        return None
    return round(sum(values) / len(values), 1)


def _hours(minutes):
    if minutes is None:
        return None
    return round(float(minutes) / 60, 1)


def _month_starts(start, end):
    cursor = date(start.year, start.month, 1)
    last = date(end.year, end.month, 1)
    months = []
    while cursor <= last:
        months.append(cursor)
        cursor = date(cursor.year + (cursor.month == 12), 1 if cursor.month == 12 else cursor.month + 1, 1)
    return months[-12:]


def _week_starts(start, end, limit=12):
    cursor = end - timedelta(days=end.weekday())
    first = start - timedelta(days=start.weekday())
    weeks = []
    while cursor >= first:
        weeks.append(cursor)
        cursor -= timedelta(weeks=1)
    return list(reversed(weeks[-limit:]))


def _week_of(day):
    return day - timedelta(days=day.weekday())


def _scope():
    version = current_organisation_version()
    if not version:
        return version, [], []
    scs = list(
        Organe.objects.filter(version=version, type=Organe.Type.SC)
        .exclude(status='ARCHIVED')
        .prefetch_related('groupes').order_by('code')
    )
    groups = [group for sc in scs for group in sc.groupes.all()]
    return version, scs, groups


def _task_scope_queryset(scs, groups, start, end):
    queryset = (
        Tache.objects.select_related(
            'assigned_to__user', 'backup_assignee__user', 'norme',
            'target_group__sc', 'target_sc', 'working_group__ctm',
        )
        .prefetch_related('blocked_by')
        .filter(created_at__date__lte=end)
        .filter(Q(completed_at__isnull=True) | Q(completed_at__date__gte=start))
    )
    if scs:
        queryset = queryset.filter(Q(target_group__sc__in=scs) | Q(target_sc__in=scs))
    elif groups:
        queryset = queryset.filter(target_group__in=groups)
    return queryset


def _task_row(task):
    return {
        'id': task.pk,
        'title': task.titre,
        'status': task.status,
        'status_label': TASK_STATUS_LABELS.get(task.status, task.status),
        'state': task_state(task),
        'progress': task.progress,
        'weight': task.weight,
        'due_date': task.due_date.isoformat() if task.due_date else None,
        'assigned_to': task.assigned_to.full_name if task.assigned_to else '',
        'norme': task.norme.reference_number if task.norme else '',
        'sc': (
            task.target_group.sc.code if task.target_group_id and task.target_group.sc_id
            else task.target_sc.code if task.target_sc_id
            else task.working_group.ctm.name if task.working_group_id else ''
        ),
    }


def _metric_block(value, configured=False, sources=0):
    return {'value': value, 'configured': configured, 'sources': sources}


def _empty_metrics():
    return {
        key: _metric_block(None)
        for key in ('advancement', 'production', 'quality', 'engagement', 'completeness')
    } | {'updated_at': timezone.now()}


def _metrics_for_groups(groups, start, end, fallback_tasks):
    if groups:
        return calculate_scope_metrics(start=start, end=end, target_group_ids=[group.pk for group in groups])
    if fallback_tasks:
        weighted_total = sum(task.weight for task in fallback_tasks)
        weighted_done = sum(task.weight * task.progress for task in fallback_tasks)
        accepted = sum(task.review_status == 'ACCEPTED' for task in fallback_tasks)
        returned = sum(task.review_status == 'RETURNED' for task in fallback_tasks)
        complete = sum(
            bool(task.assigned_to_id and task.due_date and task.norme_id)
            for task in fallback_tasks
        )
        blocked = sum(task_state(task) == 'BLOCKED' for task in fallback_tasks)
        late = sum(task_state(task) == 'LATE' for task in fallback_tasks)
        on_track = len(fallback_tasks) - blocked - late
        return {
            'advancement': _metric_block(_pct(on_track, len(fallback_tasks)), True, len(fallback_tasks)),
            'production': _metric_block(_pct(weighted_done, weighted_total * 100), bool(weighted_total), len(fallback_tasks)),
            'quality': _metric_block(_pct(accepted, accepted + returned), bool(accepted + returned), accepted + returned),
            'engagement': _metric_block(None),
            'completeness': _metric_block(_pct(complete, len(fallback_tasks)), bool(fallback_tasks), len(fallback_tasks)),
            'updated_at': timezone.now(),
        }
    return _empty_metrics()


def _active_mandates(end):
    return (
        MandatOrganisation.objects.filter(
            status='ACTIVE', capacity='ORGANISATION', groupe__isnull=False,
        )
        .filter(Q(start_date__isnull=True) | Q(start_date__lte=end))
        .filter(Q(end_date__isnull=True) | Q(end_date__gte=end))
        .select_related('expert__user', 'groupe__sc')
    )


def _active_assignments(version, end):
    if not version:
        return AffectationSousCommission.objects.none()
    return (
        AffectationSousCommission.objects.filter(
            version=version,
            status__in=[
                AffectationSousCommission.Status.MIGRATED,
                AffectationSousCommission.Status.REVIEW,
            ],
            sc__isnull=False,
        )
        .filter(Q(effective_from__isnull=True) | Q(effective_from__lte=end))
        .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=end))
        .select_related('expert__user', 'sc')
    )


def _expert_capacity(end):
    expectations = (
        WorkExpectation.objects.filter(effective_from__lte=end)
        .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=end))
        .order_by('expert_id', '-effective_from')
    )
    capacity = {}
    for expectation in expectations:
        capacity.setdefault(expectation.expert_id, expectation.weekly_minutes)
    return capacity


def _norm_end(norme):
    for field in (
        'publication_date', 'homologation_date', 'adoption_date',
        'pilotage_validation_date', 'public_inquiry_end',
        'legistic_review_date', 'ctm_submission_date',
    ):
        value = getattr(norme, field)
        if value:
            return value
    return None


def _serialize_alert(alert):
    return {
        'id': alert.pk,
        'message': alert.message,
        'severity': alert.severity,
        'severity_label': ALERT_SEVERITY_LABELS.get(alert.severity, alert.severity),
        'status': alert.status,
        'status_label': ALERT_STATUS_LABELS.get(alert.status, alert.status),
        'kind': alert.kind,
        'expert': alert.expert.full_name if alert.expert else '',
        'task': alert.task.titre if alert.task else '',
        'norme': alert.norme.reference_number if alert.norme else '',
        'created_at': alert.created_at.date().isoformat(),
    }


def _serialize_exception(row):
    return {
        'severity': row['severity'],
        'kind': row['kind'],
        'label': row['label'],
        'detail': row['detail'],
        'due_date': row['task'].due_date.isoformat() if row['task'].due_date else None,
        'assigned_to': row['task'].assigned_to.full_name if row['task'].assigned_to else '',
    }


def build_executive_dashboard(start, end, *, today=None):
    today = today or timezone.localdate()
    version, scs, groups = _scope()
    tasks = list(_task_scope_queryset(scs, groups, start, end))
    task_rows = [_task_row(task) for task in tasks]
    metrics = _metrics_for_groups(groups, start, end, tasks)
    active_experts = list(Expert.objects.filter(status='ACTIVE').select_related('user', 'structure'))
    active_expert_count = len(active_experts)
    mandates = list(_active_mandates(end))
    assignments = list(_active_assignments(version, end))
    member_ids_by_sc = defaultdict(set)
    for mandate in mandates:
        if mandate.groupe_id and mandate.groupe.sc_id:
            member_ids_by_sc[mandate.groupe.sc_id].add(mandate.expert_id)
    for assignment in assignments:
        if assignment.sc_id:
            member_ids_by_sc[assignment.sc_id].add(assignment.expert_id)
    capacity_by_expert = _expert_capacity(end)

    status_counts = Counter(task.status for task in tasks)
    state_counts = Counter(task['state'] for task in task_rows)
    completed_tasks = status_counts.get('COMPLETED', 0)
    open_tasks = len(tasks) - completed_tasks
    total_weight = sum(task.weight for task in tasks)
    done_weight = sum(task.weight * task.progress for task in tasks)
    global_progress = _pct(done_weight, total_weight * 100)
    global_score = _average([
        metrics['production']['value'], metrics['quality']['value'],
        metrics['completeness']['value'], metrics['advancement']['value'],
    ])

    donut_segments = [
        {
            'name': TASK_STATUS_LABELS.get(code, code),
            'value': status_counts.get(code, 0),
            'color': TASK_STATUS_COLORS.get(code, '#94a3b8'),
        }
        for code in ('COMPLETED', 'IN_PROGRESS', 'PLANNED', 'ON_HOLD', 'BLOCKED')
    ]

    sc_rows = []
    if scs:
        for sc in scs:
            sc_group_ids = [group.pk for group in sc.groupes.all()]
            sc_tasks = [
                task for task in tasks
                if (task.target_group_id and task.target_group.sc_id == sc.pk)
                or task.target_sc_id == sc.pk
            ]
            sc_metrics = _metrics_for_groups(
                list(sc.groupes.all()), start, end, sc_tasks,
            ) if sc_group_ids else _metrics_for_groups([], start, end, sc_tasks)
            open_sc_tasks = [task for task in sc_tasks if task.status != 'COMPLETED']
            sc_rows.append({
                'code': sc.code,
                'name': sc.official_name or sc.name,
                'members': len(member_ids_by_sc[sc.pk]),
                'open_tasks': len(open_sc_tasks),
                'late_tasks': sum(task_state(task) == 'LATE' for task in sc_tasks),
                'blocked_tasks': sum(task_state(task) == 'BLOCKED' for task in sc_tasks),
                'weight': sum(task.weight for task in open_sc_tasks),
                'production': sc_metrics['production']['value'],
                'quality': sc_metrics['quality']['value'],
                'completeness': sc_metrics['completeness']['value'],
                'advancement': sc_metrics['advancement']['value'],
                'expert_ids': sorted(member_ids_by_sc[sc.pk]),
                'planned_minutes': sum(
                    task.expected_minutes or 0 for task in sc_tasks
                    if task.status != 'COMPLETED'
                ),
            })
    else:
        for ctm in CTM.objects.all().order_by('number'):
            ctm_tasks = [task for task in tasks if task.working_group_id and task.working_group.ctm_id == ctm.pk]
            if not ctm_tasks and tasks:
                continue
            open_ctm_tasks = [task for task in ctm_tasks if task.status != 'COMPLETED']
            ctm_metrics = _metrics_for_groups([], start, end, ctm_tasks)
            sc_rows.append({
                'code': f'CTM {ctm.number}',
                'name': ctm.name,
                'members': 0,
                'open_tasks': len(open_ctm_tasks),
                'late_tasks': sum(task_state(task) == 'LATE' for task in ctm_tasks),
                'blocked_tasks': sum(task_state(task) == 'BLOCKED' for task in ctm_tasks),
                'weight': sum(task.weight for task in open_ctm_tasks),
                'production': ctm_metrics['production']['value'],
                'quality': ctm_metrics['quality']['value'],
                'completeness': ctm_metrics['completeness']['value'],
                'advancement': ctm_metrics['advancement']['value'],
                'expert_ids': sorted({
                    task.assigned_to_id for task in ctm_tasks if task.assigned_to_id
                }),
                'planned_minutes': sum(
                    task.expected_minutes or 0 for task in ctm_tasks
                    if task.status != 'COMPLETED'
                ),
            })

    tasks_by_expert = defaultdict(list)
    for task in tasks:
        if task.assigned_to_id:
            tasks_by_expert[task.assigned_to_id].append(task)
    expert_rows = []
    for expert_id, expert_tasks in tasks_by_expert.items():
        expert = next((task.assigned_to for task in expert_tasks if task.assigned_to), None)
        if not expert:
            continue
        open_expert_tasks = [task for task in expert_tasks if task.status != 'COMPLETED']
        accepted = sum(task.review_status == 'ACCEPTED' for task in expert_tasks)
        returned = sum(task.review_status == 'RETURNED' for task in expert_tasks)
        expert_rows.append({
            'id': expert.pk,
            'name': expert.full_name,
            'initials': ''.join(part[:1] for part in expert.full_name.split()[:2]).upper(),
            'structure': expert.structure.acronym if expert.structure_id else '',
            'sc': next((row['sc'] for row in task_rows if row['assigned_to'] == expert.full_name and row['sc']), ''),
            'open_tasks': len(open_expert_tasks),
            'late_tasks': sum(task_state(task) == 'LATE' for task in expert_tasks),
            'weight': sum(task.weight for task in open_expert_tasks),
            'production': _pct(sum(task.weight * task.progress for task in expert_tasks), sum(task.weight for task in expert_tasks) * 100),
            'quality': _pct(accepted, accepted + returned),
            'capacity': capacity_by_expert.get(expert.pk),
        })
    expert_rows.sort(key=lambda row: (-row['open_tasks'], -row['late_tasks'], row['name'].lower()))
    expert_rows = expert_rows[:18]

    load_rows = [
        {
            'label': row['code'],
            'open_tasks': row['open_tasks'],
            'weight': row['weight'],
            'late_tasks': row['late_tasks'],
            'members': row['members'],
            'production': row['production'],
            'expert_ids': row.get('expert_ids', []),
            'planned_minutes': row.get('planned_minutes', 0),
        }
        for row in sc_rows
    ]
    if not load_rows:
        load_rows = [{
            'label': 'Périmètre global',
            'open_tasks': open_tasks,
            'weight': sum(task.weight for task in tasks if task.status != 'COMPLETED'),
            'late_tasks': state_counts.get('LATE', 0),
            'members': active_expert_count,
            'production': global_progress,
            'expert_ids': [expert.pk for expert in active_experts],
            'planned_minutes': sum(
                task.expected_minutes or 0 for task in tasks
                if task.status != 'COMPLETED'
            ),
        }]

    weeks = max(1, ((end - start).days + 1) / 7)
    capacity_rows = []
    for row in load_rows:
        expert_ids = set(row.get('expert_ids') or [])
        planned_minutes = row.get('planned_minutes') or 0
        capacity_minutes = sum(capacity_by_expert.get(expert_id, 0) for expert_id in expert_ids) * weeks
        capacity_rows.append({
            'label': row['label'],
            'planned_hours': _hours(planned_minutes),
            'capacity_hours': _hours(capacity_minutes) if capacity_minutes else None,
            'utilization': _pct(planned_minutes, capacity_minutes),
        })

    specialty_counts = Counter()
    experts_with_specialty = 0
    for expert in active_experts:
        parts = [
            part.strip() for part in re.split(r'[,;/]+', expert.specialties or '')
            if len(part.strip()) > 1 and any(char.isalpha() for char in part)
        ]
        if parts:
            experts_with_specialty += 1
        specialty_counts.update(part[:60] for part in parts)
    specialties = [
        {'label': label, 'value': count}
        for label, count in specialty_counts.most_common(12)
    ]

    norms = list(
        Norme.all_objects.filter(created_at__date__lte=end)
        .select_related('ctm', 'wg').order_by('-updated_at')
    )
    norm_status_counts = Counter(norme.status for norme in norms)
    pipeline_total = sum(norm_status_counts.get(code, 0) for code in NORM_PIPELINE_ORDER)
    pipeline = [
        {
            'code': code,
            'label': NORM_STATUS_LABELS.get(code, code),
            'value': norm_status_counts.get(code, 0),
            'color': NORM_STATUS_COLORS.get(code, '#94a3b8'),
            'share': _pct(norm_status_counts.get(code, 0), pipeline_total),
        }
        for code in NORM_PIPELINE_ORDER
    ]
    active_norms = [
        norme for norme in norms
        if norme.status not in ('PUBLISHED', 'ARCHIVED')
    ]
    active_norms.sort(key=lambda norme: (norme.start_date or date.min, norme.reference_number))
    gantt_rows = []
    for norme in active_norms[:18]:
        start_date = norme.start_date or today
        end_date = _norm_end(norme) or today + timedelta(days=90)
        if end_date < start_date:
            end_date = start_date + timedelta(days=30)
        status_index = NORM_STATUS_ORDER.index(norme.status) if norme.status in NORM_STATUS_ORDER else 0
        gantt_rows.append({
            'id': norme.pk,
            'label': f'{norme.reference_number} · {norme.title[:54]}',
            'reference': norme.reference_number,
            'status': norme.status,
            'status_label': NORM_STATUS_LABELS.get(norme.status, norme.status),
            'color': NORM_STATUS_COLORS.get(norme.status, '#94a3b8'),
            'start': start_date.isoformat(),
            'end': end_date.isoformat(),
            'progress': round(status_index * 100 / max(1, len(NORM_STATUS_ORDER) - 1)),
            'is_late': end_date < today and norme.status not in ('ADOPTED', 'HOMOLOGATED', 'PUBLISHED', 'ARCHIVED'),
        })

    months = _month_starts(start, end)
    created_by_month = Counter(
        norme.start_date.replace(day=1) for norme in norms
        if norme.start_date and start <= norme.start_date <= end
    )
    published_by_month = Counter(
        norme.publication_date.replace(day=1) for norme in norms
        if norme.publication_date and start <= norme.publication_date <= end
    )

    meetings = list(
        Reunion.objects.filter(date__date__range=(start, end))
        .exclude(status='CANCELLED').select_related('pv').order_by('-date')
    )
    presences = list(
        Presence.objects.filter(reunion__date__date__range=(start, end))
        .select_related('reunion')
    )
    presence_status_counts = Counter(presence.status for presence in presences)
    presence_total = sum(presence_status_counts.values())
    global_presence_rate = _pct(presence_status_counts.get('PRESENT', 0), presence_total)
    attendance_by_type = {}
    for meeting in meetings:
        row = attendance_by_type.setdefault(meeting.type, {
            'code': meeting.type,
            'label': MEETING_TYPE_LABELS.get(meeting.type, meeting.type),
            'meetings': 0, 'present': 0, 'absent': 0, 'excused': 0,
        })
        row['meetings'] += 1
    for presence in presences:
        row = attendance_by_type.setdefault(presence.reunion.type, {
            'code': presence.reunion.type,
            'label': MEETING_TYPE_LABELS.get(presence.reunion.type, presence.reunion.type),
            'meetings': 0, 'present': 0, 'absent': 0, 'excused': 0,
        })
        key = {'PRESENT': 'present', 'ABSENT': 'absent', 'EXCUSED': 'excused'}.get(presence.status)
        if key:
            row[key] += 1
    attendance_rows = []
    for row in attendance_by_type.values():
        total = row['present'] + row['absent'] + row['excused']
        row['rate'] = _pct(row['present'], total)
        row['total'] = total
        attendance_rows.append(row)
    attendance_rows.sort(key=lambda row: (-row['meetings'], row['label']))
    attendance_thresholds = {
        rule.type_reunion: rule.seuil_presence_pct for rule in ReglePresence.objects.all()
    }
    threshold_rows = [
        {
            'label': row['label'],
            'rate': row['rate'],
            'threshold': attendance_thresholds.get(row['code'], 60),
            'total': row['total'],
        }
        for row in attendance_rows
    ]
    attendance_weeks = _week_starts(start, end)
    attendance_types = [row['code'] for row in attendance_rows[:6]]
    attendance_cells = []
    for presence in presences:
        week = _week_of(presence.reunion.date.date())
        if week not in attendance_weeks or presence.reunion.type not in attendance_types:
            continue
        attendance_cells.append((
            attendance_weeks.index(week), attendance_types.index(presence.reunion.type),
            presence.status,
        ))
    heatmap_totals = defaultdict(lambda: [0, 0])
    for x, y, status in attendance_cells:
        heatmap_totals[(x, y)][1] += 1
        if status == 'PRESENT':
            heatmap_totals[(x, y)][0] += 1
    attendance_heatmap = [
        [x, y, _pct(values[0], values[1])]
        for (x, y), values in sorted(heatmap_totals.items())
    ]
    try:
        pvs = list(ProcessusVerbaux.objects.filter(reunion__date__date__range=(start, end)))
    except Exception:
        pvs = []
    quorum_total = sum(1 for pv in pvs if pv.quorum_atteint)
    recent_meetings = [
        {
            'id': meeting.pk,
            'title': meeting.titre,
            'type': meeting.get_type_display(),
            'date': meeting.date.date().isoformat(),
            'status': meeting.get_status_display(),
            'present': sum(1 for presence in presences if presence.reunion_id == meeting.pk and presence.status == 'PRESENT'),
            'total': sum(1 for presence in presences if presence.reunion_id == meeting.pk),
        }
        for meeting in meetings[:12]
    ]

    alert_queryset = (
        ActivityAlert.objects.filter(status__in=OPEN_ALERT_STATUSES)
        .select_related('expert__user', 'task', 'norme')
        .order_by('-created_at')
    )
    alerts = list(alert_queryset[:200])
    alert_rows = [_serialize_alert(alert) for alert in alerts[:18]]
    alerts_by_severity = Counter(alert.severity for alert in alerts)
    alerts_by_status = Counter(alert.status for alert in alerts)
    exceptions = build_exceptions(
        target_group_ids=[group.pk for group in groups] if groups else None,
        start=start, end=end, limit=18,
    )
    exception_rows = [_serialize_exception(row) for row in exceptions]

    compliance_indicators = [
        {'key': 'qualite', 'label': 'Qualité des livrables', 'value': metrics['quality']['value'], 'threshold': COMPLIANCE_THRESHOLDS['qualite']},
        {'key': 'completude', 'label': 'Complétude des dossiers', 'value': metrics['completeness']['value'], 'threshold': COMPLIANCE_THRESHOLDS['completude']},
        {'key': 'avancement', 'label': 'Respect du planning', 'value': metrics['advancement']['value'], 'threshold': COMPLIANCE_THRESHOLDS['avancement']},
        {'key': 'presence', 'label': 'Présence aux réunions', 'value': global_presence_rate, 'threshold': COMPLIANCE_THRESHOLDS['presence']},
        {'key': 'engagement', 'label': 'Engagement déclaré', 'value': metrics['engagement']['value'], 'threshold': COMPLIANCE_THRESHOLDS['engagement']},
    ]
    for indicator in compliance_indicators:
        indicator['status'] = (
            'non_configure' if indicator['value'] is None
            else 'conforme' if indicator['value'] >= indicator['threshold']
            else 'attention'
        )

    has_data = bool(tasks or norms or meetings or alerts or active_experts)

    return {
        'meta': {
            'organization': version.name if version else 'Organisation historique',
            'organization_code': version.code if version else '',
            'generated_at': timezone.localtime().isoformat(),
            'period_start': start.isoformat(),
            'period_end': end.isoformat(),
            'has_data': has_data,
            'data_note': (
                'Les indicateurs sont calculés à partir des tâches, normes, réunions, '
                'présences et alertes enregistrées. Un indicateur sans source reste '
                'explicitement non configuré.'
            ),
        },
        'overview': {
            'active_sc': len(scs),
            'groups': len(groups),
            'experts': active_expert_count,
            'open_tasks': open_tasks,
            'completed_tasks': completed_tasks,
            'late_tasks': state_counts.get('LATE', 0),
            'blocked_tasks': state_counts.get('BLOCKED', 0),
            'norms_in_progress': len(active_norms),
            'norms_published': norm_status_counts.get('PUBLISHED', 0),
            'meetings': len(meetings),
            'presence_rate': global_presence_rate,
            'open_alerts': len(alerts),
            'global_progress': global_progress,
            'global_score': global_score,
            'task_count': len(tasks),
            'donut': donut_segments,
            'radar': [
                {'key': 'production', 'label': 'Production', 'value': metrics['production']['value']},
                {'key': 'qualite', 'label': 'Qualité', 'value': metrics['quality']['value']},
                {'key': 'completude', 'label': 'Complétude', 'value': metrics['completeness']['value']},
                {'key': 'avancement', 'label': 'Avancement', 'value': metrics['advancement']['value']},
                {'key': 'engagement', 'label': 'Engagement', 'value': metrics['engagement']['value']},
            ],
        },
        'performance': {
            'rows': sc_rows,
            'experts': expert_rows,
            'scatter': [
                {
                    'name': row['code'],
                    'value': [row['open_tasks'], row['production'] if row['production'] is not None else 0, row['members'] or 1],
                    'late': row['late_tasks'],
                }
                for row in sc_rows
            ],
        },
        'norms': {
            'pipeline': pipeline,
            'pipeline_total': pipeline_total,
            'gantt': gantt_rows,
            'timeline': {
                'labels': [month.strftime('%m/%Y') for month in months],
                'created': [created_by_month.get(month, 0) for month in months],
                'published': [published_by_month.get(month, 0) for month in months],
            },
            'active_count': len(active_norms),
            'published_count': norm_status_counts.get('PUBLISHED', 0),
            'adopted_count': norm_status_counts.get('ADOPTED', 0),
            'late_count': sum(row['is_late'] for row in gantt_rows),
        },
        'attendance': {
            'rate': global_presence_rate,
            'donut': [
                {'name': PRESENCE_LABELS.get(code, code), 'value': presence_status_counts.get(code, 0),
                 'color': color}
                for code, color in (('PRESENT', '#15803d'), ('EXCUSED', '#f59e0b'), ('ABSENT', '#db3832'))
            ],
            'types': attendance_rows,
            'thresholds': threshold_rows,
            'heatmap': {
                'weeks': [week.strftime('%d/%m') for week in attendance_weeks],
                'types': [MEETING_TYPE_LABELS.get(code, code) for code in attendance_types],
                'cells': attendance_heatmap,
            },
            'quorum_rate': _pct(quorum_total, len(pvs)),
            'meetings': recent_meetings,
        },
        'workload': {
            'load': load_rows,
            'capacity': capacity_rows,
            'experts': expert_rows[:12],
            'specialties': specialties,
            'specialty_coverage': _pct(experts_with_specialty, active_expert_count),
            'expectations_configured': len(capacity_by_expert),
        },
        'compliance': {
            'indicators': compliance_indicators,
            'alerts_by_severity': {
                'action': alerts_by_severity.get('ACTION', 0),
                'watch': alerts_by_severity.get('WATCH', 0),
            },
            'alerts_by_status': [
                {'label': ALERT_STATUS_LABELS.get(code, code), 'value': alerts_by_status.get(code, 0)}
                for code in ('OPEN', 'HANDLED', 'BLOCKED', 'POSTPONEMENT', 'RESOLVED')
            ],
            'alerts': alert_rows,
            'exceptions': exception_rows,
            'quorum': {'total': len(pvs), 'reached': quorum_total},
            'conflicts': {'configured': False, 'count': 0},
        },
    }
