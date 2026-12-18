"""Indicateurs de poste du ST v3 : une seule lecture serveur pour les espaces et les rapports."""
from datetime import date, datetime
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.utils import timezone

from .st_ged_models import STGEDAnomaly, STGEDConfirmation, STGEDFile, STGEDIndexation
from .st_matrix import mandate_capabilities
from .st_operations import actor_mandate, visible_records
from .st_operations_models import STConfirmation
from .st_permissions import visible_meetings, visible_processus, visible_st_journal, visible_tasks
from .st_reports import visible_reports
from .st_status import age_days, process_status
from .st_spaces import space_context


def _as_date(value, label):
    if value in (None, ''):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise ValidationError(f'{label} au format AAAA-MM-JJ attendue.')


def _period(period_start, period_end):
    start = _as_date(period_start, 'Date de début')
    end = _as_date(period_end, 'Date de fin')
    if start and end and start > end:
        raise ValidationError('La fin de période doit suivre le début.')
    return start, end


def _filter_period(qs, field, start, end, date_field=False):
    if date_field:
        if start:
            qs = qs.filter(**{f'{field}__gte': start})
        if end:
            qs = qs.filter(**{f'{field}__lte': end})
        return qs
    if start:
        qs = qs.filter(**{f'{field}__date__gte': start})
    if end:
        qs = qs.filter(**{f'{field}__date__lte': end})
    return qs


def _period_label(start, end):
    if start and end:
        return f'du {start.isoformat()} au {end.isoformat()}'
    if start:
        return f'à partir du {start.isoformat()}'
    if end:
        return f'jusqu’au {end.isoformat()}'
    return 'non bornée'


def _task_metrics(qs, start, end):
    rows = list(qs)
    by_status = {}
    for row in rows:
        by_status[row.status] = by_status.get(row.status, 0) + 1
    today = timezone.localdate()
    completed = [row for row in rows if row.status == 'COMPLETED']
    overdue = [row for row in rows if row.status != 'COMPLETED' and row.due_date and row.due_date < today]
    in_period = _filter_period(qs, 'created_at', start, end)
    completed_in_period = _filter_period(
        qs.filter(status='COMPLETED', completed_at__isnull=False), 'completed_at', start, end,
    )
    progresses = [row.progress for row in rows]
    return {
        'total': len(rows),
        'planned': by_status.get('PLANNED', 0),
        'in_progress': by_status.get('IN_PROGRESS', 0),
        'completed': len(completed),
        'blocked': by_status.get('BLOCKED', 0),
        'on_hold': by_status.get('ON_HOLD', 0),
        'overdue': len(overdue),
        'created_in_period': in_period.count(),
        'completed_in_period': completed_in_period.count(),
        'average_progress': round(sum(progresses) / len(progresses), 1) if progresses else None,
    }


def _dossier_metrics(qs, start, end):
    rows = list(qs)
    by_status = {}
    for row in rows:
        code = process_status(row)['code']
        by_status[code] = by_status.get(code, 0) + 1
    overdue = [row for row in rows if age_days(row) > 14 and process_status(row)['code'] != 'VALIDEE']
    return {
        'total': len(rows),
        'validated': by_status.get('VALIDEE', 0),
        'returned': by_status.get('RENVOYEE', 0),
        'blocked': by_status.get('BLOQUEE', 0),
        'in_review': sum(by_status.get(code, 0) for code in ('REVUE_SC_ATTENTE', 'RAPPORT_RECU', 'EXAMEN_EN_COURS', 'CONSOLIDATION_TERMINEE')),
        'registered': by_status.get('ENREGISTREE', 0),
        'overdue': len(overdue),
        'received_in_period': _filter_period(qs, 'received_at', start, end).count(),
        'validated_in_period': _filter_period(qs, 'validated_at', start, end).count(),
    }


def _record_metrics(user, start, end):
    qs = visible_records(user)
    rows = list(qs)
    by_kind = {}
    for row in rows:
        by_kind[row.kind] = by_kind.get(row.kind, 0) + 1
    revisions = [row.versions.order_by('-number').first() for row in rows]
    revisions = [revision for revision in revisions if revision is not None]
    confirmed = set(STConfirmation.objects.filter(revision__in=revisions).values_list('revision_id', flat=True))
    return {
        'total': len(rows),
        'ptn': by_kind.get('PTN', 0),
        'finance': by_kind.get('FINANCE', 0),
        'work': by_kind.get('WORK', 0),
        'pending_confirmation': sum(revision.pk not in confirmed for revision in revisions),
        'confirmed_in_period': _filter_period(STConfirmation.objects.filter(revision__in=revisions), 'created_at', start, end).count(),
    }


