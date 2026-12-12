"""Échéances et archives privées des missions / exercices du circuit historique."""
import hashlib
import json
import logging
import tempfile
import zipfile
from pathlib import Path

from django.conf import settings
from django.core import serializers
from django.core.files import File
from django.core.files.storage import FileSystemStorage
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.deconstruct import deconstructible


@deconstructible
class TemporarySCStorage(FileSystemStorage):
    def __init__(self):
        super().__init__(file_permissions_mode=0o600, directory_permissions_mode=0o700)

    @property
    def base_location(self):
        return str(getattr(settings, 'TEMPORARY_SC_ARCHIVE_ROOT', settings.BASE_DIR / '.temporary_sc_archives'))

    @property
    def location(self):
        return str(Path(self.base_location).resolve())

    def url(self, name):
        raise ValueError('Les archives des SC sont privées.')


def operational(sc, now=None):
    if sc is None or sc.scope_mode == 'PERMANENT':
        return True
    now = now or timezone.now()
    return not sc.closed_at and bool(sc.closes_at) and (not sc.opens_at or now >= sc.opens_at) and now < sc.closes_at


def operational_ctms(queryset):
    from django.db.models import Q
    now = timezone.now()
    return queryset.filter(Q(scope_mode='PERMANENT') | (
        Q(closed_at__isnull=True, closes_at__gt=now) &
        (Q(opens_at__isnull=True) | Q(opens_at__lte=now))))


