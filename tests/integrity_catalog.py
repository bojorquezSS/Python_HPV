"""Read-only historical file checks, separate from current-source traceability.

No hash is inferred from today's file and no revision is accepted automatically.
Run ``python -B tests/integrity_catalog.py --scope historical`` for JSON output.
Only standard-library modules are required; no models or archived code are run.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
_DIGEST = re.compile(r"[0-9a-fA-F]{64}\Z")
_MAPS = {
    'before_python_sha256': 'before', 'after_python_sha256': 'after',
    'python_before': 'before', 'unchanged_python': 'unchanged',
    'new_python': 'new', 'historical_manifests': 'archived',
    'historical_fixture_sha256': 'archived', 'historical_fixtures': 'archived',
}
# These captured layouts are documented in the historical fixture directories.
# Keep the declared paths even if a copy disappears; never discover coverage by existence.
_BEFORE_LAYOUTS = {
    'initial_conditions_reorganization': ('before', {
        'parameters/demography.py', 'parameters/transmission.py', 'parameters/progression.py',
        'data/inputs.py', 'data/provenance.py', 'data/recalculate.py'}),
    'waning_month61': ('before_python', {
        'parameters/waning.py', 'data/recalculate.py', 'data/inputs.py',
        'data/provenance.py', 'visualization/antibodies.py'}),
    'waning_scientific_20261028': ('before/python', {
        'parameters/waning.py', 'data/provenance.py', 'visualization/antibodies.py',
        'models/tr6/parameters.py', 'models/tr8/parameters.py'}),
}


# Resolve declared paths without guessing a replacement workspace or old version.
def _path(root, value):
    return (root / Path(value)).resolve()


# Use project-relative identifiers where possible and retain external absolute paths.
def _name(root, path):
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


# Keep all error kinds on one expectation so a size error cannot hide a hash error.
def check_expectation(root, manifest, section, target, digest=None, size=None,
                      kind='historical', stage='archived'):
    root = Path(root).resolve()
    target = _path(root, target)
    record = dict(manifest=_name(root, Path(manifest).resolve()), section=section,
                  stage=stage, path=_name(root, target), kind=kind,
                  expected_sha256=digest, expected_bytes=size,
                  actual_sha256=None, actual_bytes=None, issues=[])
    if digest is not None and (not isinstance(digest, str) or not _DIGEST.fullmatch(digest)):
        record['issues'].append('invalid_sha256')
    if size is not None and (type(size) is not int or size < 0):
        record['issues'].append('invalid_size')
    try:
        raw = target.read_bytes()
    except FileNotFoundError:
        record['issues'].append('missing_file')
    except (OSError, ValueError) as exc:
        record['issues'].append('unreadable_file')
        record['reason'] = type(exc).__name__ + ': ' + str(exc)
    else:
        record['actual_bytes'] = len(raw)
        record['actual_sha256'] = hashlib.sha256(raw).hexdigest()
        if digest is not None and 'invalid_sha256' not in record['issues']:
            if record['actual_sha256'] != digest.lower():
                record['issues'].append('sha256_mismatch')
        if type(size) is int and size >= 0 and len(raw) != size:
            record['issues'].append('size_mismatch')
    if digest is None and size is None:
        record['issues'].append('no_expected_digest_or_size')
    record['status'] = 'passed' if not record['issues'] else 'unverified' if set(
        record['issues']) == {'no_expected_digest_or_size'} else 'discrepancy'
    return record


# Discover reference manifests and audit inventories, not result/Decimal JSON tables.
def discover_manifests(root=ROOT):
    fixture = Path(root) / 'tests/fixtures'
    return sorted(p for p in fixture.rglob('*.json') if
                  p.name in {'manifest.json', 'source_lineage.json', 'sources_manifest.json',
                             'module_changes.json', 'audit_before.json', 'audit_after.json'})


# Parse the declared schemas explicitly; unknown SHA fields remain visible in coverage.
def collect(root=ROOT, manifests=None):
    root = Path(root).resolve()
    selected = discover_manifests(root) if manifests is None else [
        _path(root, p) for p in manifests]
    records, coverage = [], []
    queue = sorted(set(p.resolve() for p in selected))
    seen = set()
    while queue:
        manifest = queue.pop(0)
        if manifest in seen:
            continue
        seen.add(manifest)
        info = dict(manifest=_name(root, manifest), status='parsed',
                    expectations=0, unhandled_digest_fields=[], nonfile_digest_fields=[])
        coverage.append(info)
        try:
            document = json.loads(manifest.read_text(encoding='utf-8-sig'))
            if not isinstance(document, dict):
                raise ValueError('Manifest root must be an object')
        except (OSError, ValueError) as exc:
            info.update(status='unreadable_manifest', reason=type(exc).__name__ + ': ' + str(exc))
            records.append(dict(manifest=info['manifest'], section='$', stage='manifest',
                                path=info['manifest'], kind='manifest', status='discrepancy',
                                issues=['unreadable_manifest'], reason=info['reason']))
            continue
        handled = set()

        # Some audits use the same section names for prose rather than inventories.
        def section_mapping(section):
            value = document.get(section, {})
            return value if isinstance(value, dict) else {}

        # Append an expectation without deduplicating stages or accepting a later hash.
        def add(section, target, digest=None, size=None, kind=None, stage='archived'):
            path = _path(root, target)
            if kind is None:
                kind = 'current_source' if path.is_relative_to(root/'src') or path == root/'pyproject.toml' else 'historical'
            records.append(check_expectation(root, manifest, section, path, digest, size, kind, stage))
            info['expectations'] += 1

        # Record a field even when malformed so schema errors are not dropped.
        def field(section, target, digest, size=None, kind=None, stage='archived'):
            handled.add(section)
            add(section, target, digest, size, kind, stage)

        for section, stage in _MAPS.items():
            mapping = document.get(section, {})
            if not isinstance(mapping, dict):
                continue
            for name, digest in sorted(mapping.items()):
                field(f'{section}/{name}', root/name, digest, stage=stage)
                # Require the known captured copies even if they later go missing.
                if stage == 'before' and name.startswith('src/hpv/'):
                    relative = name[len('src/hpv/'):]
                    layout, names = _BEFORE_LAYOUTS.get(manifest.parent.name, ('', set()))
                    if relative in names:
                        filename = relative.replace('/', '_')+'.txt' if layout == 'before' else relative
                        add(f'{section}/{name}/archived_copy', manifest.parent/layout/filename,
                            digest, kind='historical', stage='before_copy')

        for section in ('files', 'outputs'):
            mapping = document.get(section, {})
            if not isinstance(mapping, dict):
                continue
            for name, item in sorted(mapping.items()):
                if not isinstance(item, dict):
                    continue
                field(f'{section}/{name}/sha256', manifest.parent/name,
                      item.get('sha256'), item.get('bytes'), kind='historical')
                source = item.get('workspace_source', item.get('source'))
                if source:
                    add(f'{section}/{name}/workspace', source, item.get('sha256'),
                        item.get('bytes'), kind='current_source', stage='workspace')

        for name, item in sorted(section_mapping('python').items()):
            if not isinstance(item, dict):
                continue
            for key in ('before_sha256', 'after_sha256'):
                if item.get(key) is not None:
                    field(f'python/{name}/{key}', root/name, item[key],
                          kind='current_source', stage=key.removesuffix('_sha256'))
            for index, digest in enumerate(item.get('historical_sha256', [])):
                field(f'python/{name}/historical_sha256/{index}', root/name, digest,
                      kind='current_source', stage=f'historical_{index}')
            if item.get('before_snapshot'):
                add(f'python/{name}/before_snapshot', root/item['before_snapshot'],
                    item.get('before_sha256'), kind='historical', stage='before_copy')

        for section in ('unchanged_modules', 'modules', 'authorized_module_changes'):
            for name, item in sorted(section_mapping(section).items()):
                pairs = {'sha256': item} if isinstance(item, str) else item
                if not isinstance(pairs, dict):
                    continue
                for key in ('sha256', 'before_sha256', 'after_sha256', 'previous_sha256', 'current_sha256'):
                    if key in pairs:
                        pointer = f'{section}/{name}' if isinstance(item, str) else f'{section}/{name}/{key}'
                        field(pointer, root/'src/hpv/parameters'/name, pairs[key],
                              kind='current_source', stage=key)

        for name, item in sorted(section_mapping('matlab').items()):
            if not isinstance(item, dict):
                continue
            snapshot = root/item['snapshot'] if 'snapshot' in item else manifest.parent/(name+'.txt')
            field(f'matlab/{name}/sha256', snapshot, item.get('sha256'),
                  item.get('bytes'), kind='historical')
            source = item.get('source', item.get('path'))
            if source:
                add(f'matlab/{name}/workspace', source, item.get('sha256'),
                    item.get('bytes'), kind='current_source', stage='workspace')

        if 'baseline_npz_sha256' in document:
            field('baseline_npz_sha256', manifest.parent/'before_outputs.npz',
                  document['baseline_npz_sha256'], kind='historical')
        if 'pyproject_sha256' in document:
            field('pyproject_sha256', root/'pyproject.toml', document['pyproject_sha256'],
                  kind='current_source', stage='packaging')
        if 'sha256' in document and 'source' in document:
            field('sha256', manifest.parent/(Path(document['source']).name+'.txt'),
                  document['sha256'], kind='historical')
            add('workspace', document['source'], document['sha256'], kind='current_source', stage='workspace')

        # Two manifests store records at the root, rather than under a section.
        for name, item in sorted(document.items()):
            if manifest.name == 'module_changes.json' and isinstance(item, dict):
                for key in ('before', 'after'):
                    if key in item:
                        field(f'{name}/{key}', root/'src/hpv/parameters'/name,
                              item[key], kind='current_source', stage=key)
            if manifest.name == 'sources_manifest.json' and isinstance(item, dict):
                field(f'{name}/sha256', manifest.parent/name, item.get('sha256'),
                      item.get('bytes'), kind='historical')
                if item.get('source'):
                    add(f'{name}/workspace', item['source'], item.get('sha256'),
                        kind='current_source', stage='workspace')

        # Follow declared manifest links even when they are missing/invalid.
        for key in ('reference_manifest', 'matlab_manifest'):
            if isinstance(document.get(key), str):
                target = root/document[key] if key == 'matlab_manifest' else manifest.parent/document[key]
                queue.append(target.resolve())
        queue.sort()

        # Account for every SHA-looking leaf, including deliberately non-file AST digests.
        def leaves(value, pointer=''):
            if isinstance(value, dict):
                for key, child in sorted(value.items()):
                    yield from leaves(child, pointer+'/'+key if pointer else key)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    yield from leaves(child, pointer+'/'+str(index))
            elif isinstance(value, str) and _DIGEST.fullmatch(value):
                yield pointer
        for pointer in leaves(document):
            if pointer not in handled:
                group = 'nonfile_digest_fields' if '/canonical_function_signatures/' in pointer else 'unhandled_digest_fields'
                info[group].append(pointer)
        if info['unhandled_digest_fields']:
            info['status'] = 'partial_schema'

    records.sort(key=lambda r: (r['manifest'], r['section'], r['stage'], r['path']))
    coverage.sort(key=lambda r: r['manifest'])
    archived = {r['path'] for r in records if r['kind'] == 'historical'}
    unpinned = sorted(_name(root, p.resolve()) for p in (root/'tests/fixtures').rglob('*')
                      if p.is_file() and '__pycache__' not in p.parts and _name(root, p.resolve()) not in archived)
    return dict(records=records, manifests=coverage, unpinned_files=unpinned,
                unverified_files=[dict(path=p, status='unverified',
                    reason='No expected file digest/size for this archived path in the selected manifests.')
                    for p in unpinned],
                summary=dict(Counter(r['kind']+':'+r['status'] for r in records)),
                scientific_interpretation='File discrepancies alone are not scientific errors.')


# Treat unverifiable archives/schema gaps as failures, never as implicit passes.
def historical_problems(catalog):
    return [r for r in catalog['records'] if r['kind'] in ('historical', 'manifest') and r['status'] != 'passed'] + [
        dict(kind='coverage', **m) for m in catalog['manifests'] if m['unhandled_digest_fields']]


# A read-only CLI exposes every entry, including current-source conflicts and limitations.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--scope', choices=('historical', 'all'), default='all')
    args = parser.parse_args()
    result = collect(args.root)
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2))
    problems = historical_problems(result)
    if args.scope == 'all':
        problems += [r for r in result['records'] if r['kind'] == 'current_source' and r['status'] != 'passed']
    return int(bool(problems))


if __name__ == '__main__':
    raise SystemExit(main())