def _reception_metrics(user):
    from .st_admin import readable_receptions
    from .st_admin_models import STReceptionPiece
    qs = readable_receptions(user)
    pieces = STReceptionPiece.objects.filter(reception__in=qs)
    return {
        'total': qs.count(),
        'registered': qs.filter(state='ENREGISTREE').count(),
        'anomaly': qs.filter(state='ANOMALIE').count(),
        'pieces': pieces.count(),
    }


def _ged_metrics(process_ids, start, end):
    files = STGEDFile.objects.filter(process_id__in=process_ids)
    indexations = STGEDIndexation.objects.filter(process_id__in=process_ids)
    anomalies = STGEDAnomaly.objects.filter(process_id__in=process_ids)
    confirmations = STGEDConfirmation.objects.filter(indexation__process_id__in=process_ids)
    return {
        'files': files.count(),
        'indexations': indexations.count(),
        'files_in_period': _filter_period(files, 'created_at', start, end).count(),
        'indexations_in_period': _filter_period(indexations, 'created_at', start, end).count(),
        'anomalies': anomalies.count(),
        'anomalies_open': sum(anomaly.status == 'OPEN' for anomaly in anomalies),
        'anomalies_transmitted': sum(anomaly.status == 'TRANSMITTED' for anomaly in anomalies),
        'anomalies_resolved': sum(anomaly.status == 'RESOLVED' for anomaly in anomalies),
        'returned': confirmations.filter(decision='RETURNED').count(),
        'confirmed': confirmations.filter(decision='CONFIRMED').count(),
    }


def _legal_metrics(user):
    from .st_legal import statistics
    return statistics(user)


def _report_metrics(user, start, end):
    qs = visible_reports(user)
    mine = qs.filter(owner=user)
    return {
        'total': qs.count(),
        'mine': mine.count(),
        'updated_in_period': _filter_period(qs, 'updated_at', start, end).count(),
    }


def _meeting_metrics(qs, start, end):
    today = timezone.localdate()
    return {
        'total': qs.count(),
        'upcoming': qs.filter(date__date__gte=today).count(),
        'in_period': _filter_period(qs, 'date', start, end).count(),
    }


def _activity_metrics(user, start, end):
    from .activity_models import ActivitySession
    qs = ActivitySession.objects.filter(user=user)
    scoped = _filter_period(qs, 'last_seen_at', start, end)
    return {
        'sessions': scoped.count(),
        'active_minutes': round((scoped.aggregate(total=Sum('active_seconds'))['total'] or 0) / 60),
    }


def _journal_metrics(mandate, start, end):
    qs = visible_st_journal(mandate)
    return {
        'entries': qs.count(),
        'entries_in_period': _filter_period(qs, 'created_at', start, end).count(),
    }


def _counts_line(label, value, total=None):
    if total is None:
        return f'{label} : {value}.'
    return f'{label} : {value} sur {total}.'


