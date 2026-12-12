import io
from datetime import timedelta

import pytest
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APIClient

from apps.norms.image_assets import validate_image_references
from apps.norms.models import NormeImage, NormeVersion
from apps.norms.rich_text import RichTextValidationError, parse_blocks, to_html, to_plain, validate


def png():
    stream = io.BytesIO()
    Image.new('RGB', (180, 100), '#0095c9').save(stream, format='PNG')
    return SimpleUploadedFile('schema.png', stream.getvalue(), content_type='image/png')


def markup(asset, zoom=100, x=0, y=0):
    return f'![Schéma](/api/v1/norms/{asset.norme_id}/images/{asset.pk.hex}/){{zoom={zoom}|x={x}|y={y}}}'


@pytest.fixture
def editor(user_factory, expert_factory, settings, tmp_path):
    settings.NORM_IMAGES_ROOT = tmp_path / 'private-images'
    user = user_factory(is_staff=True, is_expert=True)
    expert_factory(user=user)
    client = APIClient()
    client.force_authenticate(user)
    return client, user


@pytest.fixture
def norme_factory(norme_factory, editor):
    """Ces cas positifs exercent l’éditeur en qualité de secrétaire désigné."""
    def create(**kwargs):
        norme = norme_factory(**kwargs)
        norme.wg.secretary = editor[1].expert_profile
        norme.wg.save(update_fields=['secretary'])
        return norme
    return create


@pytest.mark.django_db(transaction=True)
def test_upload_private_read_save_reopen_and_pdf(editor, norme_factory):
    import fitz
    from api.v1.pdf_utils import generate_norm_pdf
    client, _ = editor
    norme = norme_factory()
    response = client.post(f'/api/v1/norms/{norme.pk}/images/', {'image': png()}, format='multipart')
    assert response.status_code == 201, response.data
    asset = NormeImage.objects.get(pk=response.data['id'])
    assert not asset.file.name.startswith('media/')
    read = client.get(response.data['url'])
    assert read.status_code == 200
    assert read['Content-Type'] == 'image/png'
    assert read['Cache-Control'] == 'private, no-store'
    read.close()
    anonymous = APIClient().get(response.data['url'])
    assert anonymous.status_code in (401, 403)
    content = f'# Exigences\n\nAvant\n{markup(asset, 125, 15, 10)}\nAprès'
    saved = client.post(f'/api/v1/norms/{norme.pk}/create_version/', {
        'title': 'Version illustrée', 'content': content, 'content_format': 'md', 'comment': 'Illustration',
    }, format='json')
    assert saved.status_code == 201, saved.data
    version = NormeVersion.objects.get(pk=saved.data['id'])
    assert version.content == content
    assert saved.data['content_html'] == to_html(content)
    versions = client.get(f'/api/v1/norms/{norme.pk}/versions/').data
    rows = versions if isinstance(versions, list) else versions['results']
    historical = next(row for row in rows if row['id'] == version.pk)
    assert f'src="{response.data["url"]}"' in historical['content_html']
    assert 'transform:translate(15px,10px)' in historical['content_html']
    assert to_plain(content) == 'Exigences\n\nAvant\n\nSchéma\n\nAprès'
    assert 'transform:translate(15px,10px)' in to_html(content)
    assert parse_blocks(content)[2].image['zoom'] == 125
    pdf = generate_norm_pdf(norme, version)
    with fitz.open(stream=pdf, filetype='pdf') as document:
        assert sum(len(page.get_images()) for page in document) >= 1
        text = ''.join(page.get_text() for page in document)
        assert 'Avant' in text and 'Après' in text and 'Schéma' in text
    # Changer la version ne supprime pas les illustrations utilisées dans l’historique.
    assert client.post(f'/api/v1/norms/{norme.pk}/create_version/', {
        'title': 'Texte seul', 'content': 'Texte seul', 'content_format': 'md',
    }, format='json').status_code == 201
    assert client.get(response.data['url']).status_code == 200


@pytest.mark.django_db
def test_images_reject_invalid_uploads_and_terminal_documents(editor, norme_factory):
    client, _ = editor
    norme = norme_factory()
    url = f'/api/v1/norms/{norme.pk}/images/'
    for upload in [None, SimpleUploadedFile('x.png', b'<svg onload="alert(1)"/>', content_type='image/png'),
                   SimpleUploadedFile('x.png', b'x' * (5 * 1024 * 1024 + 1), content_type='image/png')]:
        assert client.post(url, {'image': upload} if upload else {}, format='multipart').status_code == 400
    norme.status = 'PUBLISHED'
    norme.save(update_fields=['status'])
    assert client.post(url, {'image': png()}, format='multipart').status_code == 403
    assert not NormeImage.objects.exists()


@pytest.mark.django_db
def test_images_respect_scope_locks_and_reference_ownership(editor, norme_factory, expert_factory, user_factory):
    client, _ = editor
    norme = norme_factory()
    other = norme_factory()
    upload = client.post(f'/api/v1/norms/{norme.pk}/images/', {'image': png()}, format='multipart')
    asset = NormeImage.objects.get(pk=upload.data['id'])
    # Un autre document ne peut pas réutiliser une pièce privée de celui-ci.
    with pytest.raises(ValueError):
        validate_image_references(markup(asset), other)
    forbidden_save = client.post(f'/api/v1/norms/{other.pk}/create_version/', {
        'title': 'Non autorisé', 'content': markup(asset), 'content_format': 'md',
    }, format='json')
    assert forbidden_save.status_code == 400
    outsider = expert_factory(user=user_factory(username='outsider', email='outsider@example.test', is_expert=True))
    outside_client = APIClient()
    outside_client.force_authenticate(outsider.user)
    assert outside_client.get(upload.data['url']).status_code == 404
    assert outside_client.post(f'/api/v1/norms/{norme.pk}/images/', {'image': png()}, format='multipart').status_code == 404
    norme.locked_by = outsider.user
    norme.lock_timeout = timezone.now() + timedelta(minutes=5)
    norme.save(update_fields=['locked_by', 'lock_timeout'])
    assert client.post(f'/api/v1/norms/{norme.pk}/images/', {'image': png()}, format='multipart').status_code == 423


@pytest.mark.parametrize('source', [
    '![x](https://example.org/image.png){zoom=100|x=0|y=0}',
    '![x](data:image/png;base64,AA){zoom=100|x=0|y=0}',
    '![x](/api/v1/norms/1/images/' + 'a' * 32 + '/){zoom=900|x=0|y=0}',
    '![x](/api/v1/norms/1/images/' + 'a' * 32 + '/){zoom=100|x=201|y=0}',
])
def test_invalid_image_markup_is_rejected(source):
    with pytest.raises(RichTextValidationError):
        validate(source)
