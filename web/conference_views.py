"""Centre, préparation, admission et régie des conférences inter-SC."""
import json
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import FileResponse, Http404, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import never_cache

from apps.meetings.models import Conference, ConferenceAccess, ConferenceMessage, ConferenceSource, Enregistrement
from apps.meetings.services.conferences import access_for, availability, token_for
from apps.meetings.services.livekit import LiveKitNotConfigured


def _conference(pk):
    return get_object_or_404(Conference.objects.select_related('reunion'), reunion_id=pk)


def _documents(meeting):
    from urllib.parse import urlsplit
    result = []
    for item in meeting.document_links or []:
        if not isinstance(item, dict):
            continue
        if item.get('storage_name') and item.get('id'):
            result.append({'title': str(item.get('title') or 'Document'),
                'url': reverse('web:conference_document', args=[meeting.pk, item['id']])})
            continue
        url = item.get('url', '')
        if not isinstance(url, str):
            continue
        try:
            allowed = urlsplit(url).scheme in ('http', 'https') or (url.startswith('/') and not url.startswith('//'))
        except ValueError:
            allowed = False
        if allowed:
            result.append({'title': str(item.get('title') or 'Document'), 'url': url})
    return result


@login_required(login_url='web:user_login')
@require_http_methods(['GET'])
@never_cache
def document(request, pk, document_id):
    from pathlib import Path
    from apps.meetings.services.conference_documents import document_storage
    conference = _conference(pk)
    access = access_for(conference, request.user)
    if access.role == 'OBSERVER':
        raise PermissionDenied
    item = next((d for d in conference.reunion.document_links or []
                 if isinstance(d, dict) and d.get('id') == str(document_id) and d.get('storage_name')), None)
    if not item:
        raise Http404
    storage = document_storage()
    try:
        path = Path(storage.path(item['storage_name'])).resolve()
        if not path.is_relative_to(Path(storage.location).resolve()) or not path.is_file():
            raise Http404
        response = FileResponse(path.open('rb'), as_attachment=True, filename=item.get('title') or 'Document')
    except (ValueError, OSError):
        raise Http404
    response['X-Content-Type-Options'] = 'nosniff'
    return response


@login_required(login_url='web:user_login')
@require_http_methods(['GET'])
def centre(request):
    conferences = Conference.objects.filter(accesses__user=request.user, accesses__revoque=False).select_related('reunion').order_by('-reunion__date')
    tab = request.GET.get('onglet', 'direct')
    if tab not in ('direct', 'avenir', 'archives', 'enregistrements', 'documents', 'participants'):
        tab = 'direct'
    if tab == 'direct':
        conferences = conferences.filter(reunion__status='IN_PROGRESS')
    elif tab == 'avenir':
        conferences = conferences.filter(reunion__status='PLANNED')
    elif tab == 'archives':
        conferences = conferences.filter(reunion__status__in=['COMPLETED', 'CANCELLED'])
    elif tab == 'enregistrements':
        conferences = conferences.filter(reunion__enregistrements__statut='TERMINE').distinct()
    if tab in ('documents', 'enregistrements', 'participants', 'archives'):
        conferences = conferences.filter(accesses__user=request.user, accesses__role__in=['MODERATOR', 'EXPERT']).distinct()
    entries = [{'conference': c, 'documents': _documents(c.reunion),
                'recordings': c.reunion.enregistrements.filter(statut='TERMINE'),
                'invited': c.accesses.filter(revoque=False).count(),
                'connections': c.connections.exclude(identity__startswith='camera-').values('identity').distinct().count()}
               for c in conferences[:100]]
    return render(request, 'reunions/conferences.html', {'entries': entries, 'tab': tab,
        'tabs': [('direct', 'En direct'), ('avenir', 'À venir'), ('archives', 'Archives'),
                 ('enregistrements', 'Enregistrements'), ('documents', 'Documents'), ('participants', 'Participants')]})


@login_required(login_url='web:user_login')
@require_http_methods(['GET'])
@never_cache
def recording(request, pk, recording_id):
    from pathlib import Path
    conference = _conference(pk)
    access = access_for(conference, request.user)
    if access.role == 'OBSERVER':
        raise PermissionDenied
    row = get_object_or_404(Enregistrement, pk=recording_id, reunion=conference.reunion, statut='TERMINE')
    root = getattr(settings, 'LIVEKIT_EGRESS_OUTPUT_DIR', '')
    if not root:
        raise Http404('Le stockage privé des captations n’est pas configuré.')
    base = Path(root).resolve()
    path = Path(row.fichier).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        raise Http404('Cette captation n’est pas disponible dans le stockage privé.')
    response = FileResponse(path.open('rb'), content_type='video/mp4')
    response['Content-Disposition'] = 'inline; filename="conference.mp4"'
    return response


