"""Création des conférences inter-SC depuis la console existante."""
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from apps.experts.models import Expert
from apps.meetings.conference_forms import ConferenceForm
from apps.meetings.models import Conference, ConferenceAccess, Reunion
from apps.meetings.services.livekit import ensure_room_name
from apps.meetings.services.participants import add_participant
from .console_audit import record_admin_action
from .console_permissions import console_required


@console_required
@require_http_methods(['GET', 'POST'])
def conferences(request):
    if not request.user.has_perm('meetings.view_reunion'):
        raise PermissionDenied
    can_create = request.user.has_perm('meetings.add_reunion') and request.user.has_perm('meetings.add_conference')
    if request.method == 'POST' and not can_create:
        raise PermissionDenied
    form = ConferenceForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        with transaction.atomic():
            expert = Expert.objects.filter(user=request.user, status='ACTIVE').first()
            meeting = Reunion.objects.create(
                type='ASSEMBLEE', mode='SALLE', titre=data['titre'], description=data['description'],
                date=data['date'], ordre_jour=data['ordre_jour'], document_links=data['documents'],
                organisateur=expert, enregistrement_actif=False, consentement_enregistrement=data['captation'], created_by=request.user,
            )
            ensure_room_name(meeting)
            conference = Conference.objects.create(reunion=meeting, salle_attente=data['salle_attente'], created_by=request.user)
            roles = {request.user.pk: (request.user, 'MODERATOR')}
            for field, role in (('experts', 'EXPERT'), ('observateurs', 'OBSERVER'), ('moderateurs', 'MODERATOR')):
                for user in data[field]:
                    if user.pk != request.user.pk:
                        roles[user.pk] = (user, role)
            for user, role in roles.values():
                ConferenceAccess.objects.create(conference=conference, user=user, role=role,
                    admission='ADMITTED' if role == 'MODERATOR' else 'INVITED',
                    partage_autorise=role == 'MODERATOR', created_by=request.user)
                active_expert = Expert.objects.filter(user=user, status='ACTIVE').first()
                if active_expert and role != 'OBSERVER':
                    add_participant(meeting, active_expert, role='SECRETAIRE' if role == 'MODERATOR' else 'MEMBRE', peut_parler=True, peut_video=True)
            from apps.meetings.services.conference_documents import save_document, document_storage
            saved = []
            try:
                for upload in data['fichiers']:
                    saved.append(save_document(upload))
                meeting.document_links = [*data['documents'], *saved]
                meeting.save(update_fields=['document_links', 'updated_at'])
                record_admin_action(request, 'CREATE', meeting, message='Création inter-SC avec invitations explicites.')
            except Exception:
                for item in saved:
                    document_storage().delete(item['storage_name'])
                raise
        return redirect('web:conference_room', pk=meeting.pk)
    return render(request, 'dashboard/console/conferences.html', {
        'page_title': 'Conférences inter-SC', 'form': form, 'can_create': can_create,
        'scope_data': form.scope_data() if can_create else {},
        'conferences': Conference.objects.select_related('reunion').order_by('-reunion__date')[:100],
    })
