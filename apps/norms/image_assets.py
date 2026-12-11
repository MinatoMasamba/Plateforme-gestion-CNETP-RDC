"""Stockage privé et validation des images éditoriales du circuit historique."""
import io
import warnings
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.utils.deconstruct import deconstructible
from rest_framework.exceptions import ValidationError


@deconstructible
class NormImageStorage(FileSystemStorage):
    def __init__(self):
        super().__init__(file_permissions_mode=0o600, directory_permissions_mode=0o700)

    @property
    def base_location(self):
        return str(getattr(settings, 'NORM_IMAGES_ROOT', Path(settings.BASE_DIR) / 'private' / 'norm_images'))

    @property
    def location(self):
        return str(Path(self.base_location).resolve())

    def url(self, name):
        raise ValueError('Image privée : utiliser la route authentifiée.')


def image_upload_to(instance, filename):
    return f'{instance.norme_id}/{instance.pk.hex}.png'


def prepare_image(upload):
    if not upload or upload.size > 5 * 1024 * 1024:
        raise ValidationError({'image': 'Choisissez une image JPEG, PNG ou WebP de 5 Mo maximum.'})
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(upload) as original:
                if original.format not in {'PNG', 'JPEG', 'WEBP'}:
                    raise ValueError('Format non autorisé')
                if original.width * original.height > 20_000_000:
                    raise ValueError('Image trop grande')
                original.load()
                image = ImageOps.exif_transpose(original).convert('RGBA')
                image.thumbnail((2400, 2400))
                image.info.clear()
                output = io.BytesIO()
                image.save(output, format='PNG', optimize=True)
                if output.tell() > 10 * 1024 * 1024:
                    raise ValueError('Image trop volumineuse après traitement')
                return ContentFile(output.getvalue(), name='illustration.png'), image.width, image.height
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValidationError({'image': 'Image illisible ou trop grande. Utilisez un JPEG, PNG ou WebP (20 mégapixels maximum).'}) from exc


def validate_image_references(content, norme):
    from .image_markup import image_references
    from .models import NormeImage
    references = image_references(content)
    if not references:
        return
    if norme is None or any(item['norme'] != norme.pk for item in references):
        raise ValueError('Une illustration doit appartenir à ce document.')
    ids = {item['id'] for item in references}
    if NormeImage.objects.filter(norme=norme, pk__in=ids).count() != len(ids):
        raise ValueError('Une illustration du document est introuvable.')
