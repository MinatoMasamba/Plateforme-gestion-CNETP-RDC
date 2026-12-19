"""Vues de la console d'administration."""
import csv
import json
from datetime import date, datetime, timedelta

from django.apps import apps
from django.conf import settings
from django.contrib import admin, messages
from django.contrib.admin.exceptions import DisallowedModelAdminLookup
from django.contrib.admin.models import LogEntry
from django.contrib.admin.views.main import IncorrectLookupParameters
from django.contrib.auth.forms import SetPasswordForm
from django.core.cache import cache
from django.core.exceptions import FieldError, PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import models
from django.db.models import Count, Max, Q, Sum
from django.db.models.functions import TruncMonth
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.shortcuts import get_object_or_404
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.core.account_services import (
    deactivate_user,
    is_last_active_superuser,
    previous_expert_status,
    reactivate_user,
)
from apps.core.models import AuditLog, User
from apps.experts.models import ProfileUpdate
from apps.governance.models import ActivitySession
from apps.governance.assignment_models import ExpertAssignmentChange
from apps.governance.assignment_service import can_decide_assignment, decide_assignment_change
from apps.messaging.models import Message
from apps.norms.models import (
    Norme,
    NormeComment,
    NormeDocumentImport,
    NormeVersion,
    NormeVote,
    NormeReadVisit,
)

from .console_audit import record_admin_action, record_user_action, recent_activity, snapshot
from .console_changelist import ConsoleChangeList, canonical_filter_request, filter_groups
from .console_forms import ConsoleUserCreationForm, ConsoleUserEditForm, build_model_form
from .console_permissions import console_required
from .console_registry import (
    admin_url,
    console_url,
    get_local_model,
    get_model_admin,
    is_local_model,
    local_app_configs,
    model_permissions,
)

APP_ICONS = {
    'core': 'users',
    'experts': 'user-check',
    'norms': 'book-open',
    'governance': 'landmark',
    'validation': 'badge-check',
    'payments': 'wallet',
    'meetings': 'calendar-days',
    'documents': 'files',
    'messaging': 'message-square',
    'amendments': 'file-pen-line',
    'gemini_drafts': 'sparkles',
    'ia_agent': 'bot',
    'mobileapp': 'smartphone',
    'public': 'globe',
    'dashboard': 'layout-dashboard',
}
MONTHS_FR = [
    'Janv.', 'Févr.', 'Mars', 'Avr.', 'Mai', 'Juin',
    'Juil.', 'Août', 'Sept.', 'Oct.', 'Nov.', 'Déc.',
]
SENSITIVE_FIELDS = {'password', 'code', 'token', 'secret'}
NEURONNE_MANAGED_MODELS = {
    'core.user', 'experts.expert', 'governance.ctcmembership',
    'governance.pilotagemembreship', 'governance.affectation',
    'governance.affectationsouscommission', 'governance.mandatorganisation',
}


def _get_model_or_404(app_label, model_name):
    try:
        return get_local_model(app_label, model_name)
    except LookupError as exc:
        raise Http404('Modèle introuvable.') from exc


def _get_object_or_404(model, pk):
    try:
        return model._base_manager.get(pk=pk)
    except (model.DoesNotExist, ValueError, ValidationError) as exc:
        raise Http404('Objet introuvable.') from exc


def _pagination_context(page_obj, request):
    params = request.GET.copy()
    params.pop('p', None)

    def url_for(number):
        values = params.copy()
        values['p'] = number
        return '?' + values.urlencode()

    pages = []
    for number in page_obj.paginator.get_elided_page_range(
        page_obj.number,
        on_each_side=2,
        on_ends=1,
    ):
        if number == page_obj.paginator.ELLIPSIS:
            pages.append({'ellipsis': True})
        else:
            pages.append({
                'number': number,
                'current': number == page_obj.number,
                'url': url_for(number),
            })
    return {
        'pages': pages,
        'previous_url': url_for(page_obj.previous_page_number()) if page_obj.has_previous() else None,
        'next_url': url_for(page_obj.next_page_number()) if page_obj.has_next() else None,
        'pagination_meta': (
            f'{page_obj.paginator.count} résultat'
            f'{"" if page_obj.paginator.count == 1 else "s"}'
            f' · page {page_obj.number} sur {page_obj.paginator.num_pages}'
        ),
    }


def _set_audit_fields(instance, user, creating=False):
    field_names = {field.name for field in instance._meta.fields}
    if creating and 'created_by' in field_names:
        instance.created_by = user
    if 'updated_by' in field_names:
        instance.updated_by = user


def _month_starts(count=12):
    now = timezone.localdate().replace(day=1)
    months = []
    for offset in range(count - 1, -1, -1):
        year = now.year
        month = now.month - offset
        while month <= 0:
            month += 12
            year -= 1
        months.append(date(year, month, 1))
    return months


def _activity_chart():
    months = _month_starts()
    start = timezone.make_aware(datetime.combine(months[0], datetime.min.time()))
    admin_counts = {
        row['month'].date(): row['total']
        for row in LogEntry.objects.filter(action_time__gte=start)
        .annotate(month=TruncMonth('action_time'))
        .values('month')
        .annotate(total=Count('id'))
    }
    business_counts = {
        row['month'].date(): row['total']
        for row in AuditLog.objects.filter(timestamp__gte=start)
        .annotate(month=TruncMonth('timestamp'))
        .values('month')
        .annotate(total=Count('id'))
    }
    labels = [f'{MONTHS_FR[month.month - 1]} {month.year}' for month in months]
    return {
        'labels': labels,
        'admin': [admin_counts.get(month, 0) for month in months],
        'business': [business_counts.get(month, 0) for month in months],
    }


def _app_stats():
    cached = cache.get('console_app_stats')
    if cached is not None:
        return cached
    rows = []
    for app_config in local_app_configs():
        models = [model for model in app_config.get_models() if is_local_model(model)]
        if not models:
            continue
        rows.append({
            'label': app_config.verbose_name,
            'name': app_config.label,
            'icon': APP_ICONS.get(app_config.label, 'box'),
            'model_count': len(models),
            'total': sum(model._base_manager.count() for model in models),
            'url': reverse('console:models') + f'#app-{app_config.label}',
        })
    cache.set('console_app_stats', rows, 60)
    return rows


