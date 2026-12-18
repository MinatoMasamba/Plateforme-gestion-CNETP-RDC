"""Les pièces des SC temporaires restent hors de MEDIA_ROOT, même après fermeture."""
from pathlib import Path
import uuid
from urllib.parse import quote

from django.conf import settings
from django.core.files.storage import FileSystemStorage, Storage, default_storage
from django.utils.deconstruct import deconstructible

PREFIX = '_temporary_sc/'


@deconstructible
class TechnicalNoteStorage(FileSystemStorage):
    def __init__(self):
        super().__init__(file_permissions_mode=0o600, directory_permissions_mode=0o700)

    @property
    def base_location(self):
        return str(getattr(settings, 'NORM_NOTES_ROOT', settings.BASE_DIR / 'private' / 'norm_notes'))

    @property
    def location(self):
        return str(Path(self.base_location).resolve())

    def url(self, name):
        raise ValueError('Pièce privée : utiliser le téléchargement authentifié de la note.')


def technical_note_upload_to(instance, filename):
    return f'{instance.norme_id}/{uuid.uuid4().hex}{Path(filename).suffix.lower()}'


def version_upload_to(instance, filename):
    norme = getattr(instance, 'norme', instance)
    if norme.ctm_id and norme.ctm.scope_mode != 'PERMANENT':
        return f'{PREFIX}{norme.ctm_id}/versions/{filename}'
    return f'norms/versions/{filename}'


def jo_upload_to(instance, filename):
    if instance.ctm_id and instance.ctm.scope_mode != 'PERMANENT':
        return f'{PREFIX}{instance.ctm_id}/jo/{filename}'
    return f'norms/jo/{filename}'


@deconstructible
class NormDocumentStorage(Storage):
    def backend(self, name):
        if str(name).startswith(PREFIX):
            root = getattr(settings, 'TEMPORARY_SC_WORK_ROOT', Path(settings.BASE_DIR) / '.temporary_sc_work')
            return FileSystemStorage(location=root, file_permissions_mode=0o600, directory_permissions_mode=0o700)
        return default_storage

    def _open(self, name, mode='rb'):
        return self.backend(name).open(name, mode)

    def _save(self, name, content):
        return self.backend(name).save(name, content)

    def exists(self, name):
        return self.backend(name).exists(name)

    def delete(self, name):
        return self.backend(name).delete(name)

    def size(self, name):
        return self.backend(name).size(name)

    def path(self, name):
        return self.backend(name).path(name)

    def url(self, name):
        if str(name).startswith(PREFIX):
            return '/api/v1/norms/stored-file/?path=' + quote(name, safe='')
        return self.backend(name).url(name)