@transaction.atomic
def close_and_archive(sc, now=None):
    from apps.core.models import AuditLog
    from apps.governance.models import CTM, WG, Affectation, TemporarySCArchive
    from apps.meetings.models import Reunion, ReunionParticipant, ReunionVote, Presence, ProcessusVerbaux
    from apps.messaging.models import Message
    from apps.norms.models import Norme, NormeVersion, NormeComment, NormeVote, NormeTechnicalNote, NormeAssistanceDraft, NormeImage

    now = now or timezone.now()
    sc = CTM.objects.select_for_update().get(pk=sc.pk)
    if sc.scope_mode == 'PERMANENT' or not sc.closes_at or sc.closes_at > now:
        return None
    existing = TemporarySCArchive.objects.filter(ctm=sc).first()
    if existing:
        return existing
    sc.closed_at = now
    sc.save(update_fields=['closed_at', 'updated_at'])
    AuditLog.objects.create(action='UPDATE', content_type='governance.CTM', object_id=sc.pk,
                            object_repr=str(sc), changes={'closure': 'Échéance atteinte', 'closed_at': now.isoformat()})
    norms = Norme.all_objects.filter(ctm=sc)
    meetings = Reunion.objects.filter(ctm=sc)
    from apps.meetings.services.livekit import is_configured
    from apps.meetings.services.conferences import media_operation
    for meeting in meetings.filter(status__in=['PLANNED', 'IN_PROGRESS']):
        if meeting.mode == 'SALLE' and meeting.room_name and is_configured():
            # En cas d’indisponibilité média, la transaction est reprise au passage
            # suivant ; l’échéance bloque déjà toute nouvelle opération métier.
            media_operation('close', room=meeting.room_name)
        meeting.cloture_salle = min(now, sc.closes_at)
        meeting.status = 'COMPLETED'
        meeting.save(update_fields=['cloture_salle', 'status', 'updated_at'])
        meeting.sessions.filter(left_at__isnull=True).update(left_at=meeting.cloture_salle)
    selections = [
        CTM.objects.filter(pk=sc.pk), WG.objects.filter(ctm=sc), Affectation.all_objects.filter(ctm=sc),
        norms, NormeVersion.all_objects.filter(norme__in=norms), NormeComment.objects.filter(norme__in=norms),
        NormeVote.objects.filter(norme__in=norms), NormeTechnicalNote.objects.filter(norme__in=norms),
        NormeAssistanceDraft.objects.filter(norme__in=norms), NormeImage.objects.filter(norme__in=norms),
        meetings, ReunionParticipant.objects.filter(reunion__in=meetings), ReunionVote.objects.filter(reunion__in=meetings),
        Presence.objects.filter(reunion__in=meetings), ProcessusVerbaux.objects.filter(reunion__in=meetings),
        Message.objects.filter(source_document__in=norms),
    ]
    # Inclure les pièces métier liées (codification, conférences, présence, tâches,
    # révisions...) sans exporter les comptes ni leurs secrets d’authentification.
    from django.apps import apps
    selected = {qs.model: set(qs.values_list('pk', flat=True)) for qs in selections}
    changed = True
    while changed:
        changed = False
        for model in apps.get_models():
            if model._meta.app_label not in ('norms', 'meetings', 'messaging', 'governance') or model in (CTM, TemporarySCArchive):
                continue
            links = Q(pk__in=[])
            for field in model._meta.fields:
                target = getattr(field.remote_field, 'model', None)
                if field.many_to_one or field.one_to_one:
                    if target in selected and selected[target]:
                        links |= Q(**{field.name + '__in': selected[target]})
            found = set(model._base_manager.filter(links).values_list('pk', flat=True))
            extra = found - selected.get(model, set())
            if extra:
                selected.setdefault(model, set()).update(extra)
                changed = True
    selections = [model._base_manager.filter(pk__in=ids) for model, ids in selected.items()]
    records, objects = [], []
    for qs in selections:
        rows = list(qs)
        objects.extend(rows)
        records.extend(json.loads(serializers.serialize('json', rows)))
    # Journal global conservé par référence : les identifiants et types évitent les collisions.
    audit_filter = Q(pk__in=[])
    for qs in selections:
        audit_filter |= Q(content_type__in=[qs.model.__name__, qs.model._meta.label], object_id__in=qs.values('pk'))
    logs = list(AuditLog.objects.filter(audit_filter).order_by('timestamp', 'pk'))
    records.extend(json.loads(serializers.serialize('json', logs)))
    from django.contrib.admin.models import LogEntry
    from django.contrib.contenttypes.models import ContentType
    admin_filter = Q(pk__in=[])
    for model, ids in selected.items():
        content_type = ContentType.objects.get_for_model(model)
        admin_filter |= Q(content_type=content_type, object_id__in=[str(pk) for pk in ids])
    records.extend(json.loads(serializers.serialize('json', LogEntry.objects.filter(admin_filter))))
    warnings, files = [], []
    from apps.core.models import User
    from apps.experts.models import Expert
    user_ids, expert_ids = set(), set()
    for obj in objects:
        for field in obj._meta.fields:
            target = getattr(field.remote_field, 'model', None)
            if target is User:
                user_ids.add(getattr(obj, field.attname))
            elif target is Expert:
                expert_ids.add(getattr(obj, field.attname))
    experts = list(Expert.objects.filter(pk__in=expert_ids).values('id', 'user_id'))
    user_ids.update(row['user_id'] for row in experts)
    identities = [{'id': user.pk, 'name': user.get_full_name() or user.username} for user in User.objects.filter(pk__in=user_ids)]
    manifest = {'schema': 1, 'ctm_id': sc.pk, 'mode': sc.scope_mode, 'closed_at': now.isoformat(), 'records': records,
                'identities': identities, 'experts': experts, 'files': files, 'warnings': warnings}
    with tempfile.TemporaryFile() as temp:
        with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            seen = set()

            def write_piece(storage, name, target, obj, field):
                try:
                    digest = hashlib.sha256()
                    with storage.open(name, 'rb') as source, archive.open(target, 'w') as dest:
                        while chunk := source.read(1024 * 1024):
                            digest.update(chunk)
                            dest.write(chunk)
                    files.append({'path': target, 'source': name, 'sha256': digest.hexdigest()})
                except (OSError, ValueError) as exc:
                    warnings.append({'model': obj._meta.label_lower, 'id': str(obj.pk), 'field': field, 'error': type(exc).__name__})

            for obj in objects:
                for field in obj._meta.fields:
                    from django.db.models import FileField
                    if not isinstance(field, FileField):
                        continue
                    value = getattr(obj, field.name)
                    if not value or (id(value.storage), value.name) in seen:
                        continue
                    seen.add((id(value.storage), value.name))
                    target = f'pieces/{obj._meta.label_lower}/{obj.pk}/{field.name}/{Path(value.name).name}'
                    write_piece(value.storage, value.name, target, obj, field.name)
                if isinstance(obj, Reunion):
                    from apps.meetings.services.conference_documents import document_storage
                    for index, document in enumerate(obj.document_links or []):
                        if isinstance(document, dict) and document.get('storage_name'):
                            name = document['storage_name']
                            write_piece(document_storage(), name, f'pieces/reunion/{obj.pk}/documents/{index}/{Path(name).name}', obj, 'document_links')
                if obj._meta.label_lower == 'meetings.enregistrement' and obj.fichier:
                    root = getattr(settings, 'LIVEKIT_EGRESS_OUTPUT_DIR', '')
                    source = Path(obj.fichier)
                    if root and source.is_absolute() and source.resolve().is_relative_to(Path(root).resolve()):
                        name = str(source.resolve().relative_to(Path(root).resolve()))
                        write_piece(FileSystemStorage(location=root), name, f'pieces/enregistrement/{obj.pk}/{source.name}', obj, 'fichier')
                    else:
                        warnings.append({'model': obj._meta.label_lower, 'id': obj.pk, 'field': 'fichier', 'error': 'SourceLocaleNonDisponible'})
            raw = json.dumps(manifest, ensure_ascii=False, sort_keys=True).encode()
            archive.writestr('manifest.json', raw)
        temp.seek(0)
        row = TemporarySCArchive(ctm=sc, manifest_sha256=hashlib.sha256(raw).hexdigest(), warnings=warnings, record_count=len(records))
        row.bundle.save(f'sc-{sc.pk}-{now:%Y%m%d%H%M%S}.zip', File(temp), save=False)
        try:
            row.save()
        except Exception:
            row.bundle.delete(save=False)
            raise
    AuditLog.objects.create(action='UPDATE', content_type='governance.CTM', object_id=sc.pk,
                            object_repr=str(sc), changes={'closure': 'Échéance atteinte', 'archive': row.pk, 'sha256': row.manifest_sha256})
    return row


def ensure_operational(sc):
    from django.core.exceptions import PermissionDenied
    if not operational(sc):
        if sc.closes_at and sc.closes_at <= timezone.now():
            try:
                close_and_archive(sc)
            except Exception:
                logging.getLogger(__name__).exception('Archivage SC %s à reprendre ; accès fermé.', sc.pk)
        raise PermissionDenied('Cette SC temporaire est fermée ou n’a pas encore ouvert. Ses travaux sont réservés à l’archive d’analyse.')
