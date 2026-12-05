"""Valida M03-B1.2, conserva fallos originales y distingue nuevas subpruebas."""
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


# Ejecuta las siete validaciones y verifica integridad con dos cambios autorizados.
def main():
    spec=importlib.util.spec_from_file_location('existing_parser',ROOT/'docs/test_separation_2D2A_2026-11-03/validate.py')
    parser=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests')]
    import m03_pilot_support as pilot
    import historical_assertion_support as historical
    record=pilot.revision()
    execution=pilot.execute_pilot()
    mapping=pilot.compare_execution(execution,record['instances'])
    diagnosis=historical.diagnose(record['instances'])
    real={r['path']:r['status'] for r in mapping['rows']}
    independent={r['instance']['path']:r['status'] for r in diagnosis}
    agreement=real==independent and real=={r['path']:r['status'] for r in record['original_outcomes']}
    with (OUT/'pilot_execution.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(execution=execution,mapping=mapping,independent_diagnosis=diagnosis,
            agrees_with_B1_1=agreement,historical_checks_resolved=False),stream,ensure_ascii=False,indent=2)
    stages=[]
    groups=[('pilot_tests',['test_m03_pilot','-v']),
        ('m03_isolated',[pilot.METHOD,'-v']),
        ('mapping_19',['test_assertion_mapping','-v']),
        ('documentary_9',['test_documentary_evidence','-v']),
        ('integrity_traceability_23',['test_integrity_catalog','test_historical_snapshot_integrity','test_source_revision_traceability','-v']),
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
    old=historical.read_json(ROOT,'docs/test_separation_2D2C_B1_1_2026-11-04/results.json')['stages'][-1]
    previous={r['id']:r for r in old['failures']}
    full=stages[-1]
    current={r['id']:r for r in full['failures']}
    expected_subtests={r['subtest_id'] for r in mapping['rows'] if r['status']=='no_coincide'}
    comparisons=[]
    for key,prior in previous.items():
        matches=[r for r in full['failures'] if r['parent']==pilot.METHOD] if prior['parent']==pilot.METHOD else [current[key]] if key in current else []
        comparisons.append(dict(original_id=key,current_ids=[r['id'] for r in matches],persistent=bool(matches),
            same_assertion_message=any(r['assertion_message']==prior['assertion_message'] for r in matches),
            treatment='M03.a: expansión 1→21 subpruebas' if prior['parent']==pilot.METHOD else 'sin cambio',resolved=False))
    foreign={r['id'] for r in full['failures'] if r['parent']!=pilot.METHOD}-set(previous)
    current_m03={r['id'] for r in full['failures'] if r['parent']==pilot.METHOD}
    isolated=stages[1]
    inventory=historical.read_json(Path(tempfile.gettempdir()),'hpv_b12_before.json')
    changes={p:dict(before=h,after=pilot.digest((ROOT/p).read_bytes()) if (ROOT/p).is_file() else None)
        for p,h in inventory.items() if not (ROOT/p).is_file() or pilot.digest((ROOT/p).read_bytes())!=h}
    allowed={pilot.FILE,'tests/historical_assertion_support.py'}
    original=pilot.verified_original_view(ROOT,(ROOT/pilot.FILE).read_bytes(),record['original_file_sha256'])
    expected_support=(ROOT/record['original_support']).read_bytes()
    old_block=b"            if hashlib.sha256(raw).hexdigest() != method['file_sha256']:"
    new_block=b"            if method['file']=='tests/test_initial_conditions_reorganization.py' and hashlib.sha256(raw).hexdigest()!=method['file_sha256']:\n                from m03_pilot_support import verified_original_view\n                raw=verified_original_view(root,raw,method['file_sha256'])\n"+old_block
    expected_support=expected_support.replace(old_block,new_block,1).replace(b'except (OSError, SyntaxError, StopIteration) as exc:',b'except (OSError, SyntaxError, StopIteration, ValueError) as exc:',1)
    support_exact=(ROOT/'tests/historical_assertion_support.py').read_bytes()==expected_support
    base=ROOT/'docs/baseline_tr6_tr8_2026-11-03'
    protected=historical.read_json(base,'protected_inventory.json')
    protected_unchanged=0
    protected_authorized=[]
    protected_unexpected=[]
    for path,expected in protected.items():
        raw=(ROOT/path).read_bytes()
        if pilot.digest(raw)==expected:
            protected_unchanged+=1
        elif path==pilot.FILE and pilot.digest(pilot.verified_original_view(ROOT,raw,expected))==expected:
            protected_authorized.append(path)
        else:
            protected_unexpected.append(path)
    spec=importlib.util.spec_from_file_location('baseline_inventory_only',base/'baseline.py')
    frozen=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    frozen.verify_inventory(historical.read_json(base,'manifest.json'))
    expected=(agreement and not mapping['problems'] and support_exact and set(changes)==allowed
        and not protected_unexpected and [s['tests'] for s in stages]==[12,1,19,9,23,49,480]
        and all(s['returncode']==0 and not s['failures'] and not s['errors'] and not s['skips'] for s in stages if s['stage'] not in ('m03_isolated','full_suite'))
        and isolated['returncode']==1 and len(isolated['failures'])==21 and not isolated['errors'] and not isolated['skips']
        and {r['id'] for r in isolated['failures']}==expected_subtests
        and full['returncode']==1 and len(full['failures'])==46 and full['failed_methods']==18
        and current_m03==expected_subtests and not foreign and not full['errors'] and not full['skips']
        and len(comparisons)==26 and all(r['persistent'] and r['same_assertion_message'] for r in comparisons))
    report=dict(environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),date='2026-11-04',timezone='America/Hermosillo'),
        stages=stages,comparison_B1_1=comparisons,M03_subtest_ids=sorted(current_m03),
        unexpected_failure_ids_outside_M03=sorted(foreign),M03_instances=22,M03_matching=1,M03_discrepant=21,
        actual_diagnosis_agreement=agreement,prior_files_checked=len(inventory),changed_prior_files=changes,
        support_change_exact=support_exact,protected_inventory_total=len(protected),protected_unchanged=protected_unchanged,
        protected_authorized_changes=protected_authorized,protected_unexpected_changes=protected_unexpected,
        baseline_inventory_verified=True,expected_change_only=expected,historical_checks_resolved=False)
    with (OUT/'results.json').open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(dict(expected_change_only=expected,raw_failures=len(full['failures']),historical_ids=len(comparisons),changes=sorted(changes))),flush=True)
    return int(not expected)


if __name__=='__main__':
    raise SystemExit(main())