def suggested_sections(user, period_start=None, period_end=None, post=None, metrics=None):
    metrics = metrics or post_metrics(user, post=post, period_start=period_start, period_end=period_end)
    post_info = metrics['post']
    counts = metrics['counts']
    tasks = counts['tasks']
    dossiers = counts['dossiers']
    records = counts['records']
    ged = counts['ged']
    reports = counts['reports']
    meetings = counts['meetings']
    activity = counts['activity']
    receptions = counts['receptions']
    legal = counts['legal']
    generated = metrics['generated_at'][:10]
    object_lines = [
        f'{post_info["title"]} — {post_info["pole_label"]}.',
        post_info['mission'],
        f'Période couverte : {metrics["period"]["label"]}.',
        f'Indicateurs calculés côté serveur le {generated} ; aucune donnée non enregistrée n’est reprise.',
    ]
    activity_lines = [
        _counts_line('Dossiers suivis', dossiers['total']),
        _counts_line('Tâches suivies', tasks['total']),
        _counts_line('Réunions', meetings['total']),
        _counts_line('Réceptions administratives', receptions['total']),
        f'Activité mesurée : {activity["active_minutes"]} minute(s) sur {activity["sessions"]} session(s).',
    ]
    if legal is not None:
        activity_lines.append(
            f'Demandes juridiques : {legal["total"]} (ouvertes {legal["open"]}, en cours {legal["in_progress"]}, '
            f'répondues {legal["answered"]}, clôturées {legal["closed"]}).'
        )
    production_lines = [
        f'Dossiers validés : {dossiers["validated"]} ; en examen : {dossiers["in_review"]} ; renvoyés : {dossiers["returned"]}.',
        f'Tâches complétées : {tasks["completed"]} ; avancement moyen : {tasks["average_progress"] if tasks["average_progress"] is not None else "non mesuré"}.',
        f'Écritures de registre : {records["total"]} (PTN {records["ptn"]}, finance {records["finance"]}, travaux {records["work"]}).',
        f'Documents GED : {ged["files"]} fichier(s), {ged["indexations"]} indexation(s), {ged["confirmed"]} confirmation(s).',
        f'Rapports enregistrés : {reports["total"]} (dont {reports["mine"]} à mon nom).',
    ]
    vigilance_lines = [
        f'Tâches en retard : {tasks["overdue"]}.',
        f'Dossiers de plus de 14 jours non validés : {dossiers["overdue"]}.',
        f'Anomalies GED ouvertes : {ged["anomalies_open"]} ; transmises : {ged["anomalies_transmitted"]}.',
        f'Écritures en attente de confirmation : {records["pending_confirmation"]}.',
    ]
    if legal is not None:
        vigilance_lines.append(f'Demandes juridiques en retard : {legal["overdue"]} ; avis à confirmer : {legal["pending_confirmation"]}.')
    if not any((tasks['overdue'], dossiers['overdue'], ged['anomalies_open'], records['pending_confirmation'])):
        vigilance_lines.append('Aucun retard ni anomalie observés sur le périmètre autorisé.')
    return [
        {'title': 'Objet et périmètre', 'content': '\n'.join(object_lines)},
        {'title': 'Activité de la période', 'content': '\n'.join(activity_lines)},
        {'title': 'Production et preuves', 'content': '\n'.join(production_lines)},
        {'title': 'Retards et points de vigilance', 'content': '\n'.join(vigilance_lines)},
        {'title': 'Recommandations et prochaines étapes', 'content': ''},
    ]


def post_metrics(user, post=None, period_start=None, period_end=None):
    mandate = actor_mandate(user)
    post = post or mandate.poste
    start, end = _period(period_start, period_end)
    capabilities = mandate_capabilities(mandate)
    context = {**capabilities, **space_context(post, capabilities), 'poste': post, 'ctc_pole': post.organe.code}
    dossiers = visible_processus(mandate.expert, context)
    process_ids = list(dossiers.values_list('pk', flat=True))
    metrics = {
        'post': {
            'code': post.code,
            'title': post.title,
            'pole': post.organe.code,
            'pole_label': context['st_space_long_label'],
            'role': post.st_sub_role,
            'is_head': context['st_is_pole_head'],
            'mission': context['st_workspace']['mission'],
        },
        'period': {'start': start.isoformat() if start else None, 'end': end.isoformat() if end else None,
                   'label': _period_label(start, end)},
        'generated_at': timezone.now().isoformat(),
        'counts': {
            'dossiers': _dossier_metrics(dossiers, start, end),
            'tasks': _task_metrics(visible_tasks(mandate.expert, context), start, end),
            'records': _record_metrics(user, start, end),
            'receptions': _reception_metrics(user),
            'ged': _ged_metrics(process_ids, start, end),
            'legal': _legal_metrics(user) if post.code in ('ST-V3-13', 'ST-V3-14') else None,
            'reports': _report_metrics(user, start, end),
            'meetings': _meeting_metrics(visible_meetings(mandate.expert, context), start, end),
            'activity': _activity_metrics(user, start, end),
            'journal': _journal_metrics(mandate, start, end),
        },
    }
    metrics['sections'] = suggested_sections(user, post=post, metrics=metrics)
    return metrics
