import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.core.models import User
from apps.documents.models import DocumentFile


@pytest.fixture
def users(db):
    owner = User.objects.create_user('owner-api', email='owner@example.cd', password='pass-1234')
    other = User.objects.create_user('other-api', email='other@example.cd', password='pass-1234')
    staff = User.objects.create_user('staff-api', email='staff@example.cd', password='pass-1234', is_staff=True)
    return owner, other, staff


def make_document(owner, title, is_public=False):
    return DocumentFile.objects.create(
        uploaded_by=owner,
        title=title,
        file=SimpleUploadedFile(f'{title}.pdf', b'%PDF-1.4 test', content_type='application/pdf'),
        file_type='PDF',
        is_public=is_public,
    )


def _results(payload):
    if isinstance(payload, dict):
        return payload.get('results', [])
    return payload


@pytest.mark.django_db
def test_documents_api_requires_authentication(client):
    assert client.get('/api/v1/documents/').status_code in (401, 403)
    assert client.get('/api/v1/documents-bridge/').status_code in (401, 403)
    assert client.get('/api/v1/collaborators/').status_code in (401, 403)


@pytest.mark.django_db
def test_documents_api_hides_other_users_private_documents(client, users):
    owner, other, _staff = users
    make_document(owner, 'document-prive', is_public=False)
    make_document(owner, 'document-public', is_public=True)
    make_document(other, 'mon-document', is_public=False)

    client.force_login(other)

    payload = client.get('/api/v1/documents/').json()
    titles = {row['title'] for row in _results(payload)}

    assert 'document-public' in titles
    assert 'mon-document' in titles
    assert 'document-prive' not in titles


@pytest.mark.django_db
def test_private_document_detail_is_not_accessible_to_other_user(client, users):
    owner, other, _staff = users
    document = make_document(owner, 'document-prive', is_public=False)

    client.force_login(other)
    response = client.get(f'/api/v1/documents/{document.pk}/')

    assert response.status_code == 404


@pytest.mark.django_db
def test_staff_can_access_all_documents(client, users):
    owner, _other, staff = users
    make_document(owner, 'document-prive', is_public=False)

    client.force_login(staff)
    payload = client.get('/api/v1/documents/').json()
    titles = {row['title'] for row in _results(payload)}

    assert 'document-prive' in titles


@pytest.mark.django_db
def test_documents_bridge_filters_private_documents(client, users):
    owner, other, _staff = users
    make_document(owner, 'document-prive', is_public=False)
    make_document(owner, 'document-public', is_public=True)

    client.force_login(other)
    payload = client.get('/api/v1/documents-bridge/').json()
    titles = {row['title'] for row in _results(payload)}

    assert 'document-public' in titles
    assert 'document-prive' not in titles