def _norm_chart():
    Norme = apps.get_model('norms', 'Norme')
    labels = dict(Norme.STATUS_CHOICES)
    rows = (
        Norme._base_manager.values('status')
        .annotate(total=Count('pk'))
        .order_by('-total')
    )
    return {
        'labels': [labels.get(row['status'], row['status']) for row in rows],
        'values': [row['total'] for row in rows],
    }


def _activity_period_starts():
    """Bornes locales du jour, de la semaine et du mois en cours."""
    now = timezone.localtime()
    today = now.date()
    tz = timezone.get_current_timezone()
    start_today = timezone.make_aware(datetime.combine(today, datetime.min.time()), tz)
    start_week = timezone.make_aware(
        datetime.combine(today - timedelta(days=today.weekday()), datetime.min.time()),
        tz,
    )
    start_month = timezone.make_aware(
        datetime.combine(today.replace(day=1), datetime.min.time()),
        tz,
    )
    return start_today, start_week, start_month


def _presence_map(user_ids, start):
    if not user_ids:
        return {}
    rows = (
        ActivitySession.objects
        .filter(user_id__in=user_ids, last_seen_at__gte=start)
        .values('user_id')
        .annotate(seconds=Sum('active_seconds'))
    )
    return {row['user_id']: row['seconds'] or 0 for row in rows}


def _count_map(queryset, field):
    return dict(
        queryset
        .values(field)
        .annotate(total=Count('pk'))
        .values_list(field, 'total')
    )


def _expert_activity_data(expert_queryset, days=30):
    """Consolide présence, productions, interventions et profils des experts."""
    expert_queryset = expert_queryset.select_related('user', 'structure')
    experts = list(expert_queryset)
    expert_ids = [expert.pk for expert in experts]
    user_ids = [expert.user_id for expert in experts]
    start_today, start_week, start_month = _activity_period_starts()
    range_start = timezone.now() - timedelta(days=days)

    presence_today = _presence_map(user_ids, start_today)
    presence_week = _presence_map(user_ids, start_week)
    presence_month = _presence_map(user_ids, start_month)
    editions = _count_map(
        NormeVersion.all_objects.filter(
            version_author_id__in=user_ids, created_at__gte=range_start,
        ),
        'version_author_id',
    )
    imports = _count_map(
        NormeDocumentImport.objects.filter(
            created_by_id__in=user_ids, imported_at__gte=range_start,
        ),
        'created_by_id',
    )
    creations = _count_map(
        Norme.all_objects.filter(
            created_by_id__in=user_ids, created_at__gte=range_start,
        ),
        'created_by_id',
    )
    comments = _count_map(
        NormeComment.objects.filter(
            author__user_id__in=user_ids, created_at__gte=range_start,
        ),
        'author__user_id',
    )
    votes = _count_map(
        NormeVote.objects.filter(
            voter__user_id__in=user_ids, vote_date__gte=range_start,
        ),
        'voter__user_id',
    )
    notes = _count_map(
        Message.objects.filter(
            sender_id__in=user_ids,
            is_technical_note=True,
            timestamp__gte=range_start,
        ),
        'sender_id',
    )
    last_seen = {
        row['user_id']: row['last_seen']
        for row in ActivitySession.objects
        .filter(user_id__in=user_ids)
        .values('user_id')
        .annotate(last_seen=Max('last_seen_at'))
    }
    profile_status = dict(
        ProfileUpdate.objects
        .filter(expert_id__in=expert_ids)
        .values_list('expert_id', 'status')
    )
    profile_labels = dict(ProfileUpdate.Status.choices)

    rows = []
    for expert in experts:
        user_id = expert.user_id
        rows.append({
            'expert': expert,
            'profile_status': profile_labels.get(
                profile_status.get(expert.pk), 'Aucun dossier de mise à jour',
            ),
            'today_seconds': presence_today.get(user_id, 0),
            'week_seconds': presence_week.get(user_id, 0),
            'month_seconds': presence_month.get(user_id, 0),
            'today_minutes': round(presence_today.get(user_id, 0) / 60),
            'week_minutes': round(presence_week.get(user_id, 0) / 60),
            'month_minutes': round(presence_month.get(user_id, 0) / 60),
            'editions': editions.get(user_id, 0),
            'imports': imports.get(user_id, 0),
            'creations': creations.get(user_id, 0),
            'comments': comments.get(user_id, 0),
            'votes': votes.get(user_id, 0),
            'notes': notes.get(user_id, 0),
            'contributions': (
                comments.get(user_id, 0) + votes.get(user_id, 0) + notes.get(user_id, 0)
            ),
            'last_seen': last_seen.get(user_id),
        })
    rows.sort(key=lambda row: (
        -row['week_seconds'],
        (row['expert'].user.get_full_name() or row['expert'].user.username).casefold(),
    ))

    overview = {
        'experts': len(experts),
        'connected_today': sum(1 for value in presence_today.values() if value),
        'presence_today_seconds': sum(presence_today.values()),
        'presence_week_seconds': sum(presence_week.values()),
        'presence_month_seconds': sum(presence_month.values()),
        'presence_today_minutes': round(sum(presence_today.values()) / 60),
        'presence_week_minutes': round(sum(presence_week.values()) / 60),
        'presence_month_minutes': round(sum(presence_month.values()) / 60),
        'editions': sum(editions.values()),
        'imports': sum(imports.values()),
        'creations': sum(creations.values()),
        'comments': sum(comments.values()),
        'votes': sum(votes.values()),
        'notes': sum(notes.values()),
        'contributions': sum(comments.values()) + sum(votes.values()) + sum(notes.values()),
        'days': days,
    }
    return rows, overview


@console_required
def assignment_requests(request):
    circuits = [circuit for circuit in ('LEGACY', 'PHOENIX')
                if can_decide_assignment(request.user, circuit)]
    requests = ExpertAssignmentChange.objects.filter(
        circuit__in=circuits,
    ).select_related(
        'expert__user', 'requester', 'legacy_ctm', 'legacy_wg',
        'phoenix_sc', 'phoenix_gt', 'decision_actor',
    )
    status_filter = request.GET.get('status', 'PENDING')
    if status_filter in ExpertAssignmentChange.Status.values:
        requests = requests.filter(status=status_filter)
    else:
        status_filter = 'PENDING'
        requests = requests.filter(status=status_filter)
    return render(request, 'dashboard/console/assignment_requests.html', {
        'page_title': 'Demandes d’affectation',
        'assignment_requests': requests[:100],
        'status_filter': status_filter,
    })