@login_required(login_url='web:user_login')
@require_http_methods(['GET'])
@never_cache
def room(request, pk):
    conference = _conference(pk)
    access = access_for(conference, request.user)
    source = None
    source_id = request.GET.get('source')
    if source_id:
        try:
            source = get_object_or_404(ConferenceSource, pk=source_id, conference=conference, owner=request.user, active=True, expires_at__gt=timezone.now())
        except ValidationError:
            return HttpResponseBadRequest('Source inconnue.')
        if access.role != 'MODERATOR':
            raise PermissionDenied
    config = {'endpoint': reverse('web:conference_api', args=[pk]), 'source': str(source.pk) if source else '',
        'role': access.role, 'sourceLabel': source.label if source else '', 'identity': access.identity,
        'name': request.user.get_full_name() or request.user.username, 'date': conference.reunion.date.isoformat(),
        'title': conference.reunion.titre, 'recording': conference.reunion.enregistrements.filter(statut='EN_COURS').exists()}
    return render(request, 'reunions/conference_room.html', {'conference': conference, 'access': access,
        'config': config, 'documents': [] if access.role == 'OBSERVER' else _documents(conference.reunion), 'source': source})


def _status(conference, access):
    moderator = access.role == 'MODERATOR'
    payload = {'admission': access.admission, 'role': access.role, 'identity': access.identity,
               'availability': availability(conference, access), 'can_share': access.role != 'OBSERVER' and (moderator or access.partage_autorise),
               'opened_at': conference.reunion.ouverture_salle.isoformat() if conference.reunion.ouverture_salle else None,
               'status': conference.reunion.status, 'main_source': conference.source_principale,
               'main_track': conference.type_source, 'recording': conference.reunion.enregistrements.filter(statut='EN_COURS').exists()}
    payload['can_record'] = bool(moderator and access.user.has_perm('meetings.add_enregistrement')
        and getattr(settings, 'LIVEKIT_EGRESS_OUTPUT_DIR', '') and conference.reunion.consentement_enregistrement)
    if access.admission != 'ADMITTED':
        return payload
    rows = conference.accesses.filter(revoque=False, user__is_active=True).select_related('user')
    if not moderator:
        rows = rows.filter(admission='ADMITTED')
    payload['participants'] = [{'id': a.pk, 'name': a.user.get_full_name() or a.user.username,
        'identity': a.identity, 'role': a.role, 'state': a.admission,
        'hand': a.main_levee.isoformat() if a.main_levee else None}
        for a in rows if access.role != 'OBSERVER' or a.role != 'OBSERVER']
    if access.role != 'OBSERVER':
        payload['messages'] = list(reversed([{'id': m.pk, 'name': m.author.get_full_name() or m.author.username,
            'text': m.texte, 'at': m.created_at.isoformat()} for m in conference.messages.select_related('author').order_by('-pk')[:100]]))
    if moderator:
        payload['sources'] = [{'id': str(s.pk), 'label': s.label, 'identity': s.identity,
            'url': reverse('web:conference_room', args=[conference.reunion_id]) + '?source=' + str(s.pk)}
            for s in conference.sources.filter(active=True, owner=access.user, expires_at__gt=timezone.now())]
    return payload


