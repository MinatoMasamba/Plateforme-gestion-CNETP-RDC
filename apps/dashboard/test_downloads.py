import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.documents.models import DocumentDownloadEvent, DocumentFile


@pytest.fixture
def console_admin(user_factory):
    return user_factory(
        username='downloads-admin',
        email='downloads-admin@cnetp.cd',
        is_superuser=True,
        is_staff=True,
    )


def make_document(user, **overrides):
    payload = {
        'uploaded_by': user,
        'title': 'Document de conférence',
        'file': SimpleUploadedFile('document.pdf', b'%PDF-1.4 test', content_type='application/pdf'),
        'file_type': 'PDF',
    }
    payload.update(overrides)
    return DocumentFile.objects.create(**payload)


@pytest.mark.django_db
def test_document_download_requires_authentication(client, user_factory):
    owner = user_factory(username='owner')
    document = make_document(owner, is_public=True)

    response = client.get(reverse('web:document_download', args=[document.pk]))

    assert response.status_code == 302
    assert reverse('web:expert_login') in response.url
    assert DocumentDownloadEvent.objects.count() == 0


@pytest.mark.django_db
def test_public_document_download_records_who_downloaded(client, user_factory):
    owner = user_factory(username='owner')
    reader = user_factory(username='reader')
    document = make_document(owner, is_public=True)

    client.force_login(reader)
    response = client.get(reverse('web:document_download', args=[document.pk]))

    assert response.status_code == 200
    event = DocumentDownloadEvent.objects.get(document=document)
    assert event.user == reader


@pytest.mark.django_db
def test_private_document_forbidden_for_other_user(client, user_factory):
    owner = user_factory(username='owner')
    other = user_factory(username='other')
    document = make_document(owner, is_public=False)

    client.force_login(other)
    response = client.get(reverse('web:document_download', args=[document.pk]))

    assert response.status_code == 403
    assert DocumentDownloadEvent.objects.count() == 0


@pytest.mark.django_db
def test_owner_can_download_private_document(client, user_factory):
    owner = user_factory(username='owner')
    document = make_document(owner, is_public=False)

    client.force_login(owner)
    response = client.get(reverse('web:document_download', args=[document.pk]))

    assert response.status_code == 200
    assert DocumentDownloadEvent.objects.filter(document=document, user=owner).count() == 1


@pytest.mark.django_db
def test_legacy_media_url_requires_authentication_even_when_public(client, user_factory):
    owner = user_factory(username='owner')
    make_document(owner, is_public=True, file='documents/public-conf.pdf')

    response = client.get('/media/documents/public-conf.pdf')

    assert response.status_code == 403


@pytest.mark.django_db
def test_downloads_console_page_requires_authentication(client):
    response = client.get(reverse('console:downloads'))
    assert response.status_code == 302


@pytest.mark.django_db
def test_downloads_console_page_rejects_non_member(client, user_factory):
    user = user_factory(username='non-member')
    client.force_login(user)
    response = client.get(reverse('console:downloads'))
    assert response.status_code == 403


@pytest.mark.django_db
def test_downloads_console_page_shows_counts_and_history(client, console_admin, user_factory):
    owner = user_factory(username='owner', first_name='Alice', last_name='Dupont')
    reader = user_factory(username='reader', first_name='Bob', last_name='Martin')
    document = make_document(owner, is_public=True)
    DocumentDownloadEvent.objects.create(
        user=reader,
        document=document,
        ip_address='10.0.0.1',
    )

    client.force_login(console_admin)
    response = client.get(reverse('console:downloads'))

    assert response.status_code == 200
    content = response.content.decode()
    assert 'Qui a téléchargé' in content
    assert 'Bob Martin' in content
    assert 'Document de conférence' in content
    assert '10.0.0.1' in content