@console_required
@require_http_methods(['POST'])
def assignment_decision(request, pk):
    change = get_object_or_404(ExpertAssignmentChange, pk=pk)
    if not can_decide_assignment(request.user, change.circuit):
        raise PermissionDenied
    approved = request.POST.get('decision') == 'approve'
    if request.POST.get('decision') not in ('approve', 'reject'):
        messages.error(request, 'Décision invalide.')
        return redirect('console:assignment_requests')
    try:
        decide_assignment_change(
            change=change, actor=request.user, approved=approved,
            decision_reference=request.POST.get('decision_reference', ''),
            decision_reason=request.POST.get('decision_reason', ''),
        )
    except (PermissionDenied, ValidationError) as exc:
        messages.error(request, '; '.join(getattr(exc, 'messages', [str(exc)])))
    else:
        messages.success(request, 'Demande approuvée.' if approved else 'Demande rejetée.')
    return redirect('console:assignment_requests')


@console_required
def home(request):
    UserModel = apps.get_model('core', 'User')
    Expert = apps.get_model('experts', 'Expert')
    Norme = apps.get_model('norms', 'Norme')
    stats = [
        {
            'label': 'Comptes utilisateurs',
            'value': UserModel.objects.count(),
            'detail': f'{UserModel.objects.filter(is_active=True).count()} actifs',
            'icon': 'users',
            'url': reverse('console:users'),
        },
        {
            'label': 'Fiches d’experts',
            'value': Expert.objects.count(),
            'detail': f'{Expert.objects.filter(status="ACTIVE").count()} actifs',
            'icon': 'user-check',
            'url': reverse('console:model_list', args=['experts', 'expert']),
        },
        {
            'label': 'Normes',
            'value': Norme._base_manager.count(),
            'detail': f'{Norme._base_manager.filter(status="PUBLISHED").count()} publiées',
            'icon': 'book-open',
            'url': reverse('console:model_list', args=['norms', 'norme']),
        },
        {
            'label': 'Entrées du journal',
            'value': LogEntry.objects.count() + AuditLog.objects.count(),
            'detail': 'actions enregistrées',
            'icon': 'history',
            'url': reverse('console:audit'),
        },
    ]
    alerts = []
    pending_experts = Expert.objects.filter(status='PENDING').count()
    if pending_experts:
        alerts.append({
            'label': 'Experts en attente',
            'count': pending_experts,
            'url': reverse('console:model_list', args=['experts', 'expert']) + '?status=PENDING',
            'icon': 'user-clock',
        })
    decision_circuits = [circuit for circuit in ('LEGACY', 'PHOENIX')
                         if can_decide_assignment(request.user, circuit)]
    pending_assignments = ExpertAssignmentChange.objects.filter(
        status=ExpertAssignmentChange.Status.PENDING, circuit__in=decision_circuits,
    ).exclude(requester=request.user).count()
    if pending_assignments:
        alerts.append({
            'label': 'Demandes d’affectation', 'count': pending_assignments,
            'url': reverse('console:assignment_requests'), 'icon': 'user-round-check',
        })
    pending_norms = Norme._base_manager.exclude(status__in=['PUBLISHED', 'ARCHIVED']).count()
    if pending_norms:
        alerts.append({
            'label': 'Normes en circuit',
            'count': pending_norms,
            'url': reverse('console:model_list', args=['norms', 'norme']),
            'icon': 'book-open-check',
        })
    inactive_users = UserModel.objects.filter(is_active=False).count()
    if inactive_users:
        alerts.append({
            'label': 'Comptes désactivés',
            'count': inactive_users,
            'url': reverse('console:users') + '?status=inactive',
            'icon': 'user-x',
        })
    chart_data = {
        'activity': _activity_chart(),
        'apps': {
            'labels': [row['label'] for row in _app_stats()],
            'values': [row['total'] for row in _app_stats()],
        },
        'norms': _norm_chart(),
    }
    activity = chart_data['activity']
    activity_chart_rows = list(zip(activity['labels'], activity['admin'], activity['business'], strict=True))
    expert_activity_rows, expert_activity_overview = _expert_activity_data(
        Expert.objects.all(), days=30,
    )
    confirmed_readings = NormeReadVisit.objects.filter(read_at__isnull=False)
    return render(request, 'dashboard/console/home.html', {
        'page_title': 'Console d’administration',
        'stats': stats,
        'alerts': alerts,
        'apps': _app_stats(),
        'recent_activity': recent_activity(8),
        'chart_data': chart_data,
        'activity_chart_rows': activity_chart_rows,
        'app_chart_rows': list(zip(chart_data['apps']['labels'], chart_data['apps']['values'], strict=True)),
        'norm_chart_rows': list(zip(chart_data['norms']['labels'], chart_data['norms']['values'], strict=True)),
        'expert_activity_overview': expert_activity_overview,
        'expert_activity_rows': expert_activity_rows[:6],
        'norm_reading_count': confirmed_readings.values('norme_id', 'user_id').distinct().count(),
        'norm_reading_norms': confirmed_readings.values('norme_id').distinct().count(),
        'norm_reading_recent': confirmed_readings.select_related('user', 'norme').order_by('-read_at')[:6],
        'quick_actions': [
            {'label': 'Créer un utilisateur', 'url': reverse('console:user_create'), 'icon': 'user-plus'},
            {'label': 'Créer un expert', 'url': reverse('console:model_create', args=['experts', 'expert']), 'icon': 'user-plus'},
            {'label': 'Créer une norme', 'url': reverse('console:model_create', args=['norms', 'norme']), 'icon': 'file-plus'},
            {'label': 'Consulter le journal', 'url': reverse('console:audit'), 'icon': 'history'},
        ],
    })


