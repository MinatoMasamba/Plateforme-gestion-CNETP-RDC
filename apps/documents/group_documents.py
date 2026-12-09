"""Pièces de travail WG historiques ; aucun droit Phoenix n'est déduit."""
import hashlib
import uuid
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage


def storage():
    return FileSystemStorage(location=getattr(settings, 'GROUP_DOCUMENT_ROOT', settings.BASE_DIR / '.group_documents'))


def access(user, group):
    expert = getattr(user, 'expert_profile', None)
    if not expert or expert.status != 'ACTIVE':
        return False, False
    member = group.affectations.filter(expert=expert).exists()
    group_officer = expert.pk in (group.president_id, group.secretary_id, group.rapporteur_id)
    sc_officer = expert.pk in (group.ctm.scientific_president_id, group.ctm.secretary_id, group.ctm.rapporteur_id)
    return member or group_officer or sc_officer, member or group_officer


def save_upload(upload):
    if not upload:
        raise ValidationError('Choisissez un fichier à déposer.')
    if not 0 < upload.size <= 20 * 1024 * 1024:
        raise ValidationError('Le fichier doit être non vide et ne pas dépasser 20 Mo.')
    name = Path(upload.name.replace('\\', '/')).name
    suffix = Path(name).suffix.lower()
    magic = upload.read(8)
    upload.seek(0)
    valid = {
        '.pdf': magic.startswith(b'%PDF-'), '.docx': magic.startswith(b'PK'),
        '.xlsx': magic.startswith(b'PK'), '.png': magic.startswith(b'\x89PNG\r\n\x1a\n'),
        '.jpg': magic.startswith(b'\xff\xd8\xff'), '.jpeg': magic.startswith(b'\xff\xd8\xff'),
        '.txt': b'\x00' not in magic,
    }
    if not valid.get(suffix):
        raise ValidationError('Format refusé. Utilisez un PDF, DOCX, XLSX, TXT, PNG ou JPEG conforme à son extension.')
    digest = hashlib.sha256()
    for chunk in upload.chunks():
        digest.update(chunk)
    upload.seek(0)
    saved = storage().save(f'{uuid.uuid4().hex}{suffix}', upload)
    return {'storage_name': saved, 'filename': name[:255], 'sha256': digest.hexdigest(), 'size': upload.size}
