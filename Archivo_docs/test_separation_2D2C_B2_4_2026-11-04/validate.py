"""Registro de B2.4: contratos F independientes y compatibilidad focalizada."""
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


# Importa utilidades documentales sin ejecutar sus comandos principales.
def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


# Conserva nuevas salidas completas y distingue pruebas del mecanismo de contratos F.
def main():
    parser = module(ROOT/'docs/test_separation_2D2A_2026-11-03/validate.py', 'existing_parser_b24')
    stages = []
    for name, modules in [('functional_tests', ['test_historical_functional_complements']),
            ('compatibility_111', ['test_historical_visibility_support', 'test_historical_evidence_protocol',
                'test_assertion_mapping', 'test_documentary_evidence', 'test_integrity_catalog',
                'test_historical_snapshot_integrity', 'test_source_revision_traceability'])]:
        command = [sys.executable, '-B', str(ROOT/'run_tests.py'), *modules, '-v']
        print('Iniciando '+name, flush=True)
        start = time.perf_counter()
        process = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        output = process.stdout.decode('utf-8')
        with (OUT/(name+'.log')).open('xb') as stream:
            stream.write(process.stdout)
        stage = dict(stage=name, command=command, returncode=process.returncode,
            elapsed_seconds=time.perf_counter()-start, log=name+'.log', **parser.parse(output))
        stages.append(stage)
        print(json.dumps({k:stage[k] for k in ('stage', 'tests', 'passed', 'returncode')}), flush=True)
    sys.path.insert(0, str(ROOT/'tests'))
    import test_historical_functional_complements as functional
    start = time.perf_counter()
    diagnostic = functional.evaluate_functional()
    repeated = functional.evaluate_functional()
    deterministic = diagnostic == repeated
    with (OUT/'functional_observations.json').open('x', encoding='utf-8') as stream:
        json.dump(diagnostic, stream, ensure_ascii=True, indent=2, allow_nan=False)
    before = json.loads((Path(tempfile.gettempdir())/'hpv_b24_before.json').read_text(encoding='utf-8'))
    changed = [p for p,h in before.items() if not (ROOT/p).is_file()
               or hashlib.sha256((ROOT/p).read_bytes()).hexdigest() != h]
    additions = sorted(p.relative_to(ROOT).as_posix() for folder in ('src','tests','docs','examples')
        for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts
        and p.relative_to(ROOT).as_posix() not in before)
    import m03_pilot_support as m03
    import m17_pilot_support as m17
    base = ROOT/'docs/baseline_tr6_tr8_2026-11-03'
    protected = json.loads((base/'protected_inventory.json').read_text(encoding='utf-8'))
    matching, recognized, unexpected = 0, [], []
    for path, expected in protected.items():
        raw = (ROOT/path).read_bytes()
        if hashlib.sha256(raw).hexdigest() == expected:
            matching += 1
        elif path == m03.FILE and hashlib.sha256(m03.verified_original_view(ROOT,raw,expected)).hexdigest() == expected:
            recognized.append(path)
        elif path == m17.FILE and hashlib.sha256(m17.verified_original_view(ROOT,raw,expected)).hexdigest() == expected:
            recognized.append(path)
        else:
            unexpected.append(path)
    baseline = module(base/'baseline.py', 'frozen_inventory_only_b24')
    baseline.verify_inventory(json.loads((base/'manifest.json').read_text(encoding='utf-8')))
    comments_missing = []
    for path in ('tests/test_historical_functional_complements.py',
                 'docs/test_separation_2D2C_B2_4_2026-11-04/validate.py'):
        text = (ROOT/path).read_text(encoding='utf-8')
        lines = text.splitlines()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not lines[node.lineno-2].lstrip().startswith('#'):
                comments_missing.append(dict(path=path, function=node.name, line=node.lineno))
    mechanism_success = (all(s['returncode'] == 0 and not s['failures'] and not s['errors'] and not s['skips'] for s in stages)
        and [s['tests'] for s in stages] == [14,111] and deterministic
        and not changed and not unexpected and not comments_missing)
    report = dict(environment=dict(python=sys.version, executable=sys.executable, platform=platform.platform(),
                                    numpy=functional.np.__version__),
        stages=stages, functional_counts=diagnostic['counts'], deterministic=deterministic,
        post_tests_elapsed_seconds=time.perf_counter()-start,
        prior_files_checked=len(before), changed_prior_files=changed, additions_at_check=additions,
        protected_matching=matching, existing_authorized_pilots=recognized, protected_unexpected=unexpected,
        baseline_64_verified=True, comments_missing=comments_missing,
        new_code_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ('tests/test_historical_functional_complements.py',
             'docs/test_separation_2D2C_B2_4_2026-11-04/validate.py')},
        historical_namespace_in_sys_modules='_pei1_r4_isolated' in sys.modules,
        historical_checks_resolved=False, historical_continuity_claim=False,
        full_suite_executed=False, numerical_regressions_executed=False, B2_5_implemented=False,
        mechanism_validation_success=mechanism_success,
        contracts_all_evaluated=diagnostic['counts']['execution']=={'completada':21},
        contracts_all_match=diagnostic['counts']['comparison']=={'coincide':21})
    with (OUT/'results.json').open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
    print(json.dumps(dict(mechanism_validation_success=mechanism_success,
                         functional_counts=diagnostic['counts'], changed=changed)), flush=True)
    # Este retorno describe el registrador de pruebas, no una política PEI global.
    return int(not mechanism_success)


if __name__ == '__main__':
    raise SystemExit(main())
