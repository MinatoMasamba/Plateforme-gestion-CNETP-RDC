"""Droits et jetons des conférences ; aucune habilitation déduite d'une SC."""
import json
from datetime import timedelta
from types import SimpleNamespace

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from apps.experts.models import Expert
from apps.meetings.models import ConferenceAccess, ReunionParticipant
from .joining import join_availability
from .livekit import LiveKitNotConfigured, ensure_room_name, is_configured


def access_for(conference, user):
    from apps.governance.temporary_sc import ensure_operational
    ensure_operational(conference.reunion.ctm or (conference.reunion.wg.ctm if conference.reunion.wg_id else None))
    if not user.is_authenticated or not user.is_active:
        raise PermissionDenied('Une connexion active est nécessaire.')
    access = conference.accesses.select_related('user').filter(user=user, revoque=False).first()
    if access is None:
        raise PermissionDenied('Une invitation explicite à cette conférence est nécessaire.')
    return access


def availability(conference, access):
    participant = ReunionParticipant.objects.filter(reunion=conference.reunion, expert__user=access.user).first()
    meeting = conference.reunion
    # Une ouverture explicite avance l'accès sans modifier la date programmée.
    if meeting.status == 'IN_PROGRESS' and meeting.ouverture_salle:
        meeting = SimpleNamespace(date=min(meeting.date, meeting.ouverture_salle), mode=meeting.mode,
            status=meeting.status, cloture_salle=meeting.cloture_salle, ctm=meeting.ctm, wg=meeting.wg, wg_id=meeting.wg_id)
    return join_availability(meeting, participant or SimpleNamespace(exclu_jusqua=None))


def token_for(conference, access, source=None):
    if access.revoque or access.admission != 'ADMITTED' or not access.user.is_active:
        raise PermissionDenied('Votre admission est nécessaire pour rejoindre la conférence.')
    state = availability(conference, access)
    if not state['can_join']:
        raise PermissionDenied(state['reason'])
    if not is_configured():
        raise LiveKitNotConfigured('Le service vidéo n’est pas configuré sur ce serveur.')
    from livekit import api
    observer = access.role == 'OBSERVER'
    moderator = access.role == 'MODERATOR'
    if source and (not moderator or source.owner_id != access.user_id or not source.active or source.expires_at <= timezone.now()):
        raise PermissionDenied('Cette source caméra n’est pas autorisée.')
    identity = source.identity if source else access.identity
    name = source.label if source else (access.user.get_full_name() or access.user.username)
    publish_sources = ['camera'] if source else ([] if observer else ['camera', 'microphone'])
    if not source and not observer and (moderator or access.partage_autorise):
        publish_sources += ['screen_share', 'screen_share_audio']
    ttl = min(300, int(getattr(settings, 'LIVEKIT_TOKEN_TTL_SECONDS', 300)))
    if source:
        ttl = min(ttl, max(1, int((source.expires_at - timezone.now()).total_seconds())))
    token = api.AccessToken(settings.LIVEKIT_API_KEY, settings.LIVEKIT_API_SECRET)
    token.with_identity(identity).with_name(name).with_ttl(timedelta(seconds=ttl))
    token.with_metadata(json.dumps({'conference_role': 'SOURCE' if source else access.role}))
    token.with_grants(api.VideoGrants(room_join=True, room=ensure_room_name(conference.reunion),
        can_publish=bool(publish_sources), can_subscribe=True, can_publish_data=False,
        can_publish_sources=publish_sources))
    return {'url': settings.LIVEKIT_URL, 'token': token.to_jwt(), 'identity': identity,
            'peut_parler': not observer and not source, 'peut_video': not observer,
            'can_share': not observer and not source and (moderator or access.partage_autorise),
            'room_name': conference.reunion.room_name, 'expires_in': ttl, 'role': access.role}


def sync_expert_invitation(conference, access):
    expert = Expert.objects.filter(user=access.user, status='ACTIVE').first()
    if expert and access.role != 'OBSERVER':
        ReunionParticipant.objects.get_or_create(reunion=conference.reunion, expert=expert,
            defaults={'peut_parler': True, 'peut_video': True, 'role': 'MEMBRE'})


def media_operation(operation, **kwargs):
    """Appels média côté serveur ; secrets absents des réponses navigateur."""
    from asgiref.sync import async_to_sync
    import asyncio
    from livekit import api

    async def execute():
        client = api.LiveKitAPI(url=getattr(settings, 'LIVEKIT_API_URL', '') or settings.LIVEKIT_URL,
                               api_key=settings.LIVEKIT_API_KEY, api_secret=settings.LIVEKIT_API_SECRET)
        try:
            if operation == 'close':
                try:
                    return await client.room.delete_room(api.DeleteRoomRequest(room=kwargs['room']))
                except api.TwirpError as exc:
                    if exc.code == 'not_found':
                        return None
                    raise
            if operation == 'record':
                return await client.egress.start_room_composite_egress(api.RoomCompositeEgressRequest(
                    room_name=kwargs['room'], layout='grid',
                    file_outputs=[api.EncodedFileOutput(filepath=kwargs['path'])]))
            if operation == 'stop_record':
                return await client.egress.stop_egress(api.StopEgressRequest(egress_id=kwargs['id']))
        finally:
            await client.aclose()

    async def bounded():
        return await asyncio.wait_for(execute(), timeout=12)
    return async_to_sync(bounded)()
