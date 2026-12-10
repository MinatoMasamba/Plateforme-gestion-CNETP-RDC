"""Pages publiques de consultation et salle de réunion LiveKit."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from urllib.parse import urlsplit

from apps.experts.models import Expert
from apps.meetings.models import Reunion, ReunionParticipant
from apps.meetings.services.joining import join_availability
from apps.meetings.services.lifecycle import autoclose_overdue_room_meetings


def _current_expert(request):
    return Expert.objects.select_related('structure', 'user').filter(user=request.user).first()


def _join_availability(reunion, participant):
    availability = join_availability(reunion, participant)
    return availability['can_join'], availability['reason']


@login_required(login_url='/se-connecter/')
def meeting_list(request):
    """Lister les réunions auxquelles l'expert est convié."""
    autoclose_overdue_room_meetings()
    expert = _current_expert(request)
    if expert is None:
        messages.error(request, "Seuls les experts invités peuvent consulter les réunions.")
        return redirect('web:app')

    meetings = (
        Reunion.objects.filter(Q(participants__expert=expert) | Q(organisateur=expert))
        .select_related('ctm', 'wg', 'organisateur__user').distinct().order_by('-date')
    )
    # Une réunion immédiate passe de quelques secondes dans le passé dès sa
    # création ; son état, et non l'horloge seule, la maintient dans la file active.
    upcoming = [meeting for meeting in meetings if meeting.status in ('PLANNED', 'IN_PROGRESS')]
    past = [meeting for meeting in meetings if meeting.status not in ('PLANNED', 'IN_PROGRESS')]

    return render(request, 'reunions/list.html', {
        'expert': expert,
        'upcoming': upcoming,
        'past': past,
    })


@login_required(login_url='/se-connecter/')
def meeting_details(request, pk):
    """Afficher le détail d'une réunion aux invités et à l'organisateur."""
    autoclose_overdue_room_meetings(reunion_ids=[pk])
    expert = _current_expert(request)
    if expert is None:
        messages.error(request, "Seuls les experts invités peuvent consulter les réunions.")
        return redirect('web:app')

    reunion = get_object_or_404(
        Reunion.objects.select_related('ctm', 'wg', 'organisateur__user', 'organisateur__structure'),
        pk=pk,
    )
    participant = (
        ReunionParticipant.objects
        .filter(reunion=reunion, expert=expert)
        .first()
    )
    is_organizer = reunion.organisateur_id == expert.pk
    if participant is None and not is_organizer:
        messages.error(request, "Vous n'êtes pas invité à cette réunion.")
        return redirect('web:app')

    participants = (
        reunion.participants
        .select_related('expert__user', 'expert__structure')
        .order_by('role', 'expert__user__last_name', 'expert__user__first_name')
    )
    presences = {
        p.expert_id: p for p in reunion.presences.select_related('expert__user')
    }
    participants_info = []
    for invitation in participants:
        presence = presences.get(invitation.expert_id)
        full_name = invitation.expert.user.get_full_name() or invitation.expert.user.email
        initials = ''.join(part[0] for part in full_name.split()[:2]).upper() or 'EX'
        participants_info.append({
            'name': full_name,
            'initials': initials,
            'structure': invitation.expert.structure.name if invitation.expert.structure else '',
            'acronym': invitation.expert.structure.acronym if invitation.expert.structure else '',
            'role': invitation.get_role_display(),
            'peut_parler': invitation.peut_parler,
            'peut_video': invitation.peut_video,
            'presence_code': presence.status if presence else None,
            'presence': presence.get_status_display() if presence else None,
        })

    documents = []
    for document in reunion.document_links or []:
        if isinstance(document, dict):
            title = document.get('title') or document.get('name') or 'Document'
            url = document.get('url') or document.get('link') or ''
        else:
            title, url = str(document), str(document)
        if not isinstance(url, str):
            continue
        try:
            safe_url = urlsplit(url).scheme in ('https', 'http') or (url.startswith('/') and not url.startswith('//'))
        except ValueError:
            safe_url = False
        if url and safe_url:
            documents.append({'title': title, 'url': url})

    now = timezone.now()
    salle_active = (
        reunion.mode == 'SALLE'
        and reunion.status in ('PLANNED', 'IN_PROGRESS')
        and (reunion.cloture_salle is None or now <= reunion.cloture_salle)
    )
    peut_rejoindre, join_unavailable_reason = _join_availability(reunion, participant)
    from api.v1.permissions import IsReunionManager
    can_manage = IsReunionManager().has_object_permission(request, None, reunion)

    return render(request, 'reunions/details.html', {
        'reunion': reunion,
        'expert': expert,
        'participant': participant,
        'participants': participants,
        'participants_info': participants_info,
        'documents': documents,
        'presences': presences,
        'salle_active': salle_active,
        'peut_rejoindre': peut_rejoindre,
        'join_unavailable_reason': join_unavailable_reason,
        'can_manage': can_manage,
        'just_created': request.GET.get('created') == '1' and is_organizer,
        'return_to_ctc': request.GET.get('retour') == 'ctc',
    })


@login_required(login_url='/se-connecter/')
def salle_reunion(request, pk):
    """Afficher la salle uniquement aux invités de la réunion."""
    autoclose_overdue_room_meetings(reunion_ids=[pk])
    from apps.meetings.models import Conference
    if Conference.objects.filter(reunion_id=pk).exists():
        from .conference_views import room
        return room(request, pk)
    expert = _current_expert(request)
    if expert is None:
        messages.error(request, "Seuls les experts invités peuvent rejoindre une salle.")
        return redirect('web:app')

    reunion = get_object_or_404(
        Reunion.objects.select_related('ctm', 'wg', 'organisateur__user'), pk=pk,
    )
    participant = ReunionParticipant.objects.filter(
        reunion=reunion, expert=expert,
    ).first()
    if participant is None:
        messages.error(request, "Vous n'êtes pas invité à cette réunion.")
        return redirect('web:app')

    can_join, reason = _join_availability(reunion, participant)
    if not can_join:
        messages.info(request, reason or 'Cette réunion ne propose pas de salle sur la plateforme.')
        return redirect('web:meeting_details', pk=reunion.pk)

    from api.v1.permissions import IsReunionManager
    return render(request, 'reunions/salle.html', {
        'reunion': reunion,
        'participant': participant,
        'can_manage': IsReunionManager().has_object_permission(request, None, reunion),
    })