@login_required(login_url='web:user_login')
@require_http_methods(['GET', 'POST'])
@never_cache
def api(request, pk):
    conference = _conference(pk)
    access = access_for(conference, request.user)
    if request.method == 'GET':
        return JsonResponse(_status(conference, access))
    try:
        data = json.loads(request.body or b'{}')
        if not isinstance(data, dict):
            raise ValueError
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'detail': 'Requête invalide.'}, status=400)
    action = data.get('action')
    if action == 'request_admission':
        state = availability(conference, access)
        if not state['can_join']:
            return JsonResponse({'detail': state['reason']}, status=403)
        if access.admission == 'REFUSED':
            raise PermissionDenied('Votre admission a été refusée.')
        if access.admission != 'ADMITTED':
            access.admission = 'ADMITTED' if access.role == 'MODERATOR' or not conference.salle_attente else 'WAITING'
            access.save(update_fields=['admission', 'updated_at'])
        return JsonResponse(_status(conference, access))
    if access.admission != 'ADMITTED':
        raise PermissionDenied('Admission requise.')
    if action == 'token':
        source = None
        if data.get('source'):
            try:
                source = get_object_or_404(ConferenceSource, pk=data['source'], conference=conference, owner=request.user)
            except (ValidationError, ValueError):
                return JsonResponse({'detail': 'Source inconnue.'}, status=400)
        try:
            return JsonResponse(token_for(conference, access, source))
        except LiveKitNotConfigured as exc:
            return JsonResponse({'detail': str(exc)}, status=503)
    if action in ('hand', 'message'):
        if access.role == 'OBSERVER':
            raise PermissionDenied('Le mode observateur permet uniquement le suivi.')
        if not availability(conference, access)['can_join']:
            raise PermissionDenied('La conférence n’est pas ouverte.')
        if action == 'hand':
            access.main_levee = timezone.now() if data.get('raised') is True else None
            access.save(update_fields=['main_levee', 'updated_at'])
        else:
            texte = data.get('text', '')
            if not isinstance(texte, str) or not 1 <= len(texte.strip()) <= 2000:
                return JsonResponse({'detail': 'Écrivez un message de 1 à 2000 caractères.'}, status=400)
            ConferenceMessage.objects.create(conference=conference, author=request.user, texte=texte.strip(), created_by=request.user)
        return JsonResponse({'ok': True})
    if access.role != 'MODERATOR':
        raise PermissionDenied('Modération réservée aux comptes habilités.')
    with transaction.atomic():
        conference = Conference.objects.select_for_update().select_related('reunion').get(pk=conference.pk)
        if action in ('admit', 'refuse'):
            try:
                target_id = int(data.get('access'))
            except (TypeError, ValueError):
                return JsonResponse({'detail': 'Invitation invalide.'}, status=400)
            target = get_object_or_404(ConferenceAccess, pk=target_id, conference=conference, revoque=False, admission__in=['INVITED', 'WAITING', 'REFUSED'])
            if target.role == 'MODERATOR':
                raise PermissionDenied
            target.admission = 'ADMITTED' if action == 'admit' else 'REFUSED'
            target.save(update_fields=['admission', 'updated_at'])
        elif action == 'source':
            identity = str(data.get('identity', ''))
            allowed = {a.identity for a in conference.accesses.filter(revoque=False, admission='ADMITTED')}
            allowed.update(s.identity for s in conference.sources.filter(active=True, expires_at__gt=timezone.now()))
            if identity not in allowed or data.get('kind') not in ('camera', 'screen'):
                return JsonResponse({'detail': 'Source non autorisée.'}, status=400)
            conference.source_principale = identity
            conference.type_source = data['kind']
            conference.save(update_fields=['source_principale', 'type_source', 'updated_at'])
        elif action == 'create_source':
            label = str(data.get('label', '')).strip()[:80]
            if not label:
                return JsonResponse({'detail': 'Nommez la caméra.'}, status=400)
            source = ConferenceSource.objects.create(conference=conference, owner=request.user, label=label,
                expires_at=timezone.now() + timedelta(hours=8), created_by=request.user)
            return JsonResponse({'url': reverse('web:conference_room', args=[pk]) + '?source=' + str(source.pk), 'label': source.label})
        elif action in ('open', 'close'):
            meeting = conference.reunion
            if action == 'open':
                if meeting.status == 'CANCELLED':
                    raise PermissionDenied('Cette conférence est annulée.')
                meeting.status = 'IN_PROGRESS'
                meeting.ouverture_salle = meeting.ouverture_salle or timezone.now()
                meeting.cloture_salle = None
            else:
                from apps.meetings.services.conferences import media_operation
                from apps.meetings.services.livekit import is_configured
                if is_configured() and meeting.room_name:
                    try:
                        media_operation('close', room=meeting.room_name)
                    except Exception:
                        return JsonResponse({'detail': 'Le serveur vidéo ne confirme pas la fermeture. Réessayez.'}, status=503)
                meeting.status = 'COMPLETED'
                meeting.cloture_salle = timezone.now()
                from apps.meetings.services.presence import close_open_sessions
                close_open_sessions(meeting, at=meeting.cloture_salle)
                conference.connections.filter(left_at__isnull=True).update(left_at=meeting.cloture_salle)
            meeting.save(update_fields=['status', 'ouverture_salle', 'cloture_salle', 'updated_at'])
            from apps.dashboard.console_audit import record_admin_action
            record_admin_action(request, 'UPDATE', meeting, message=f'Conférence inter-SC : {action}.')
        elif action in ('record', 'stop_record'):
            if not _status(conference, access)['can_record']:
                raise PermissionDenied('Captation non autorisée ou sortie egress non configurée.')
            if not availability(conference, access)['can_join']:
                raise PermissionDenied('La conférence est fermée.')
            from pathlib import Path
            from apps.meetings.services.conferences import media_operation
            current = conference.reunion.enregistrements.filter(statut='EN_COURS').first()
            try:
                if action == 'record':
                    if current:
                        return JsonResponse({'detail': 'Une captation est déjà en cours.'}, status=409)
                    path = str(Path(settings.LIVEKIT_EGRESS_OUTPUT_DIR) / f'conference-{pk}-{timezone.now():%Y%m%d-%H%M%S}.mp4')
                    result = media_operation('record', room=conference.reunion.room_name, path=path)
                    Enregistrement.objects.create(reunion=conference.reunion, egress_id=result.egress_id,
                        fichier=path, debut=timezone.now(), statut='EN_COURS', created_by=request.user)
                elif current:
                    media_operation('stop_record', id=current.egress_id)
                    # Le webhook egress termine l'enregistrement ; ne pas inventer une fin réussie.
                else:
                    return JsonResponse({'detail': 'Aucune captation en cours.'}, status=409)
            except Exception:
                return JsonResponse({'detail': 'Le service d’enregistrement ne confirme pas cette opération.'}, status=503)
        else:
            return JsonResponse({'detail': 'Action inconnue.'}, status=400)
    return JsonResponse({'ok': True})
