"""Bibliothèque personnelle des activités et interventions d'un expert."""
from collections import OrderedDict
from datetime import datetime, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q, Sum
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST

from apps.core.models import AuditLog
from apps.experts.models import Expert
from apps.governance.models import (
    ActivitySession,
    Affectation,
    CTCMembership,
    PilotageMembreship,
    Tache,
)
from apps.messaging.models import Message
from apps.norms.models import Norme, NormeComment, NormeVersion, NormeVote

from web.views import App

DELETABLE_STATUSES = {'DRAFT', 'INTERNAL_REVIEW'}


def _period_starts():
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


def _presence_seconds(user, start):
    return (
        ActivitySession.objects
        .filter(user=user, last_seen_at__gte=start)
        .aggregate(total=Sum('active_seconds'))['total']
        or 0
    )


def _can_delete_norm(norme, user):
    """Suppression limitée aux brouillons précoces créés par l'expert."""
    return (
        norme.created_by_id == user.pk
        and norme.status in DELETABLE_STATUSES
        and not norme.is_public
        and not norme.adoption_date
        and not norme.homologation_date
        and not norme.publication_date
    )


def _library_rows(expert):
    """Regroupe normes créées et interventions autour de chaque norme."""
    entries = OrderedDict()

    def entry(norme, when=None):
        row = entries.setdefault(norme.pk, {
            'norme': norme,
            'created': norme.created_by_id == expert.user_id,
            'editions': [],
            'votes': [],
            'comments': [],
            'notes': [],
            'last_at': None,
        })
        if when and (row['last_at'] is None or when > row['last_at']):
            row['last_at'] = when
        return row

    created_norms = (
        Norme.all_objects
        .filter(created_by_id=expert.user_id)
        .select_related('ctm', 'wg')
        .order_by('-created_at')
    )
    for norme in created_norms:
        entry(norme, norme.created_at)

    versions = (
        NormeVersion.all_objects
        .filter(version_author_id=expert.user_id)
        .select_related('norme', 'norme__ctm', 'norme__wg')
        .order_by('-created_at')
    )
    for version in versions:
        entry(version.norme, version.created_at)['editions'].append(version)

    votes = (
        NormeVote.objects
        .filter(voter=expert)
        .select_related('norme', 'norme__ctm', 'norme__wg')
        .order_by('-vote_date')
    )
    for vote in votes:
        entry(vote.norme, vote.vote_date)['votes'].append(vote)

    comments = (
        NormeComment.objects
        .filter(author=expert)
        .select_related('norme', 'norme__ctm', 'norme__wg')
        .order_by('-created_at')
    )
    for comment in comments:
        entry(comment.norme, comment.created_at)['comments'].append(comment)

    notes = (
        Message.objects
        .filter(
            sender_id=expert.user_id,
            is_technical_note=True,
            source_document__isnull=False,
        )
        .select_related('source_document')
        .order_by('-timestamp')
    )
    for note in notes:
        entry(note.source_document, note.timestamp)['notes'].append(note)

    rows = list(entries.values())
    for row in rows:
        row['can_delete_norm'] = _can_delete_norm(row['norme'], expert.user)
        row['intervention_count'] = (
            len(row['editions']) + len(row['votes'])
            + len(row['comments']) + len(row['notes'])
        )
    rows.sort(
        key=lambda row: row['last_at'] or row['norme'].created_at,
        reverse=True,
    )
    return rows, {
        'creations': created_norms.count(),
        'editions': versions.count(),
        'votes': votes.count(),
        'comments': comments.count(),
        'notes': notes.count(),
    }


@method_decorator(login_required(login_url='/se-connecter/'), name='dispatch')
class ExpertActivityLibraryView(App):
    """Bibliothèque personnelle : normes créées et interventions de l'expert."""

    template_name = 'expert/activity_library.html'

    def get_context_data(self, request, expert):
        context = super().get_context_data(request, expert)
        rows, counts = _library_rows(expert)
        start_today, start_week, start_month = _period_starts()
        sessions = ActivitySession.objects.filter(user=request.user)
        last_session = sessions.order_by('-last_seen_at').first()
        affectations = (
            Affectation.objects
            .filter(expert=expert)
            .select_related('ctm', 'wg')
            .order_by('ctm__name', 'wg__name')
        )
        context.update({
            'initial_module': 'activities',
            'expert': expert,
            'profile_user': request.user,
            'rows': rows,
            'counts': counts,
            'presence_today_minutes': round(_presence_seconds(request.user, start_today) / 60),
            'presence_week_minutes': round(_presence_seconds(request.user, start_week) / 60),
            'presence_month_minutes': round(_presence_seconds(request.user, start_month) / 60),
            'session_count': sessions.count(),
            'last_session': last_session,
            'affectations': affectations,
            'ctc_memberships': CTCMembership.objects.filter(expert=expert).select_related('ctc'),
            'pilotage_memberships': PilotageMembreship.objects.filter(expert=expert).select_related('comite'),
            'tasks': (
                Tache.objects
                .filter(Q(assigned_to=expert) | Q(backup_assignee=expert))
                .select_related('norme')
                .order_by('-updated_at')[:12]
            ),
            'vote_choices': NormeVote.VOTE_CHOICES,
            'profile_badges': [
                badge for badge in (
                    expert.get_status_display(),
                    'Expert' if request.user.is_expert else None,
                    'CTC' if request.user.is_ctc_staff else None,
                ) if badge
            ],
        })
        return context


