"""Sauvegardes exclusivement synthétiques : périmètre, intégrité et nettoyage."""
import json
import sqlite3
import stat
import subprocess
import sys
import tarfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from apps.governance import phoenix_backup as backup_service


@pytest.fixture
def backup_source(monkeypatch, tmp_path):
    source = tmp_path / 'source.sqlite3'
    with sqlite3.connect(source) as connection:
        connection.execute('CREATE TABLE core_user (id INTEGER PRIMARY KEY, name TEXT)')
        connection.execute("INSERT INTO core_user VALUES (1, 'Compte fictif')")
        connection.execute('CREATE TABLE finance_history (id INTEGER PRIMARY KEY, amount TEXT)')
        connection.execute("INSERT INTO finance_history VALUES (1, '125.50')")
    recordings = tmp_path / 'recordings-configures'
    configuration = SimpleNamespace(BASE_DIR=tmp_path, MEDIA_ROOT=tmp_path / 'media',
        RECORDINGS_DIR=recordings, DATABASES={'default': {
            'ENGINE': 'django.db.backends.sqlite3', 'NAME': str(source)}})
    monkeypatch.setattr(backup_service, 'settings', configuration)
    return configuration


def test_backup_covers_private_storages_checks_all_tables_and_cleans_copies(backup_source):
    roots = backup_service._storage_roots()
    for index, root in enumerate(roots.values()):
        root.mkdir(parents=True)
        (root / f'piece-{index}.txt').write_text(f'Document fictif {index}')
    destination = backup_service.prepare_backup()
    manifest = json.loads((destination / 'manifest.json').read_text())
    assert manifest['integrity_verified'] and manifest['copy_restore_verified']
    assert manifest['application_restore_verified'] is False
    assert manifest['database_tables']['finance_history']['count'] == 1
    assert 'finance_history' not in manifest['legacy']
    assert all(row['present'] and row['files'] == 1 for row in manifest['storages'].values())
    assert set(manifest['files']) == set(roots)
    assert {path.name for path in destination.iterdir()} == {'database.sqlite3', 'media.tar.gz', 'manifest.json'}
    assert stat.S_IMODE(destination.stat().st_mode) == 0o700
    assert all(stat.S_IMODE(path.stat().st_mode) == 0o600 for path in destination.iterdir())
    with tarfile.open(destination / 'media.tar.gz', 'r:gz') as archive:
        files = [member for member in archive.getmembers() if member.isfile()]
        assert len(files) == len(roots)
        assert all(member.mode == 0o600 for member in files)
        assert archive.extractfile('recordings/piece-5.txt').read() == b'Document fictif 5'
    with sqlite3.connect(destination / 'database.sqlite3') as connection:
        assert connection.execute('SELECT amount FROM finance_history').fetchone() == ('125.50',)


def test_backup_refuses_symlink_outside_root_and_preserves_existing_backups(backup_source):
    base = backup_source.BASE_DIR
    outside = base / 'confidential-outside.txt'
    outside.write_text('Fichier hors périmètre, ne pas copier')
    backup_source.MEDIA_ROOT.mkdir()
    (backup_source.MEDIA_ROOT / 'link.txt').symlink_to(outside)
    old = base / '.local_backups' / 'old'
    old.mkdir(parents=True)
    (old / 'keep.txt').write_text('Sauvegarde antérieure conservée')
    with pytest.raises(ValueError, match='symbolique'):
        backup_service.prepare_backup()
    assert (old / 'keep.txt').is_file()
    assert not list((base / '.local_backups').glob('phoenix-*'))


@pytest.mark.parametrize('configured', ['base', 'backup', 'system'])
def test_backup_refuses_broad_or_system_roots(backup_source, configured):
    if configured == 'base':
        backup_source.RECORDINGS_DIR = backup_source.BASE_DIR
    elif configured == 'backup':
        backup_source.RECORDINGS_DIR = backup_source.BASE_DIR / '.local_backups'
    else:
        backup_source.RECORDINGS_DIR = Path('/etc')
    with pytest.raises(ValueError):
        backup_service.prepare_backup()
    assert not list((backup_source.BASE_DIR / '.local_backups').glob('phoenix-*'))


def test_backup_rejects_secret_configuration_in_document_storage(backup_source):
    backup_source.MEDIA_ROOT.mkdir()
    (backup_source.MEDIA_ROOT / '.env').write_text('Configuration fictive hors périmètre')
    with pytest.raises(ValueError, match='secret'):
        backup_service.prepare_backup()
    assert not list((backup_source.BASE_DIR / '.local_backups').glob('phoenix-*'))


def test_failed_verification_removes_only_its_new_lot(backup_source, monkeypatch):
    old = backup_source.BASE_DIR / '.local_backups' / 'previous'
    old.mkdir(parents=True)
    (old / 'keep.txt').write_text('Lot précédent')

    def fail(*args):
        raise ValueError('Erreur de contrôle simulée')
    monkeypatch.setattr(backup_service, '_verify_archive', fail)
    with pytest.raises(ValueError, match='simulée'):
        backup_service.prepare_backup()
    assert (old / 'keep.txt').exists()
    assert not list(old.parent.glob('phoenix-*'))


def test_backup_rejects_broken_foreign_keys_in_the_copy(backup_source):
    source = backup_source.DATABASES['default']['NAME']
    with sqlite3.connect(source) as connection:
        connection.execute('CREATE TABLE parent (id INTEGER PRIMARY KEY)')
        connection.execute('CREATE TABLE child (id INTEGER PRIMARY KEY, parent_id INTEGER REFERENCES parent(id))')
        connection.execute('INSERT INTO child VALUES (1, 999)')
    with pytest.raises(ValueError, match='relationnelles'):
        backup_service.prepare_backup()
    assert not list((backup_source.BASE_DIR / '.local_backups').glob('phoenix-*'))


def test_hard_linked_documents_are_archived_as_independent_regular_files(backup_source):
    backup_source.MEDIA_ROOT.mkdir()
    first = backup_source.MEDIA_ROOT / 'original.txt'
    first.write_text('Document fictif partagé')
    try:
        (backup_source.MEDIA_ROOT / 'copie.txt').hardlink_to(first)
    except OSError:
        pytest.skip('Liens physiques non pris en charge par ce système de fichiers')
    destination = backup_service.prepare_backup()
    with tarfile.open(destination / 'media.tar.gz', 'r:gz') as archive:
        files = [member for member in archive.getmembers() if member.isfile()]
        assert len(files) == 2
        assert all(not member.islnk() for member in archive.getmembers())


def test_database_checks_remain_active_in_optimized_python():
    # No real database: the subprocess compares an in-memory table to a wrong
    # manifest under -O. An assert-only implementation would miss the mismatch.
    script = '''
import sqlite3
from apps.governance.phoenix_backup import _verify_database
connection = sqlite3.connect(':memory:')
connection.execute('CREATE TABLE sample (id INTEGER PRIMARY KEY)')
try:
    _verify_database(connection, {})
except ValueError:
    raise SystemExit(0)
raise SystemExit(3)
'''
    result = subprocess.run([sys.executable, '-O', '-c', script], capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr
