"""Pièces des conférences : stockage privé et noms indépendants du fichier fourni."""
from pathlib import Path
import uuid

from django.conf import settings
from django.core.files.storage import FileSystemStorage


def document_storage():
    return FileSystemStorage(location=getattr(settings, 'CONFERENCE_DOCUMENT_ROOT', settings.BASE_DIR / '.conference_documents'))


def save_document(upload):
    name = document_storage().save(f'{uuid.uuid4().hex}{Path(upload.name).suffix.lower()}', upload)
    return {'id': str(uuid.uuid4()), 'storage_name': name, 'title': Path(upload.name.replace('\\', '/')).name,
            'size': upload.size}
