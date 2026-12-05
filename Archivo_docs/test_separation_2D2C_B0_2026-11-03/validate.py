"""Validación B0; solo escribe registros nuevos en este directorio."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


# Ejecuta los grupos autorizados y conserva íntegros los resultados y discrepancias.
def main():
    spec = importlib.util.spec_from_file_location('prior_encoding_validation', ROOT / 'docs/test_separation_2D2A_2026-11-03/validate.py')
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    groups = [('documentary', ['test_documentary_evidence', '-v']),
              ('integrity_traceability_23', ['test_integrity_catalog', 'test_historical_snapshot_integrity', 'test_source_revision_traceability', '-v']),
              ('separation_86', ['test_integrity_catalog', 'test_historical_snapshot_integrity', 'test_source_revision_traceability', 'test_baseline_package_integrity', 'test_tr6_tr8_current_baseline', 'test_tr6_tr8_scientific_contracts', '-v']),
              ('full_suite', [])]
    stages = []
    for name, args in groups:
        command = [sys.executable, '-B', str(ROOT / 'run_tests.py'), *args]
        started = time.perf_counter()
        print('Iniciando ' + name, flush=True)
        log = OUT / (name + '.log')
        with log.open('xb') as stream:
            process = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        stage = dict(stage=name, command=command, returncode=process.returncode,
                     elapsed_seconds=time.perf_counter()-started, log=log.name,
                     **prior.parse(log.read_text(encoding='utf-8')))
        stages.append(stage)
        print(json.dumps({k: stage[k] for k in ('stage', 'tests', 'passed', 'failed_methods', 'returncode', 'elapsed_seconds')}), flush=True)
    previous = json.loads((ROOT / 'docs/test_separation_2D2A_2026-11-03/results.json').read_text(encoding='utf-8'))['stages'][-1]
    old = {r['id']: r for r in previous['failures']}
    current = {r['id']: r for r in stages[-1]['failures']}
    comparison = [dict(id=key, persistent=key in current,
                       same_assertion_message=key in current and current[key]['assertion_message']==value['assertion_message'],
                       resolved=False) for key, value in old.items()]
    inventory = json.loads((Path(tempfile.gettempdir()) / 'hpv_b0_before.json').read_text(encoding='utf-8'))
    changed = [p for p, digest in inventory.items() if not (ROOT/p).is_file() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=digest]
    index = json.loads((ROOT / 'tests/fixtures/revision_evidence/index.v1.json').read_text(encoding='utf-8'))
    origins = [dict(id=e['id'], unchanged=hashlib.sha256((ROOT/e['original_location']).read_bytes()).hexdigest()==e['origin_sha256']) for e in index['entries']]
    base = ROOT / 'docs/baseline_tr6_tr8_2026-11-03'
    spec = importlib.util.spec_from_file_location('baseline_inventory_only', base/'baseline.py')
    baseline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    baseline.check_protected(json.loads((base/'protected_inventory.json').read_text(encoding='utf-8')))
    baseline.verify_inventory(json.loads((base/'manifest.json').read_text(encoding='utf-8')))
    additions = []
    for directory in ('src', 'tests', 'docs', 'examples'):
        additions.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.relative_to(ROOT).as_posix() not in inventory)
    expected = (all(s['returncode']==0 and not s['failures'] and not s['errors'] and not s['skips'] for s in stages[:-1])
                and [s['tests'] for s in stages]==[9, 23, 86, 449]
                and stages[-1]['returncode']==1 and len(current)==26 and len(comparison)==26
                and all(r['persistent'] and r['same_assertion_message'] for r in comparison)
                and not (set(current)-set(old)) and not stages[-1]['errors'] and not stages[-1]['skips']
                and not changed and all(r['unchanged'] for r in origins))
    result = dict(environment=dict(python=sys.version, executable=sys.executable, platform=platform.platform(),
                                   timezone='America/Hermosillo', client_date='2026-11-04'),
                  discovery='run_tests.py -> unittest discover -s tests -p test*.py -v; sin filtros ni failfast',
                  stages=stages, comparison_2D2A=comparison, new_failure_ids=sorted(set(current)-set(old)),
                  prior_files_checked=len(inventory), changed_prior_files=changed, origin_integrity=origins,
                  protected_inventory_verified=True, baseline_inventory_verified=True, additions=sorted(additions),
                  expected_change_only=expected, historical_checks_resolved=False)
    with (OUT/'results.json').open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
    print(json.dumps(dict(expected_change_only=expected, changed=changed, historical_records=len(current))), flush=True)
    return int(not expected)


if __name__ == '__main__':
    raise SystemExit(main())