@console_required
def norm_readers(request):
    """Lecture seule des seuils atteints, avec export soumis aux mêmes filtres."""
    queryset = NormeReadVisit.objects.filter(read_at__isnull=False).select_related('user', 'norme')
    query = request.GET.get('q', '').strip()[:200]
    if query:
        queryset = queryset.filter(
            Q(user__username__icontains=query) | Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) | Q(norme__reference_number__icontains=query) |
            Q(norme__title__icontains=query)
        )
    dates = {}
    for parameter in ('date_from', 'date_to'):
        value = request.GET.get(parameter, '')
        if value:
            try:
                dates[parameter] = date.fromisoformat(value)
            except ValueError:
                return HttpResponseBadRequest('Période invalide (AAAA-MM-JJ attendu).')
    if dates.get('date_from') and dates.get('date_to') and dates['date_from'] > dates['date_to']:
        return HttpResponseBadRequest('La fin doit suivre le début.')
    if dates.get('date_from'):
        queryset = queryset.filter(read_at__date__gte=dates['date_from'])
    if dates.get('date_to'):
        queryset = queryset.filter(read_at__date__lte=dates['date_to'])
    queryset = queryset.order_by('-read_at', '-pk')
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="lectures-normes-confirmees.csv"'
        response.write('\ufeff')
        writer = csv.writer(response, delimiter=';')
        writer.writerow(['Norme', 'Titre', 'Personne', 'Début de visite', 'Seuil atteint le', 'Secondes actives', 'Source'])
        def safe(value):
            value = str(value or '')
            return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) else value
        for visit in queryset.iterator(chunk_size=500):
            writer.writerow([safe(visit.norme.reference_number), safe(visit.norme.title),
                safe(visit.user.get_full_name() or visit.user.username),
                visit.started_at.isoformat(), visit.read_at.isoformat(), visit.active_seconds,
                'Lecteur de norme · 60 secondes actives'])
        return response
    page = Paginator(queryset, 25).get_page(request.GET.get('page'))
    return render(request, 'dashboard/console/norm_readers.html', {
        'page_title': 'Lectures mesurées des normes', 'page': page, 'query': query,
        'date_from': request.GET.get('date_from', ''), 'date_to': request.GET.get('date_to', ''),
        'total_readings': queryset.count(),
        'total_norms': queryset.values('norme_id').distinct().count(),
        'total_readers': queryset.values('user_id').distinct().count(),
    })


@console_required
def expert_activity(request):
    """Audit nominatif de présence, production et profils des experts."""
    Expert = apps.get_model('experts', 'Expert')
    try:
        days = int(request.GET.get('jours', '30'))
    except (TypeError, ValueError):
        days = 30
    if days not in {7, 30, 90}:
        days = 30
    query = request.GET.get('q', '').strip()[:120]
    queryset = Expert.objects.all()
    if query:
        queryset = queryset.filter(
            Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(user__username__icontains=query)
            | Q(user__email__icontains=query)
            | Q(structure__name__icontains=query)
            | Q(structure__acronym__icontains=query)
        )
    rows, overview = _expert_activity_data(queryset, days=days)
    paginator = Paginator(rows, 30)
    page_obj = paginator.get_page(request.GET.get('p'))
    context = {
        'page_title': 'Activité des experts',
        'page_obj': page_obj,
        'query': query,
        'days': days,
        'overview': overview,
    }
    context.update(_pagination_context(page_obj, request))
    return render(request, 'dashboard/console/expert_activity.html', context)


@console_required
def downloads(request):
    """Centre de téléchargement authentifié + statistiques et historique."""
    AppReleaseFile = apps.get_model('appstore', 'AppReleaseFile')
    AppDownloadEvent = apps.get_model('appstore', 'AppDownloadEvent')
    DocumentFile = apps.get_model('documents', 'DocumentFile')
    DocumentDownloadEvent = apps.get_model('documents', 'DocumentDownloadEvent')

    since = timezone.now() - timedelta(days=30)

    applications = list(
        AppReleaseFile.objects
        .select_related('version__application')
        .exclude(file='')
        .annotate(download_count=Count('download_events'))
        .order_by('version__application__name', 'version__version_number', 'platform')
    )
    documents = list(
        DocumentFile.objects
        .select_related('uploaded_by', 'expert')
        .annotate(download_count=Count('download_events'))
        .order_by('-created_at')
    )

    app_events = AppDownloadEvent.objects.select_related(
        'user', 'application', 'version', 'release_file',
    )
    doc_events = DocumentDownloadEvent.objects.select_related('user', 'document')

    app_total = app_events.count()
    doc_total = doc_events.count()
    app_recent = app_events.filter(completed_at__gte=since).count()
    doc_recent = doc_events.filter(created_at__gte=since).count()

    user_ids = set(
        app_events.exclude(user__isnull=True).values_list('user_id', flat=True)
    ) | set(
        doc_events.exclude(user__isnull=True).values_list('user_id', flat=True)
    )

    history = []
    for event in app_events.order_by('-completed_at')[:50]:
        history.append({
            'user': event.user,
            'label': f'{event.application.name} {event.version.version_number}',
            'kind': 'Application',
            'ip_address': event.ip_address,
            'created_at': event.completed_at,
        })
    for event in doc_events.order_by('-created_at')[:50]:
        history.append({
            'user': event.user,
            'label': event.document.title,
            'kind': 'Document',
            'ip_address': event.ip_address,
            'created_at': event.created_at,
        })
    history.sort(key=lambda item: item['created_at'], reverse=True)
    history = history[:50]

    top_apps = list(
        app_events.values('application__name')
        .annotate(total=Count('id'))
        .order_by('-total')[:10]
    )

    stats = [
        {
            'label': 'Téléchargements (applications)',
            'value': app_total,
            'detail': f'{app_recent} sur 30 jours',
            'icon': 'smartphone',
        },
        {
            'label': 'Téléchargements (documents)',
            'value': doc_total,
            'detail': f'{doc_recent} sur 30 jours',
            'icon': 'file-down',
        },
        {
            'label': 'Utilisateurs ayant téléchargé',
            'value': len(user_ids),
            'detail': 'comptes distincts',
            'icon': 'users',
        },
    ]

    return render(request, 'dashboard/console/downloads.html', {
        'page_title': 'Téléchargements',
        'applications': applications,
        'documents': documents,
        'application_count': len(applications),
        'document_count': len(documents),
        'stats': stats,
        'history': history,
        'top_apps': top_apps,
    })


