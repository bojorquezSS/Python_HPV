"""Registro reproducible B2.3: pruebas focalizadas y diagnóstico H/T de lectura."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


# Carga únicamente utilidades documentales existentes, sin ejecutar sus main.
def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


# Conserva salidas completas nuevas; nunca sobrescribe registros anteriores.
def main():
    if sys.argv[1:] not in ([], ['--final'], ['--verified'], ['--delivery']):
        raise ValueError('Solo se admiten --final, --verified o --delivery como registros adicionales')
    suffix = '_'+sys.argv[1][2:] if sys.argv[1:] else ''
    parser = module(ROOT/'docs/test_separation_2D2A_2026-11-03/validate.py', 'existing_parser_b23')
    groups = [('visibility_tests', ['test_historical_visibility_support']),
              ('compatibility_86', ['test_historical_evidence_protocol', 'test_assertion_mapping',
                'test_documentary_evidence', 'test_integrity_catalog',
                'test_historical_snapshot_integrity', 'test_source_revision_traceability'])]
    stages = []
    for name, modules in groups:
        command = [sys.executable, '-B', str(ROOT/'run_tests.py'), *modules, '-v']
        log = OUT/(name+suffix+'.log')
        start = time.perf_counter()
        print('Iniciando '+name, flush=True)
        process = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        output = process.stdout.decode('utf-8')
        with log.open('xb') as stream:
            stream.write(process.stdout)
        stage = dict(stage=name, command=command, returncode=process.returncode,
                     elapsed_seconds=time.perf_counter()-start, log=log.name,
                     **parser.parse(output))
        stages.append(stage)
        print(json.dumps({k: stage[k] for k in ('stage', 'tests', 'passed', 'returncode')}), flush=True)
    sys.path.insert(0, str(ROOT/'tests'))
    import historical_visibility_support as visibility
    import historical_evidence_protocol as protocol
    reference = visibility.load_reference()
    start = time.perf_counter()
    catalog = reference.catalog
    diagnostic = visibility.evaluate_catalog(catalog, reference)
    repeated = visibility.evaluate_catalog(dict(catalog, instances=list(reversed(catalog['instances']))), reference)
    deterministic = diagnostic == repeated
    purity = not any(name == 'hpv' or name.startswith('hpv.') or name in
        ('historical_assertion_support', 'm03_pilot_support', 'm17_pilot_support', 'numpy') for name in sys.modules)
    archive = json.loads((ROOT/visibility.ARCHIVE).read_text(encoding='utf-8'))
    previous = {r['instance']['id']: r for r in archive['results']}
    discrepancies = []
    for result in diagnostic['results']:
        old = previous[result['legacy_instance_id']]
        status = result['observation']['comparison']['status']
        mapped = {'coincide': 'coincide', 'no_coincide': 'no_coincide', 'no_ejecutado': 'no_evaluada'}
        if mapped.get(old['status']) != status:
            discrepancies.append(dict(legacy_id=result['legacy_instance_id'], previous=old['status'], observed=status))
    with (OUT/('observations'+suffix+'.json')).open('x', encoding='utf-8') as stream:
        json.dump(diagnostic, stream, ensure_ascii=True, indent=2, allow_nan=False)
    inventory = json.loads((Path(tempfile.gettempdir())/'hpv_b23_before.json').read_text(encoding='utf-8'))
    changed = [p for p, h in inventory.items() if not (ROOT/p).is_file()
               or hashlib.sha256((ROOT/p).read_bytes()).hexdigest() != h]
    additions = []
    for folder in ('src', 'tests', 'docs', 'examples'):
        additions.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/folder).rglob('*')
                         if p.is_file() and '__pycache__' not in p.parts
                         and p.relative_to(ROOT).as_posix() not in inventory)
    # Los adaptadores solo se usan después del diagnóstico, para verificar inventarios.
    import m03_pilot_support as m03
    import m17_pilot_support as m17
    base = ROOT/'docs/baseline_tr6_tr8_2026-11-03'
    protected = json.loads((base/'protected_inventory.json').read_text(encoding='utf-8'))
    matching = 0
    recognized = []
    unexpected = []
    for path, expected in protected.items():
        raw = (ROOT/path).read_bytes()
        if hashlib.sha256(raw).hexdigest() == expected:
            matching += 1
        elif path == m03.FILE and hashlib.sha256(m03.verified_original_view(ROOT, raw, expected)).hexdigest() == expected:
            recognized.append(path)
        elif path == m17.FILE and hashlib.sha256(m17.verified_original_view(ROOT, raw, expected)).hexdigest() == expected:
            recognized.append(path)
        else:
            unexpected.append(path)
    baseline = module(base/'baseline.py', 'frozen_inventory_only_b23')
    baseline.verify_inventory(json.loads((base/'manifest.json').read_text(encoding='utf-8')))
    comments_missing = []
    for path in ('tests/historical_visibility_support.py', 'tests/test_historical_visibility_support.py',
                 'docs/test_separation_2D2C_B2_3_2026-11-04/validate.py'):
        text = (ROOT/path).read_text(encoding='utf-8')
        lines = text.splitlines()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not lines[node.lineno-2].lstrip().startswith('#'):
                comments_missing.append(dict(path=path, line=node.lineno, function=node.name))
    success = (all(s['returncode'] == 0 and not s['failures'] and not s['errors'] and not s['skips'] for s in stages)
               and stages[1]['tests'] == 86 and deterministic and purity and not discrepancies
               and not changed and not unexpected and not comments_missing)
    report = dict(environment=dict(python=sys.version, executable=sys.executable, platform=platform.platform()),
        new_code_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ('tests/historical_visibility_support.py', 'tests/test_historical_visibility_support.py',
             'docs/test_separation_2D2C_B2_3_2026-11-04/validate.py')},
        stages=stages, counts=diagnostic['counts'], evaluator_elapsed_seconds=time.perf_counter()-start,
        deterministic=deterministic, evaluator_import_purity=purity, b11_status_differences=discrepancies,
        prior_files_checked=len(inventory), changed_prior_files=changed, additions_at_check=sorted(additions),
        protected_matching=matching, existing_authorized_pilots=recognized, protected_unexpected=unexpected,
        baseline_64_verified=True, comments_missing=comments_missing,
        full_suite_executed=False, numerical_regressions_executed=False,
        historical_checks_resolved=False, exit_policy_integrated=False, validation_success=success)
    with (OUT/('results'+suffix+'.json')).open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
    print(json.dumps(dict(validation_success=success, counts=diagnostic['counts'], changed=changed)), flush=True)
    return int(not success)


if __name__ == '__main__':
    raise SystemExit(main())
