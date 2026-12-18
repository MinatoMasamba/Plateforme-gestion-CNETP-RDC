"""Fiche expert et CV consultables depuis l'annuaire CTC."""
from collections import Counter
from pathlib import PurePath

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q, Sum
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from apps.experts.models import Expert
from apps.governance.activity_supervision import activity_access_for, log_sensitive_access
from apps.governance.models import (
    ActivitySession, CTCMembership, ChoixOrganisationExpert, MandatOrganisation, PosteOrganisation, STGEDFile,
    STReport, Tache,
)
from apps.governance.st_matrix import POLES, POSTS
from apps.governance.phoenix_runtime import active_st_mandate
from apps.governance.st_spaces import allowed_views_for_post
from apps.norms.models import NormeVersion
from web.ctc_experts import describe_affectation, directory_assignments, directory_structure, directory_version


def _target(request, pk):
    viewer = Expert.objects.filter(user=request.user).first()
    mandate = active_st_mandate(viewer) if viewer else None
    if mandate:
        allowed = 'experts' in allowed_views_for_post(mandate.poste)
    else:
        allowed = bool(viewer and CTCMembership.objects.filter(expert=viewer).exists())
    if not allowed:
        raise PermissionDenied('Accès réservé aux membres de la CTC.')
    return get_object_or_404(Expert.objects.select_related('user', 'structure', 'ctm'),
                             pk=pk, user__is_active=True)


@login_required(login_url='/se-connecter/')
@never_cache
def expert_detail(request, pk):
    target = _target(request, pk)
    can_view = activity_access_for(request.user)['can_view_contributions']
    try:
        cv_available = bool(target.cv) and target.cv.storage.exists(target.cv.name)
    except OSError:
        cv_available = False
    version = directory_version()
    choices = list(ChoixOrganisationExpert.objects.filter(
        version=version, expert=target,
    ).select_related('sc', 'groupe')[:1])
    today = timezone.localdate()
    historical = (
        target.governance_affectations
        .filter(Q(effective_from__isnull=True) | Q(effective_from__lte=today))
        .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=today))
        .select_related('ctm', 'wg')
    )
    context = {
        'target': target, 'can_view_contributions': can_view, 'cv_available': cv_available,
        'structure': directory_structure(target), 'referential': version,
        'assignment': describe_affectation(list(directory_assignments(version, [target.pk])), choices),
        'historical_assignments': list(historical),
    }
    if can_view:
        sessions = ActivitySession.objects.filter(user=target.user).aggregate(
            seconds=Sum('active_seconds'), count=Count('pk'))
        seconds = sessions['seconds'] or 0
        context.update({
            'time_display': f'{seconds // 3600} h {(seconds % 3600) // 60:02d} min {seconds % 60:02d} s',
            'session_count': sessions['count'],
            'editions': NormeVersion.all_objects.filter(version_author=target.user)
                .select_related('norme').order_by('-created_at', '-pk'),
            'tasks': Tache.objects.filter(assigned_to=target).select_related('norme').order_by('due_date', 'pk'),
        })
    log_sensitive_access(request, target, purpose='Consultation de la fiche expert depuis la CTC')
    return render(request, 'ctc/app/components/expert_detail.html', context)


@login_required(login_url='/se-connecter/')
@never_cache
def expert_cv(request, pk):
    target = _target(request, pk)
    if not target.cv:
        raise Http404('Aucun CV enregistré.')
    try:
        stream = target.cv.open('rb')
    except (FileNotFoundError, OSError):
        raise Http404('Le fichier CV est introuvable.')
    log_sensitive_access(request, target, purpose='Consultation du CV depuis la CTC')
    filename = PurePath(target.cv.name).name
    pdf = filename.lower().endswith('.pdf')
    response = FileResponse(stream, as_attachment=not pdf, filename=filename,
                            content_type='application/pdf' if pdf else 'application/octet-stream')
    response['X-Content-Type-Options'] = 'nosniff'
    return response


def _duration(seconds):
    seconds = max(0, int(seconds or 0))
    return f'{seconds // 3600} h {(seconds % 3600) // 60:02d} min'


@login_required(login_url='/se-connecter/')
@never_cache
def st_post_detail(request, number):
    """Fiche synthétique d'un poste ST v3 et de son titulaire rattaché."""
    if number not in range(1, 20):
        raise Http404('Poste inconnu.')
    viewer = Expert.objects.filter(user=request.user, user__is_active=True).select_related('structure').first()
    from web.ctc_views import get_ctc_context
    context = get_ctc_context(viewer) if viewer else None
    if not context:
        raise PermissionDenied('Accès réservé aux membres du Secrétariat technique.')

    number, pole, title, role, nominated_name, origin, head = POSTS[number - 1]
    code = f'ST-V3-{number:02}'
    mandate = (
        MandatOrganisation.objects.filter(
            poste__code=code, status='ACTIVE', capacity='ORGANISATION',
        ).select_related('expert__user', 'expert__structure', 'expert__ctm', 'poste').first()
    )
    post = mandate.poste if mandate else PosteOrganisation.objects.filter(code=code).select_related('organe').first()
    target = mandate.expert if mandate else None

    role_label = 'Membre'
    if head:
        role_label = 'Co-chef de pôle' if number in (13, 14) else 'Chef de pôle'

    data = {
        'number': number,
        'code': code,
        'title': post.title if post else title,
        'pole': POLES.get(pole, pole),
        'pole_code': pole,
        'role': role_label,
        'nominated_name': nominated_name,
        'origin': origin,
        'head': head,
        'target': target,
        'mandate': mandate,
        'post': post,
    }

    if target:
        tasks = list(
            Tache.objects.filter(assigned_to=target).select_related('norme')
            .order_by('due_date', 'pk')
        )
        statuses = Counter(task.status for task in tasks)
        today = timezone.localdate()
        total_weight = sum(task.weight or 0 for task in tasks)
        weighted_progress = (
            round(sum((task.weight or 0) * (task.progress or 0) for task in tasks) / total_weight)
            if total_weight else 0
        )
        sessions = ActivitySession.objects.filter(user=target.user).aggregate(
            seconds=Sum('active_seconds'), count=Count('pk'),
        )
        try:
            cv_available = bool(target.cv) and target.cv.storage.exists(target.cv.name)
        except OSError:
            cv_available = False
        data.update({
            'tasks': tasks[:8],
            'task_total': len(tasks),
            'task_completed': statuses.get('COMPLETED', 0),
            'task_open': len(tasks) - statuses.get('COMPLETED', 0),
            'task_overdue': sum(
                1 for task in tasks
                if task.due_date and task.due_date < today and task.status != 'COMPLETED'
            ),
            'weight_total': total_weight,
            'average_weight': round(total_weight / len(tasks), 1) if tasks else 0,
            'weighted_progress': weighted_progress,
            'active_display': _duration(sessions['seconds']),
            'session_count': sessions['count'] or 0,
            'presence_count': target.presence_count or 0,
            'report_count': STReport.objects.filter(owner=target.user).count(),
            'ged_file_count': STGEDFile.objects.filter(author=target.user).count(),
            'edition_count': NormeVersion.all_objects.filter(version_author=target.user).count(),
            'memberships': list(
                CTCMembership.objects.filter(expert=target).select_related('ctc').order_by('ctc__name')
            ),
            'cv_available': cv_available,
        })
        log_sensitive_access(
            request, target, purpose=f'Consultation de la fiche du poste {code}',
        )

    return render(request, 'ctc/app/components/st_matrix_detail.html', data)
