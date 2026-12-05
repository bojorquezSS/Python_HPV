"""Validación B1.1 con logs nuevos; conserva todos los fallos históricos."""
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]


# Ejecuta los comandos autorizados y compara identificadores y mensajes con B0.
def main():
    spec=importlib.util.spec_from_file_location('existing_result_parser',ROOT/'docs/test_separation_2D2A_2026-11-03/validate.py')
    parser=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    sys.path.insert(0,str(ROOT/'tests'))
    import historical_assertion_support as support
    catalog=support.build_catalog()
    diagnostic=support.diagnose(catalog['instances'])
    repeat=support.build_catalog()
    deterministic=catalog==repeat and diagnostic==support.diagnose(list(reversed(repeat['instances'])))
    with (OUT/'mapping_diagnostics.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(catalog=catalog,results=diagnostic,counts=dict(Counter(r['status'] for r in diagnostic)),
            deterministic=deterministic,historical_checks_resolved=False),stream,ensure_ascii=False,indent=2,sort_keys=True)
    stages=[]
    groups=[('assertion_mapping',['test_assertion_mapping','-v']),
            ('integrity_traceability_documentary_32',['test_integrity_catalog','test_historical_snapshot_integrity','test_source_revision_traceability','test_documentary_evidence','-v']),
            ('regressions_49',['test_tr6_tr8_current_baseline','-k','test_regression_','-v']),
            ('full_suite',[])]
    for name,args in groups:
        command=[sys.executable,'-B',str(ROOT/'run_tests.py'),*args]
        print('Iniciando '+name,flush=True)
        start=time.perf_counter()
        path=OUT/(name+'.log')
        with path.open('xb') as stream:
            result=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
        stage=dict(stage=name,command=command,returncode=result.returncode,
            elapsed_seconds=time.perf_counter()-start,log=path.name,**parser.parse(path.read_text(encoding='utf-8')))
        stages.append(stage)
        print(json.dumps({k:stage[k] for k in ('stage','tests','passed','failed_methods','returncode','elapsed_seconds')}),flush=True)
    old=support.read_json(ROOT,'docs/test_separation_2D2C_B0_2026-11-03/results.json')['stages'][-1]
    previous={r['id']:r for r in old['failures']}
    current={r['id']:r for r in stages[-1]['failures']}
    comparison=[dict(id=k,persistent=k in current,
        same_assertion_message=k in current and current[k]['assertion_message']==v['assertion_message'],resolved=False) for k,v in previous.items()]
    inventory=json.loads((Path(tempfile.gettempdir())/'hpv_b11_before.json').read_text(encoding='utf-8'))
    changed=[p for p,h in inventory.items() if not (ROOT/p).is_file() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
    base=ROOT/'docs/baseline_tr6_tr8_2026-11-03'
    spec=importlib.util.spec_from_file_location('frozen_inventory_checks_only',base/'baseline.py')
    frozen=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    frozen.check_protected(support.read_json(base,'protected_inventory.json'))
    frozen.verify_inventory(support.read_json(base,'manifest.json'))
    expected=(all(s['returncode']==0 and not s['failures'] and not s['errors'] and not s['skips'] for s in stages[:-1])
        and [s['tests'] for s in stages]==[19,32,49,468] and stages[-1]['returncode']==1
        and len(comparison)==26 and set(current)==set(previous)
        and all(r['persistent'] and r['same_assertion_message'] for r in comparison)
        and not stages[-1]['errors'] and not stages[-1]['skips'] and not changed
        and deterministic and not catalog['catalog_errors'] and not catalog['static_problems'])
    report=dict(environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
        date='2026-11-04',timezone='America/Hermosillo'),stages=stages,comparison_B0=comparison,
        new_failure_ids=sorted(set(current)-set(previous)),removed_failure_ids=sorted(set(previous)-set(current)),
        counts=dict(Counter(r['status'] for r in diagnostic)),static_points=len(catalog['points']),instances=len(diagnostic),
        deterministic=deterministic,prior_files_checked=len(inventory),changed_prior_files=changed,
        protected_inventory_verified=True,baseline_inventory_verified=True,expected_change_only=expected,
        historical_checks_resolved=False)
    with (OUT/'results.json').open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(dict(expected_change_only=expected,changed_files=changed,historical_records=len(current))),flush=True)
    return int(not expected)


if __name__=='__main__':
    raise SystemExit(main())
