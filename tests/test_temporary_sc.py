import hashlib
import json
import zipfile
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import AuditLog
from apps.governance.models import CTM, WG, Affectation, TemporarySCArchive
from apps.governance.temporary_sc import close_and_archive, operational
from apps.norms.models import NormeVersion, NormeVote, NormeTechnicalNote

pytestmark = pytest.mark.django_db


def test_temporary_scope_requires_valid_dates():
    sc = CTM(number=1000, name='Exercice', description='Simulation', scope_mode='EXERCISE')
    with pytest.raises(ValidationError):
        sc.full_clean()
    sc.opens_at = timezone.now()
    sc.closes_at = sc.opens_at - timedelta(hours=1)
    with pytest.raises(ValidationError):
        sc.full_clean()
    sc.closes_at = sc.opens_at + timedelta(hours=1)
    sc.full_clean()


@pytest.mark.django_db(transaction=True)
def test_expiry_blocks_expert_and_keeps_full_normative_records(user_factory, expert_factory, norme_factory, settings, tmp_path):
    from django.core.files.uploadedfile import SimpleUploadedFile
    settings.TEMPORARY_SC_ARCHIVE_ROOT = tmp_path / 'archives'
    settings.TEMPORARY_SC_WORK_ROOT = tmp_path / 'work'
    settings.NORM_IMAGES_ROOT = tmp_path / 'images'
    expert = expert_factory(user=user_factory(username='mission-expert', is_expert=True))
    now = timezone.now()
    sc = CTM.objects.create(number=1000, name='Mission', description='Travail ciblé', scope_mode='MISSION', opens_at=now-timedelta(days=1), closes_at=now+timedelta(hours=1))
    wg = WG.objects.create(ctm=sc, number=1, name='GT temporaire', secretary=expert)
    Affectation.objects.create(ctm=sc, wg=wg, expert=expert)
    norme = norme_factory(ctm=sc, wg=wg)
    version = NormeVersion.objects.create(norme=norme, version_number=1, title='V1', content='Travail à conserver', document=SimpleUploadedFile('source.txt', b'Preuve source de la mission'))
    NormeVote.objects.create(norme=norme, voter=expert, vote='FOR')
    note = NormeTechnicalNote.objects.create(norme=norme, version=version, author=expert, kind='RAS', content='RAS')
    from apps.norms.models import NormeImage
    image = NormeImage.objects.create(norme=norme, uploaded_by=expert.user, width=1, height=1,
        file=SimpleUploadedFile('illustration.png', b'preuve-image-privee'))
    AuditLog.objects.create(user=expert.user, action='CREATE', content_type='norms.NormeTechnicalNote', object_id=note.pk, object_repr='Avis', changes={'type': 'RAS'})
    api = APIClient();api.force_authenticate(expert.user)
    assert api.get(f'/api/v1/norms/{norme.pk}/').status_code == 200
    file_url = version.document.url
    assert file_url.startswith('/api/v1/norms/stored-file/')
    downloaded = api.get(file_url)
    assert downloaded.status_code == 200
    downloaded.close()
    assert str(version.document.path).startswith(str(settings.TEMPORARY_SC_WORK_ROOT))
    CTM.objects.filter(pk=sc.pk).update(closes_at=now-timedelta(seconds=1))
    sc.refresh_from_db()
    assert operational(sc) is False
    assert api.get(f'/api/v1/norms/{norme.pk}/').status_code in (403, 404)
    assert api.get(file_url).status_code == 404
    assert api.post(f'/api/v1/norms/{norme.pk}/create_version/', {'title': 'Interdit', 'content': 'Après fermeture'}, format='json').status_code in (403, 404)
    archive = close_and_archive(sc)
    assert close_and_archive(sc).pk == archive.pk
    assert NormeVersion.objects.filter(pk=version.pk).exists()
    assert NormeTechnicalNote.objects.filter(pk=note.pk).exists()
    with zipfile.ZipFile(archive.bundle.path) as data:
        raw = data.read('manifest.json')
        manifest = json.loads(raw)
        assert any(data.read(row['path']) == b'Preuve source de la mission' for row in manifest['files'])
        assert any(data.read(row['path']) == b'preuve-image-privee' for row in manifest['files'])
    assert hashlib.sha256(raw).hexdigest() == archive.manifest_sha256
    models = {row['model'] for row in manifest['records']}
    assert {'norms.norme', 'norms.normeversion', 'norms.normevote', 'norms.normetechnicalnote', 'core.auditlog'} <= models
    assert manifest['warnings'] == []
    assert TemporarySCArchive.objects.count() == 1
    assert NormeImage.objects.filter(pk=image.pk).exists()


def test_only_admin_can_create_and_download_temporary_sc(client, user_factory):
    member = user_factory(username='simple-expert', is_expert=True)
    client.force_login(member)
    assert client.get(reverse('console:temporary_sc')).status_code == 403
    admin = user_factory(username='mission-admin', is_staff=True, is_superuser=True)
    client.force_login(admin)
    response = client.post(reverse('console:temporary_sc'), {'name': 'Exercice de test', 'description': 'Travail précis', 'scope_mode': 'EXERCISE',
        'opens_at': (timezone.now()+timedelta(minutes=5)).strftime('%Y-%m-%dT%H:%M'),
        'closes_at': (timezone.now()+timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')})
    assert response.status_code == 302
    sc = CTM.objects.get(name='Exercice de test')
    assert sc.number >= 1000
    assert not sc.affectations.exists()
