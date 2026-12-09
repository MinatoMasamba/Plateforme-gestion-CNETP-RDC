"""Copie SQLite et fichiers privés vérifiés ; aucune reprise applicative présumée."""
import hashlib
import json
import os
import shutil
import sqlite3
import stat
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from django.conf import settings

PRESERVED_TABLES = (
    'core_user', 'experts_expert', 'experts_structure', 'governance_ctm',
    'governance_wg', 'governance_affectation', 'governance_comitepilotage',
    'governance_pilotagemembreship', 'governance_postenominatif',
    'governance_technicalcell', 'governance_ctcmembership', 'governance_postenominatifctc',
    'norms_norme', 'norms_normeversion', 'norms_changementversion', 'documents_documentfile',
)


def legacy_manifest(connection):
    manifest = {}
    for table in PRESERVED_TABLES:
        columns = [row[1] for row in connection.execute(f'PRAGMA table_info("{table}")')]
        if not columns:
            continue
        if table == 'core_user':
            columns = [name for name in columns if name not in ('last_login', 'updated_at')]
        if table == 'norms_norme':
            # Compare les colonnes historiques ; le nouvel identifiant de circuit est ajouté avec sa valeur LEGACY.
            columns = [name for name in columns if name != 'circuit_version']
        projection = ','.join('"' + name + '"' for name in columns)
        rows = connection.execute(f'SELECT {projection} FROM "{table}" ORDER BY id').fetchall()
        payload = json.dumps(rows, default=str, ensure_ascii=False).encode()
        id_index = columns.index('id')
        manifest[table] = {'count': len(rows), 'ids': [row[id_index] for row in rows],
                           'sha256': hashlib.sha256(payload).hexdigest()}
    return manifest



def _database_manifest(connection):
    """Empreintes de toutes les tables, sans hypothèse sur une colonne id."""
    result = {}
    for (table,) in connection.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        quoted = '"' + table.replace('"', '""') + '"'
        columns = list(connection.execute(f'PRAGMA table_info({quoted})'))
        if not columns:
            continue
        ordering = ','.join(str(index) for index in range(1, len(columns) + 1))
        digest = hashlib.sha256()
        count = 0
        for row in connection.execute(f'SELECT * FROM {quoted} ORDER BY {ordering}'):
            digest.update(json.dumps(row, default=str, ensure_ascii=False).encode('utf-8'))
            digest.update(b'\n')
            count += 1
        result[table] = {'count': count, 'sha256': digest.hexdigest()}
    return result


def _verify_database(connection, expected):
    if connection.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
        raise ValueError('Le contrôle d’intégrité SQLite a échoué.')
    if connection.execute('PRAGMA foreign_key_check').fetchone() is not None:
        raise ValueError('La copie SQLite contient des références relationnelles incohérentes.')
    if _database_manifest(connection) != expected:
        raise ValueError('Le contenu de la copie de contrôle diffère de la sauvegarde.')


def _storage_roots():
    """Inventaire explicite des stockages de fichiers applicatifs locaux."""
    base = Path(settings.BASE_DIR).absolute()
    return {
        'media': Path(settings.MEDIA_ROOT),
        'private_documents': base / '.phoenix_documents',
        'report_documents': base / '.report_documents',
        'advisory_documents': base / 'private_advisory',
        'report_sources': base / 'private' / 'report_sources',
        'recordings': Path(getattr(settings, 'RECORDINGS_DIR', '') or base / 'private' / 'recordings'),
        'appstore_packages': Path(getattr(settings, 'APPSTORE_PACKAGES_ROOT', '') or base / '.appstore_packages'),
        'client_diagnostics': Path(getattr(settings, 'CLIENT_DIAGNOSTICS_DIR', '') or base / '.client_diagnostics'),
    }


def _checked_root(path, base, destination):
    path = path if path.is_absolute() else base / path
    path = path.absolute()
    resolved = path.resolve()
    if path.is_symlink() or resolved != path:
        raise ValueError('Une racine de sauvegarde traverse un lien symbolique.')
    if (base == path or base.is_relative_to(path) or destination.is_relative_to(path)
            or path.is_relative_to(base / '.local_backups')):
        raise ValueError('Une racine de sauvegarde est trop large ou englobe les sauvegardes.')
    forbidden = {'.git', '.ssh', '.aws', '.codex', 'mon_env', 'node_modules', 'staticfiles'}
    if forbidden.intersection(path.parts) or any(path == root or path.is_relative_to(root) for root in map(Path, ('/etc', '/proc', '/dev', '/sys'))):
        raise ValueError('Cette racine ne correspond pas à un stockage de documents applicatifs.')
    if path.exists() and not path.is_dir():
        raise ValueError('Une racine de fichiers doit être un répertoire.')
    return path


def _regular_files(root):
    """Ne suivre aucun lien, fichier spécial ou fichier de configuration privé."""
    def fail(error):
        raise error
    for parent, directories, names in os.walk(root, followlinks=False, onerror=fail):
        directories.sort()
        names.sort()
        for name in [*directories, *names]:
            child = Path(parent) / name
            if child.is_symlink():
                raise ValueError('Un lien symbolique est présent dans un stockage à sauvegarder.')
        for name in names:
            child = Path(parent) / name
            if not stat.S_ISREG(child.stat(follow_symlinks=False).st_mode):
                raise ValueError('Un fichier spécial ne peut pas être archivé.')
            if name == '.env' or name.startswith('.env.') or name in {'id_rsa', 'id_ed25519', 'key.properties'}:
                raise ValueError('Un fichier de configuration secret ne doit pas être placé dans ce stockage.')
            yield child.relative_to(root)