@console_required
def models_index(request):
    query = request.GET.get('q', '').strip().lower()
    groups = []
    for app_config in local_app_configs():
        rows = []
        for model in app_config.get_models():
            if not is_local_model(model):
                continue
            label = str(model._meta.verbose_name_plural)
            if query and query not in label.lower() and query not in model._meta.model_name:
                continue
            permissions = model_permissions(request.user, model)
            if not permissions['view']:
                continue
            rows.append({
                'model': model,
                'label': label,
                'count': model._base_manager.count(),
                'permissions': permissions,
                'url': console_url('model_list', model),
            })
        if rows:
            groups.append({
                'label': app_config.verbose_name,
                'name': app_config.label,
                'icon': APP_ICONS.get(app_config.label, 'box'),
                'rows': rows,
            })
    return render(request, 'dashboard/console/models.html', {
        'page_title': 'Modèles',
        'groups': groups,
        'query': request.GET.get('q', ''),
    })


def _related_admin(model, related_field, related_pk):
    base_admin = get_model_admin(model)
    base_class = base_admin.__class__

    class RelatedConsoleAdmin(base_class):
        def get_queryset(self, request):
            return super().get_queryset(request).filter(**{related_field: related_pk})

    RelatedConsoleAdmin.__name__ = f'Related{base_class.__name__}'
    return RelatedConsoleAdmin(model, admin.site)


@console_required
def model_list(request, app_label, model_name):
    """Liste générique ou annuaire Experts, sur les droits et routes existants."""
    model = _get_model_or_404(app_label, model_name)
    if model is User:
        return redirect('console:users')
    model_admin = get_model_admin(model)
    if not model_admin.has_view_permission(request):
        raise PermissionDenied

    related_field = request.GET.get('related_field')
    related_pk = request.GET.get('related_pk')
    related_label = ''
    if related_field and related_pk:
        try:
            field = model._meta.get_field(related_field)
        except Exception as exc:
            raise Http404('Filtre de relation invalide.') from exc
        if not field.is_relation:
            raise Http404('Filtre de relation invalide.')
        model_admin = _related_admin(model, related_field, related_pk)
        related_label = field.verbose_name

    is_expert_directory = model._meta.label_lower == 'experts.expert'
    change_list_request = request
    directory_scope = None
    directory_state = None
    if is_expert_directory:
        from .console_experts import directory_admin
        model_admin, change_list_request, directory_scope, directory_state = directory_admin(model_admin, request)

    list_display = model_admin.get_list_display(request)
    list_display_links = model_admin.get_list_display_links(request, list_display)
    list_filter = model_admin.get_list_filter(request)
    date_hierarchy = getattr(model_admin, 'date_hierarchy', None)
    search_fields = model_admin.get_search_fields(request)
    list_select_related = model_admin.get_list_select_related(request)
    sortable_by = model_admin.get_sortable_by(request)
    try:
        change_list = ConsoleChangeList(
            canonical_filter_request(change_list_request, model, list_filter),
            model,
            list_display,
            list_display_links,
            list_filter,
            date_hierarchy,
            search_fields,
            list_select_related,
            getattr(model_admin, 'list_per_page', 100),
            getattr(model_admin, 'list_max_show_all', 200),
            (),
            model_admin,
            sortable_by,
            getattr(model_admin, 'search_help_text', None),
        )
    except (IncorrectLookupParameters, DisallowedModelAdminLookup, FieldError, ValueError) as exc:
        raise Http404('Filtre invalide.') from exc

    directory = {}
    if is_expert_directory:
        from .console_experts import directory_context, restore_directory_parameters
        restore_directory_parameters(change_list, directory_state)
        directory = directory_context(request, change_list, model_admin, directory_scope, directory_state)

    pages = []
    previous_url = None
    next_url = None
    pagination_meta = ''
    if change_list.paginator:
        try:
            page_number = change_list.paginator.validate_number(change_list.page_num)
        except Exception:
            page_number = 1
        for number in change_list.paginator.get_elided_page_range(page_number, on_each_side=2, on_ends=1):
            if number == change_list.paginator.ELLIPSIS:
                pages.append({'ellipsis': True})
            else:
                pages.append({
                    'number': number,
                    'current': number == page_number,
                    'url': change_list.get_query_string({'p': number}),
                })
        if page_number > 1:
            previous_url = change_list.get_query_string({'p': page_number - 1})
        if page_number < change_list.paginator.num_pages:
            next_url = change_list.get_query_string({'p': page_number + 1})
        pagination_meta = (
            f'{change_list.paginator.count} résultat'
            f'{"" if change_list.paginator.count == 1 else "s"}'
            f' · page {page_number} sur {change_list.paginator.num_pages}'
        )

    return render(request, 'dashboard/console/expert_list.html' if is_expert_directory else 'dashboard/console/model_list.html', {
        'page_title': str(model._meta.verbose_name_plural),
        'model': model,
        'opts': model._meta,
        'app_label': model._meta.app_label,
        'model_name': model._meta.model_name,
        'model_verbose_name': model._meta.verbose_name,
        'model_verbose_name_plural': model._meta.verbose_name_plural,
        'model_admin': model_admin,
        'cl': change_list,
        'filters': filter_groups(change_list),
        'pages': pages,
        'previous_url': previous_url,
        'next_url': next_url,
        'pagination_meta': pagination_meta,
        'permissions': model_permissions(request.user, model),
        'related_label': related_label,
        'related_clear_url': console_url('model_list', model),
        **directory,
    })


@console_required
@require_http_methods(['GET', 'POST'])
def model_create(request, app_label, model_name):
    model = _get_model_or_404(app_label, model_name)
    if model is User:
        return redirect('console:user_create')
    if (
        request.method == 'POST'
        and getattr(settings, 'NEURONNE_CONSOLE_WRITE_LOCK', False)
        and model._meta.label_lower in NEURONNE_MANAGED_MODELS
    ):
        raise PermissionDenied(
            'La création de ce type de compte ou d’adhésion est réservée à Neuronne.'
        )
    model_admin = get_model_admin(model)
    if not model_admin.has_add_permission(request):
        raise PermissionDenied
    FormClass = build_model_form(model_admin, request)
    form = FormClass(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)
        _set_audit_fields(instance, request.user, creating=True)
        instance.save()
        form.save_m2m()
        record_admin_action(request, 'CREATE', instance, 'Création via la console.')
        messages.success(request, f'{model._meta.verbose_name} créé(e).')
        return redirect('console:model_detail', app_label, model_name, instance.pk)
    return render(request, 'dashboard/console/model_form.html', {
        'page_title': f'Créer — {model._meta.verbose_name}',
        'model': model,
        'model_verbose_name': model._meta.verbose_name,
        'form': form,
        'is_create': True,
        'cancel_url': console_url('model_list', model),
        'submit_label': 'Créer',
    })


def _display_value(obj, field):
    if field.name in SENSITIVE_FIELDS:
        return '••••••'
    try:
        value = getattr(obj, field.name)
    except Exception:
        return '—'
    if field.choices and value is not None:
        display = getattr(obj, f'get_{field.name}_display', None)
        if display:
            value = display()
    if isinstance(value, datetime):
        if timezone.is_aware(value):
            value = timezone.localtime(value)
        return value.strftime('%d/%m/%Y %H:%M')
    if isinstance(value, date):
        return value.strftime('%d/%m/%Y')
    if isinstance(value, bool):
        return 'Oui' if value else 'Non'
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, indent=2)
    if value is None or value == '':
        return '—'
    return value


def _detail_fields(obj):
    rows = []
    for field in obj._meta.fields:
        if field.name in {'created_by', 'updated_by'}:
            continue
        link = None
        file_url = None
        value = _display_value(obj, field)
        raw = getattr(obj, field.name, None)
        if field.is_relation and raw is not None:
            related_model = field.related_model
            if related_model is not None and is_local_model(related_model):
                link = console_url('model_detail', related_model, raw.pk)
        if raw and hasattr(raw, 'url'):
            try:
                file_url = raw.url
            except ValueError:
                file_url = None
        rows.append({
            'name': field.name,
            'label': field.verbose_name,
            'value': value,
            'link': link,
            'file_url': file_url,
            'long': isinstance(field, (models.TextField, models.JSONField)),
        })
    return rows


def _m2m_rows(obj):
    rows = []
    for field in obj._meta.many_to_many:
        related_model = field.related_model
        if not is_local_model(related_model):
            continue
        values = []
        for item in getattr(obj, field.name).all()[:25]:
            values.append({
                'label': str(item),
                'url': console_url('model_detail', related_model, item.pk),
            })
        rows.append({
            'label': field.verbose_name,
            'values': values,
            'count': getattr(obj, field.name).count(),
        })
    return rows


def _reverse_rows(obj):
    rows = []
    for relation in obj._meta.related_objects:
        related_model = relation.related_model
        if related_model is None or not is_local_model(related_model):
            continue
        accessor = relation.get_accessor_name()
        if not accessor:
            continue
        try:
            manager = getattr(obj, accessor)
        except Exception:
            continue
        if not hasattr(manager, 'count'):
            continue
        count = manager.count()
        if not count:
            continue
        field_name = relation.field.name
        rows.append({
            'label': related_model._meta.verbose_name_plural,
            'count': count,
            'url': console_url('model_list', related_model)
            + f'?related_field={field_name}&related_pk={obj.pk}',
        })
    return rows


@console_required
def model_detail(request, app_label, model_name, pk):
    model = _get_model_or_404(app_label, model_name)
    if model is User:
        return redirect('console:user_detail', pk)
    model_admin = get_model_admin(model)
    if not model_admin.has_view_permission(request):
        raise PermissionDenied
    obj = _get_object_or_404(model, pk)
    try:
        admin_link = admin_url(model, obj.pk)
    except NoReverseMatch:
        admin_link = None
    return render(request, 'dashboard/console/model_detail.html', {
        'page_title': str(obj),
        'model': model,
        'model_verbose_name': model._meta.verbose_name,
        'object': obj,
        'fields': _detail_fields(obj),
        'm2m_rows': _m2m_rows(obj),
        'reverse_rows': _reverse_rows(obj),
        'permissions': model_permissions(request.user, model),
        'admin_url': admin_link,
        'edit_url': console_url('model_edit', model, obj.pk),
        'delete_url': console_url('model_delete', model, obj.pk),
        'list_url': console_url('model_list', model),
    })


@console_required
@require_http_methods(['GET', 'POST'])
def model_edit(request, app_label, model_name, pk):
    model = _get_model_or_404(app_label, model_name)
    if model is User:
        return redirect('console:user_edit', pk)
    model_admin = get_model_admin(model)
    obj = _get_object_or_404(model, pk)
    if not model_admin.has_change_permission(request, obj):
        raise PermissionDenied
    old_snapshot = snapshot(obj)
    FormClass = build_model_form(model_admin, request, obj)
    form = FormClass(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)
        _set_audit_fields(instance, request.user)
        instance.save()
        form.save_m2m()
        record_admin_action(request, 'UPDATE', instance, 'Modification via la console.', old_snapshot)
        messages.success(request, f'{model._meta.verbose_name} mis(e) à jour.')
        return redirect('console:model_detail', app_label, model_name, instance.pk)
    return render(request, 'dashboard/console/model_form.html', {
        'page_title': f'Modifier — {model._meta.verbose_name}',
        'model': model,
        'model_verbose_name': model._meta.verbose_name,
        'object': obj,
        'form': form,
        'is_create': False,
        'cancel_url': console_url('model_detail', model, obj.pk),
        'submit_label': 'Enregistrer',
    })


@console_required
@require_http_methods(['GET', 'POST'])
def model_delete(request, app_label, model_name, pk):
    model = _get_model_or_404(app_label, model_name)
    if model is User:
        raise PermissionDenied
    model_admin = get_model_admin(model)
    obj = _get_object_or_404(model, pk)
    if not model_admin.has_delete_permission(request, obj):
        raise PermissionDenied
    if request.method == 'POST':
        old_snapshot = snapshot(obj)
        object_pk = obj.pk
        object_repr = str(obj)
        try:
            obj.delete()
        except models.ProtectedError:
            messages.error(request, 'Suppression impossible : des objets protégés y sont liés.')
            return redirect('console:model_detail', app_label, model_name, object_pk)
        except models.RestrictedError:
            messages.error(request, 'Suppression impossible : des objets restreints y sont liés.')
            return redirect('console:model_detail', app_label, model_name, object_pk)
        obj.pk = object_pk
        record_admin_action(
            request,
            'DELETE',
            obj,
            f'Suppression de {object_repr}.',
            old_snapshot,
            object_repr=object_repr,
        )
        messages.success(request, f'{object_repr} supprimé(e).')
        return redirect('console:model_list', app_label, model_name)
    return render(request, 'dashboard/console/confirm_delete.html', {
        'page_title': f'Supprimer — {model._meta.verbose_name}',
        'model': model,
        'object': obj,
        'related_rows': _reverse_rows(obj),
        'cancel_url': console_url('model_detail', model, obj.pk),
    })


