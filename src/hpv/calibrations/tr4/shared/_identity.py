"""Separate exact archived source bytes from the versioned active implementation."""
import hashlib
import json
from pathlib import Path
import zipfile

from hpv.utils.result_paths import PROJECT_ROOT


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _path(root, relative):
    name = str(relative).replace('\\', '/')
    path = Path(name)
    if path.is_absolute() or ':' in name or '..' in path.parts:
        raise ValueError('Expected a project-relative identity path: ' + name)
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        raise ValueError('Identity path escapes project: ' + name)
    return resolved


def verify_active_sources(root=PROJECT_ROOT):
    """Verify the declared active revision, including unregistered source detection."""
    from ._active_revision import MANIFEST
    root = Path(root).resolve()
    path = _path(root, MANIFEST)
    manifest = json.loads(path.read_text(encoding='utf-8-sig'))
    for record in manifest['files']:
        source = _path(root, record['path'])
        data = source.read_bytes()
        if _sha(data) != record['sha256'] or len(data) != record['size_bytes']:
            raise ValueError('Active source hash mismatch: ' + record['path'])
    for folder in manifest.get('inventory_roots', ()):
        actual = {p.relative_to(root).as_posix() for p in _path(root, folder).rglob('*.py')
                  if '__pycache__' not in p.parts}
        expected = {r['path'] for r in manifest['files'] if r['path'].startswith(folder + '/')}
        if actual != expected:
            raise ValueError('Active source inventory mismatch: ' + folder)
    return path


def verify_archived_sources(sources, root=PROJECT_ROOT, *, check_active_identity=True):
    """Require exact historical bytes; an active file cannot substitute another digest.

    check_active_identity=False audits preserved history only. The independent
    active-revision checker remains available and keeps its original default.
    """
    root = Path(root).resolve()
    folder = root / 'docs/code_reorganization_stage0_20261111'
    path = folder / 'historical_identity.json'
    manifest = json.loads(path.read_text(encoding='utf-8-sig'))
    archive = folder / manifest['archive']
    if _sha(archive.read_bytes()) != manifest['archive_sha256']:
        raise ValueError('Historical source archive hash mismatch')
    records = {(r['original_path'], r['sha256']): r for r in manifest['files']}
    with zipfile.ZipFile(archive) as saved:
        for name, expected in sources.items():
            relative = str(name).replace('\\', '/')
            record = records.get((relative, expected))
            if record is None:
                raise ValueError('No preserved exact historical source: ' + relative)
            if record['storage'] == 'archive':
                data = saved.read(record['archive_member'])
            else:
                data = _path(root, relative).read_bytes()
            if _sha(data) != expected or len(data) != record['size_bytes']:
                raise ValueError('Historical source bytes mismatch: ' + relative)
    verified = {path, archive}
    if check_active_identity:
        verified.add(verify_active_sources(root))
    return verified