def _open_regular_file(root, relative):
    """Ouvrir les composants sans suivre de lien, y compris entre les contrôles."""
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0)
    directory_flags = flags | getattr(os, 'O_DIRECTORY', 0)
    descriptor = os.open(root, directory_flags)
    try:
        for part in relative.parts[:-1]:
            child = os.open(part, directory_flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        file_descriptor = os.open(relative.name, flags | getattr(os, 'O_NONBLOCK', 0), dir_fd=descriptor)
        if not stat.S_ISREG(os.fstat(file_descriptor).st_mode):
            os.close(file_descriptor)
            raise ValueError('Un fichier spécial ne peut pas être archivé.')
        return os.fdopen(file_descriptor, 'rb')
    finally:
        os.close(descriptor)


class _HashingReader:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()

    def read(self, size=-1):
        chunk = self.stream.read(size)
        self.digest.update(chunk)
        return chunk


def _archive_files(archive, roots):
    hashes, inventory = {}, {}
    with archive.open('xb') as output:
        archive.chmod(0o600)
        # Each opened descriptor is already checked without following links.
        # Archive hard-linked files as full regular entries, not tar links.
        with tarfile.open(fileobj=output, mode='w:gz', dereference=True) as tar:
            for label, root in roots.items():
                hashes[label] = {}
                inventory[label] = {'source': str(root), 'present': root.exists(), 'files': 0}
                if not root.exists():
                    continue
                folder = tarfile.TarInfo(label)
                folder.type = tarfile.DIRTYPE
                folder.mode = 0o700
                tar.addfile(folder)
                for relative in _regular_files(root):
                    with _open_regular_file(root, relative) as stream:
                        before = os.fstat(stream.fileno())
                        info = tar.gettarinfo(fileobj=stream, arcname=(Path(label) / relative).as_posix())
                        info.mode = 0o600
                        info.uid = info.gid = 0
                        info.uname = info.gname = ''
                        reader = _HashingReader(stream)
                        tar.addfile(info, reader)
                        after = os.fstat(stream.fileno())
                        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                            raise ValueError('Un fichier a changé pendant la sauvegarde ; recommencer.')
                        hashes[label][relative.as_posix()] = reader.digest.hexdigest()
                inventory[label]['files'] = len(hashes[label])
    return hashes, inventory


def _verify_archive(archive, destination, hashes):
    with tarfile.open(archive, 'r:gz') as tar:
        if any(not (member.isfile() or member.isdir()) for member in tar.getmembers()):
            raise ValueError('L’archive contient un type de fichier inattendu.')
        tar.extractall(destination, filter='data')
    for directory, dirs, files in os.walk(destination):
        Path(directory).chmod(0o700)
        for name in files:
            (Path(directory) / name).chmod(0o600)
    for label, values in hashes.items():
        for name, expected in values.items():
            digest = hashlib.sha256()
            with (destination / label / name).open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(chunk)
            if digest.hexdigest() != expected:
                raise ValueError('L’empreinte d’un fichier restauré diffère de l’archive.')


def prepare_backup():
    database = settings.DATABASES['default']
    if database['ENGINE'] != 'django.db.backends.sqlite3':
        raise ValueError('Cette sauvegarde locale est destinée à SQLite ; préparer un export PostgreSQL cohérent pour cet environnement.')
    base = Path(settings.BASE_DIR).absolute()
    source = Path(database['NAME']).absolute()
    if source.is_symlink() or source.resolve() != source or not source.is_file():
        raise ValueError('La source SQLite doit être un fichier local sans lien symbolique.')
    backup_root = base / '.local_backups'
    if backup_root.is_symlink():
        raise ValueError('Le répertoire de sauvegarde ne peut pas être un lien symbolique.')
    backup_root.mkdir(parents=True, mode=0o700, exist_ok=True)
    backup_root.chmod(0o700)
    destination = backup_root / ('phoenix-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    roots = {name: _checked_root(root, base, destination) for name, root in _storage_roots().items()}
    destination.mkdir(mode=0o700)
    try:
        backup = destination / 'database.sqlite3'
        with sqlite3.connect(source.as_uri() + '?mode=ro', uri=True) as original:
            with sqlite3.connect(backup) as copy:
                original.backup(copy)
                manifest = _database_manifest(copy)
                legacy = legacy_manifest(copy)
        backup.chmod(0o600)
        archive = destination / 'media.tar.gz'
        hashes, inventory = _archive_files(archive, roots)
        # Ces copies ne doivent pas doubler durablement les documents privés.
        with tempfile.TemporaryDirectory(prefix='.verification-', dir=destination) as temporary:
            temporary = Path(temporary)
            with sqlite3.connect(backup) as saved, sqlite3.connect(temporary / 'database.sqlite3') as restored:
                saved.backup(restored)
                _verify_database(restored, manifest)
            _verify_archive(archive, temporary / 'files', hashes)
        report = {
            'database': str(source), 'backup': str(backup), 'database_tables': manifest,
            'legacy': legacy, 'storages': inventory, 'files': hashes,
            'media': hashes['media'], 'private_documents': hashes['private_documents'],
            'integrity_verified': True, 'copy_restore_verified': True,
            'restore_verified': True,  # Compatibilité : restitution de copie uniquement.
            'application_restore_verified': False,
            'verification_scope': 'Copie SQLite et fichiers archivés ; démarrage applicatif et services non vérifiés.',
        }
        report_path = destination / 'manifest.json'
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        report_path.chmod(0o600)
        return destination
    except Exception:
        # Ne nettoyer que le lot unique créé par CET appel, jamais les anciens.
        shutil.rmtree(destination)
        raise