@console_required
def users(request):
    queryset = User.objects.select_related('expert_profile', 'expert_profile__structure')
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    role = request.GET.get('role', '')
    expert_status = request.GET.get('expert_status', '')
    if query:
        queryset = queryset.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )
    if status == 'active':
        queryset = queryset.filter(is_active=True)
    elif status == 'inactive':
        queryset = queryset.filter(is_active=False)
    if role == 'superuser':
        queryset = queryset.filter(is_superuser=True)
    elif role == 'staff':
        queryset = queryset.filter(is_staff=True)
    elif role == 'expert':
        queryset = queryset.filter(is_expert=True)
    elif role == 'ctc':
        queryset = queryset.filter(is_ctc_staff=True)
    elif role == 'minister':
        queryset = queryset.filter(is_minister=True)
    if expert_status:
        queryset = queryset.filter(expert_profile__status=expert_status)
    paginator = Paginator(queryset.order_by('-date_joined'), 25)
    page_obj = paginator.get_page(request.GET.get('p'))
    context = {
        'page_title': 'Utilisateurs',
        'page_obj': page_obj,
        'query': query,
        'status': status,
        'role': role,
        'expert_status': expert_status,
        'expert_statuses': apps.get_model('experts', 'Expert').STATUS_CHOICES,
        'can_create': request.user.has_perm('core.add_user'),
    }
    context.update(_pagination_context(page_obj, request))
    return render(request, 'dashboard/console/users.html', context)


@console_required
def user_detail(request, pk):
    user_obj = _get_object_or_404(User, pk)
    expert = getattr(user_obj, 'expert_profile', None)
    admin_logs = LogEntry.objects.filter(
        content_type__app_label='core',
        content_type__model='user',
        object_id=str(user_obj.pk),
    ).select_related('user').order_by('-action_time')[:20]
    business_logs = AuditLog.objects.filter(
        content_type='core.User',
        object_id=user_obj.pk,
    ).select_related('user').order_by('-timestamp')[:20]
    return render(request, 'dashboard/console/user_detail.html', {
        'page_title': str(user_obj),
        'object': user_obj,
        'expert': expert,
        'previous_expert_status': previous_expert_status(user_obj),
        'admin_logs': admin_logs,
        'business_logs': business_logs,
        'can_edit': request.user.has_perm('core.change_user')
        and (request.user.is_superuser or not user_obj.is_superuser),
        'can_deactivate': user_obj.is_active
        and user_obj != request.user
        and (request.user.is_superuser or not user_obj.is_superuser)
        and not is_last_active_superuser(user_obj),
        'can_reactivate': not user_obj.is_active
        and (request.user.is_superuser or not user_obj.is_superuser),
        'edit_url': reverse('console:user_edit', args=[user_obj.pk]),
        'password_url': reverse('console:user_password', args=[user_obj.pk]),
        'deactivate_url': reverse('console:user_deactivate', args=[user_obj.pk]),
        'reactivate_url': reverse('console:user_reactivate', args=[user_obj.pk]),
    })


@console_required
@require_http_methods(['GET', 'POST'])
def user_create(request):
    if not request.user.has_perm('core.add_user'):
        raise PermissionDenied
    if request.method == 'POST' and getattr(settings, 'NEURONNE_CONSOLE_WRITE_LOCK', False):
        raise PermissionDenied(
            'La création d’un utilisateur est réservée à Neuronne, l’assistant d’administration.'
        )
    form = ConsoleUserCreationForm(request.POST or None, actor=request.user)
    if request.method == 'POST' and form.is_valid():
        user_obj = form.save()
        record_user_action(request, 'CREATE', user_obj, 'Création via la console.')
        messages.success(request, 'Utilisateur créé.')
        return redirect('console:user_detail', user_obj.pk)
    return render(request, 'dashboard/console/user_form.html', {
        'page_title': 'Créer un utilisateur',
        'form': form,
        'is_create': True,
        'cancel_url': reverse('console:users'),
        'submit_label': 'Créer',
    })


@console_required
@require_http_methods(['GET', 'POST'])
def user_edit(request, pk):
    user_obj = _get_object_or_404(User, pk)
    if not request.user.has_perm('core.change_user'):
        raise PermissionDenied
    if user_obj.is_superuser and not request.user.is_superuser:
        raise PermissionDenied
    old_snapshot = snapshot(user_obj)
    form = ConsoleUserEditForm(
        request.POST or None,
        instance=user_obj,
        actor=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        new_active = form.cleaned_data.get('is_active', user_obj.is_active)
        new_superuser = form.cleaned_data.get('is_superuser', user_obj.is_superuser)
        if user_obj == request.user and not new_active:
            form.add_error(None, 'Vous ne pouvez pas désactiver votre propre compte.')
        elif is_last_active_superuser(user_obj) and (not new_active or not new_superuser):
            form.add_error(None, 'Le dernier superutilisateur actif doit rester actif.')
        else:
            user_obj = form.save()
            record_user_action(request, 'UPDATE', user_obj, 'Modification via la console.', old_snapshot)
            messages.success(request, 'Utilisateur mis à jour.')
            return redirect('console:user_detail', user_obj.pk)
    return render(request, 'dashboard/console/user_form.html', {
        'page_title': f'Modifier — {user_obj}',
        'object': user_obj,
        'form': form,
        'is_create': False,
        'cancel_url': reverse('console:user_detail', args=[user_obj.pk]),
        'submit_label': 'Enregistrer',
    })


@console_required
@require_http_methods(['GET', 'POST'])
def user_password(request, pk):
    user_obj = _get_object_or_404(User, pk)
    if not request.user.has_perm('core.change_user'):
        raise PermissionDenied
    if user_obj.is_superuser and not request.user.is_superuser:
        raise PermissionDenied
    form = SetPasswordForm(user_obj, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        record_user_action(request, 'UPDATE', user_obj, 'Réinitialisation du mot de passe.')
        messages.success(request, 'Mot de passe réinitialisé.')
        return redirect('console:user_detail', user_obj.pk)
    return render(request, 'dashboard/console/user_form.html', {
        'page_title': f'Mot de passe — {user_obj}',
        'object': user_obj,
        'form': form,
        'is_create': False,
        'cancel_url': reverse('console:user_detail', args=[user_obj.pk]),
        'submit_label': 'Réinitialiser',
    })


@console_required
@require_http_methods(['GET', 'POST'])
def user_deactivate(request, pk):
    user_obj = _get_object_or_404(User, pk)
    if not request.user.has_perm('core.change_user'):
        raise PermissionDenied
    if user_obj.is_superuser and not request.user.is_superuser:
        raise PermissionDenied
    if user_obj == request.user:
        messages.error(request, 'Vous ne pouvez pas désactiver votre propre compte.')
        return redirect('console:user_detail', user_obj.pk)
    if is_last_active_superuser(user_obj):
        messages.error(request, 'Impossible de désactiver le dernier superutilisateur actif.')
        return redirect('console:user_detail', user_obj.pk)
    expert = getattr(user_obj, 'expert_profile', None)
    if request.method == 'POST':
        old_snapshot = snapshot(user_obj)
        old_expert_snapshot = snapshot(expert) if expert else None
        deactivate_user(user_obj)
        record_user_action(request, 'UPDATE', user_obj, 'Désactivation du compte.', old_snapshot)
        if expert:
            expert.refresh_from_db()
            if old_expert_snapshot and old_expert_snapshot.get('status') != expert.status:
                record_admin_action(
                    request, 'UPDATE', expert,
                    'Suspension suite à la désactivation du compte.',
                    old_expert_snapshot,
                )
        messages.success(request, 'Compte désactivé.')
        return redirect('console:user_detail', user_obj.pk)
    return render(request, 'dashboard/console/confirm_user.html', {
        'page_title': 'Désactiver le compte',
        'object': user_obj,
        'expert': expert,
        'action': 'deactivate',
        'cancel_url': reverse('console:user_detail', args=[user_obj.pk]),
    })


@console_required
@require_http_methods(['GET', 'POST'])
def user_reactivate(request, pk):
    user_obj = _get_object_or_404(User, pk)
    if not request.user.has_perm('core.change_user'):
        raise PermissionDenied
    if user_obj.is_superuser and not request.user.is_superuser:
        raise PermissionDenied
    expert = getattr(user_obj, 'expert_profile', None)
    if request.method == 'POST':
        restore = request.POST.get('restore_expert_status') == 'on'
        old_snapshot = snapshot(user_obj)
        old_expert_snapshot = snapshot(expert) if expert else None
        reactivate_user(user_obj, restore_expert_status=restore)
        record_user_action(request, 'UPDATE', user_obj, 'Réactivation du compte.', old_snapshot)
        if expert:
            expert.refresh_from_db()
            if old_expert_snapshot and old_expert_snapshot.get('status') != expert.status:
                record_admin_action(
                    request, 'UPDATE', expert,
                    'Rétablissement du statut expert après réactivation.',
                    old_expert_snapshot,
                )
        messages.success(request, 'Compte réactivé.')
        return redirect('console:user_detail', user_obj.pk)
    return render(request, 'dashboard/console/confirm_user.html', {
        'page_title': 'Réactiver le compte',
        'object': user_obj,
        'expert': expert,
        'previous_expert_status': previous_expert_status(user_obj),
        'action': 'reactivate',
        'cancel_url': reverse('console:user_detail', args=[user_obj.pk]),
    })


def _changes_summary(changes):
    if not changes:
        return ''
    if not isinstance(changes, dict):
        return changes if isinstance(changes, str) else json.dumps(changes, ensure_ascii=False)
    parts = []
    for field, values in list(changes.items())[:6]:
        if isinstance(values, dict) and ('old' in values or 'new' in values):
            parts.append(f'{field}: {values.get("old", "—")} → {values.get("new", "—")}')
        else:
            value = values if isinstance(values, str) else json.dumps(values, ensure_ascii=False)
            parts.append(f'{field}: {value}')
    if len(changes) > 6:
        parts.append(f'+{len(changes) - 6} autre(s)')
    return ' · '.join(parts)


@console_required
def audit(request):
    tab = request.GET.get('tab', 'admin')
    if tab not in {'admin', 'business'}:
        tab = 'admin'
    query = request.GET.get('q', '').strip()
    action = request.GET.get('action', '')
    if tab == 'admin':
        queryset = LogEntry.objects.select_related('user', 'content_type')
        if query:
            queryset = queryset.filter(
                Q(object_repr__icontains=query)
                | Q(change_message__icontains=query)
                | Q(user__username__icontains=query)
            )
        if action:
            queryset = queryset.filter(action_flag=action)
        queryset = queryset.order_by('-action_time')
        choices = [(1, 'Ajout'), (2, 'Modification'), (3, 'Suppression')]
    else:
        queryset = AuditLog.objects.select_related('user')
        if query:
            queryset = queryset.filter(
                Q(object_repr__icontains=query)
                | Q(content_type__icontains=query)
                | Q(user__username__icontains=query)
            )
        if action:
            queryset = queryset.filter(action=action)
        queryset = queryset.order_by('-timestamp')
        choices = AuditLog.ACTION_CHOICES
    page_obj = Paginator(queryset, 50).get_page(request.GET.get('p'))
    rows = []
    for log in page_obj.object_list:
        if tab == 'admin':
            rows.append({
                'when': log.action_time,
                'user': log.user,
                'action': log.get_action_flag_display(),
                'label': log.object_repr,
                'detail': log.get_change_message(),
            })
        else:
            rows.append({
                'when': log.timestamp,
                'user': log.user,
                'action': log.get_action_display(),
                'label': log.object_repr,
                'detail': _changes_summary(log.changes),
            })
    context = {
        'page_title': 'Journal d’audit',
        'tab': tab,
        'page_obj': page_obj,
        'rows': rows,
        'query': query,
        'action': action,
        'action_choices': choices,
    }
    context.update(_pagination_context(page_obj, request))
    return render(request, 'dashboard/console/audit.html', context)