def _expert_or_denied(request):
    expert = Expert.objects.filter(user=request.user).first()
    if not expert:
        raise PermissionDenied("Profil expert introuvable.")
    return expert


def _back():
    return redirect('web:expert_activity_library')


@login_required(login_url='/se-connecter/')
@require_POST
@csrf_protect
def comment_update(request, pk):
    expert = _expert_or_denied(request)
    comment = get_object_or_404(NormeComment, pk=pk)
    from apps.governance.temporary_sc import ensure_operational
    ensure_operational(comment.norme.ctm)
    if comment.author_id != expert.pk:
        raise PermissionDenied("Cette intervention ne vous appartient pas.")
    body = request.POST.get('body', '').strip()
    if not body:
        messages.error(request, "Le commentaire ne peut pas être vide.")
    else:
        comment.body = body
        comment.updated_by = request.user
        comment.save(update_fields=['body', 'updated_by', 'updated_at'])
        messages.success(request, "Votre commentaire a été mis à jour.")
    return _back()


@login_required(login_url='/se-connecter/')
@require_POST
@csrf_protect
def comment_delete(request, pk):
    expert = _expert_or_denied(request)
    comment = get_object_or_404(NormeComment, pk=pk)
    from apps.governance.temporary_sc import ensure_operational
    ensure_operational(comment.norme.ctm)
    if comment.author_id != expert.pk:
        raise PermissionDenied("Cette intervention ne vous appartient pas.")
    comment.delete()
    messages.success(request, "Votre commentaire a été supprimé.")
    return _back()


@login_required(login_url='/se-connecter/')
@require_POST
@csrf_protect
def vote_update(request, pk):
    expert = _expert_or_denied(request)
    vote = get_object_or_404(NormeVote, pk=pk)
    from apps.governance.temporary_sc import ensure_operational
    ensure_operational(vote.norme.ctm)
    if vote.voter_id != expert.pk:
        raise PermissionDenied("Ce vote ne vous appartient pas.")
    choice = request.POST.get('vote', '')
    if choice not in dict(NormeVote.VOTE_CHOICES):
        messages.error(request, "Le choix de vote est invalide.")
    else:
        vote.vote = choice
        vote.justification = request.POST.get('justification', '').strip()
        vote.updated_by = request.user
        vote.save(update_fields=['vote', 'justification', 'updated_by', 'vote_date'])
        messages.success(request, "Votre vote a été mis à jour.")
    return _back()


@login_required(login_url='/se-connecter/')
@require_POST
@csrf_protect
def vote_delete(request, pk):
    expert = _expert_or_denied(request)
    vote = get_object_or_404(NormeVote, pk=pk)
    from apps.governance.temporary_sc import ensure_operational
    ensure_operational(vote.norme.ctm)
    if vote.voter_id != expert.pk:
        raise PermissionDenied("Ce vote ne vous appartient pas.")
    vote.delete()
    messages.success(request, "Votre vote a été supprimé.")
    return _back()


@login_required(login_url='/se-connecter/')
@require_POST
@csrf_protect
def note_update(request, pk):
    note = get_object_or_404(Message, pk=pk)
    from apps.governance.temporary_sc import ensure_operational
    if note.source_document_id:
        ensure_operational(note.source_document.ctm)
    if note.sender_id != request.user.pk or not note.is_technical_note:
        raise PermissionDenied("Cette note technique ne vous appartient pas.")
    content = request.POST.get('content', '').strip()
    if not content:
        messages.error(request, "La note technique ne peut pas être vide.")
    else:
        note.content = content
        note.save(update_fields=['content', 'updated_at'])
        messages.success(request, "Votre note technique a été mise à jour.")
    return _back()


@login_required(login_url='/se-connecter/')
@require_POST
@csrf_protect
def note_delete(request, pk):
    note = get_object_or_404(Message, pk=pk)
    from apps.governance.temporary_sc import ensure_operational
    if note.source_document_id:
        ensure_operational(note.source_document.ctm)
    if note.sender_id != request.user.pk or not note.is_technical_note:
        raise PermissionDenied("Cette note technique ne vous appartient pas.")
    note.delete()
    messages.success(request, "Votre note technique a été supprimée.")
    return _back()


@login_required(login_url='/se-connecter/')
@require_POST
@csrf_protect
def norm_delete(request, pk):
    norme = get_object_or_404(Norme.all_objects, pk=pk)
    from apps.governance.temporary_sc import ensure_operational
    ensure_operational(norme.ctm)
    if norme.created_by_id != request.user.pk:
        raise PermissionDenied("Vous ne pouvez supprimer que les normes que vous avez créées.")
    if not _can_delete_norm(norme, request.user):
        messages.error(
            request,
            "Cette norme ne peut plus être supprimée : elle est publiée, adoptée ou engagée dans le circuit.",
        )
        return _back()
    object_repr = str(norme)[:200]
    try:
        with transaction.atomic():
            AuditLog.objects.create(
                user=request.user,
                action='DELETE',
                content_type='norms.Norme',
                object_id=norme.pk,
                object_repr=object_repr,
                changes={},
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:2000],
            )
            norme.delete()
    except ProtectedError:
        messages.error(
            request,
            "Cette norme est reliée à des données protégées et ne peut pas être supprimée.",
        )
    else:
        messages.success(request, f"La norme {object_repr} a été supprimée.")
    return _back()
