"""Valida M17-B1.3 y conserva la correspondencia histórica de ambos pilotos."""
from collections import Counter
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


# Ejecuta los nueve grupos y distingue fallos de métodos, subpruebas e identidades.
def main():
    spec=importlib.util.spec_from_file_location('existing_parser',ROOT/'docs/test_separation_2D2A_2026-11-03/validate.py')
    parser=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests')]
    import m17_pilot_support as pilot
    import m03_pilot_support as m03
    import historical_assertion_support as historical
    record=pilot.revision()
    execution=pilot.execute_pilot()
    mapping=pilot.compare_execution(execution,record['instances'])
    diagnosis=historical.diagnose(record['instances'])
    agreement={r['path']:r['status'] for r in mapping['rows']}=={r['instance']['path']:r['status'] for r in diagnosis}
    before=historical.read_json(ROOT,'docs/test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json')
    catalog=historical.build_catalog()
    catalog_unchanged=catalog['instances']==before['catalog']['instances'] and historical.diagnose(catalog['instances'])==before['results']
    with (OUT/'pilot_execution.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(execution=execution,mapping=mapping,independent_diagnosis=diagnosis,
            agrees_with_B1_1=agreement,catalog_609_unchanged=catalog_unchanged,
            exceptions=record['exceptions'],excluded_entries=record['excluded_entries'],historical_checks_resolved=False),stream,ensure_ascii=False,indent=2)
    groups=[('m17_tests',['test_m17_pilot','-v']),('m17_isolated',[pilot.METHOD,'-v']),
        ('m03_tests',['test_m03_pilot','-v']),('m03_isolated',[m03.METHOD,'-v']),
        ('mapping_19',['test_assertion_mapping','-v']),('documentary_9',['test_documentary_evidence','-v']),
        ('integrity_traceability_23',['test_integrity_catalog','test_historical_snapshot_integrity','test_source_revision_traceability','-v']),
        ('regressions_49',['test_tr6_tr8_current_baseline','-k','test_regression_','-v']),('full_suite',[])]
    stages=[]
    for name,args in groups:
        command=[sys.executable,'-B',str(ROOT/'run_tests.py'),*args]
        print('Iniciando '+name,flush=True)
        start=time.perf_counter()
        path=OUT/(name+'.log')
        with path.open('xb') as stream:
            process=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
        stage=dict(stage=name,command=command,returncode=process.returncode,
            elapsed_seconds=time.perf_counter()-start,log=path.name,**parser.parse(path.read_text(encoding='utf-8')))
        stages.append(stage)
        print(json.dumps({k:stage[k] for k in ('stage','tests','passed','failed_methods','returncode','elapsed_seconds')}),flush=True)
    old=historical.read_json(ROOT,'docs/test_separation_2D2C_B1_2_2026-11-04/results.json')['stages'][-1]
    full=stages[-1]
    old_records={r['id']:r for r in old['failures']}
    current={r['id']:r for r in full['failures']}
    non_m17=[dict(id=r['id'],persistent=r['id'] in current,
        same_assertion_message=r['id'] in current and current[r['id']]['assertion_message']==r['assertion_message']) for r in old['failures'] if r['parent']!=pilot.METHOD]
    expected_subtests={r['subtest_id'] for r in mapping['rows'] if r['status']=='no_coincide'}
    current_m17={r['id'] for r in full['failures'] if r['parent']==pilot.METHOD}
    current_m03={r['id'] for r in full['failures'] if r['parent']==m03.METHOD}
    old_m03={r['id'] for r in old['failures'] if r['parent']==m03.METHOD}
    original=historical.read_json(ROOT,'docs/test_separation_2D2C_B1_1_2026-11-04/results.json')['stages'][-1]
    original_links=[]
    for prior in original['failures']:
        matches=[r for r in full['failures'] if r['parent']==prior['parent']] if prior['parent'] in (pilot.METHOD,m03.METHOD) else [current[prior['id']]] if prior['id'] in current else []
        original_links.append(dict(original_id=prior['id'],current_ids=[r['id'] for r in matches],persistent=bool(matches),
            same_original_message=any(r['assertion_message']==prior['assertion_message'] for r in matches),resolved=False))
    foreign={r['id'] for r in full['failures'] if r['parent']!=pilot.METHOD}-set(old_records)
    inventory=historical.read_json(Path(tempfile.gettempdir()),'hpv_b13_before.json')
    changes={p:dict(before=h,after=pilot.digest((ROOT/p).read_bytes()) if (ROOT/p).is_file() else None)
        for p,h in inventory.items() if not (ROOT/p).is_file() or pilot.digest((ROOT/p).read_bytes())!=h}
    allowed={pilot.FILE,'tests/historical_assertion_support.py','tests/test_m03_pilot.py'}
    support=pilot.verified_previous_support(ROOT,(ROOT/'tests/historical_assertion_support.py').read_bytes())
    support_exact=support==(ROOT/record['previous_support']).read_bytes()
    old_m03_test=(ROOT/record['previous_m03_test']).read_bytes()
    m03_test_exact=(ROOT/'tests/test_m03_pilot.py').read_bytes()==pilot.extended_m03_test_bytes(old_m03_test)
    m03_record=m03.revision()
    m03_raw=(ROOT/m03_record['file']).read_bytes()
    m03_unchanged=pilot.digest(m03_raw)==inventory[m03_record['file']] and m03.verified_original_view(ROOT,m03_raw,m03_record['original_file_sha256'])==(ROOT/m03_record['original_file']).read_bytes()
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
        elif path==m03_record['file'] and pilot.digest(m03.verified_original_view(ROOT,raw,expected))==expected:
            protected_authorized.append(path)
        else:
            protected_unexpected.append(path)
    spec=importlib.util.spec_from_file_location('baseline_inventory_only',base/'baseline.py')
    frozen=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    frozen.verify_inventory(historical.read_json(base,'manifest.json'))
    expected=(agreement and catalog_unchanged and not mapping['problems'] and not catalog['static_problems'] and not catalog['catalog_errors']
        and set(changes)==allowed and support_exact and m03_test_exact and m03_unchanged and not protected_unexpected
        and [s['tests'] for s in stages]==[14,1,12,1,19,9,23,49,494]
        and all(s['returncode']==0 and not s['failures'] and not s['errors'] and not s['skips'] for s in stages if s['stage'] not in ('m17_isolated','m03_isolated','full_suite'))
        and len(stages[1]['failures'])==27 and len(stages[3]['failures'])==21
        and all(s['returncode']==1 and not s['errors'] and not s['skips'] for s in (stages[1],stages[3],full))
        and {r['id'] for r in stages[1]['failures']}==expected_subtests and current_m17==expected_subtests and current_m03==old_m03
        and len(full['failures'])==72 and full['failed_methods']==18 and not foreign
        and len(non_m17)==45 and all(r['persistent'] and r['same_assertion_message'] for r in non_m17)
        and len(original_links)==26 and all(r['persistent'] and r['same_original_message'] for r in original_links))
    report=dict(environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),date='2026-11-04',timezone='America/Hermosillo'),
        stages=stages,comparison_B1_2_non_M17=non_m17,original_26_links=original_links,
        M17_subtest_ids=sorted(current_m17),M03_subtest_ids=sorted(current_m03),unexpected_failures_outside_M17=sorted(foreign),
        actual_diagnosis_agreement=agreement,catalog_609_unchanged=catalog_unchanged,M03_unchanged=m03_unchanged,
        prior_files_checked=len(inventory),changed_prior_files=changes,support_change_exact=support_exact,M03_test_extension_exact=m03_test_exact,
        protected_inventory_total=len(protected),protected_unchanged=protected_unchanged,protected_authorized_changes=protected_authorized,
        protected_unexpected_changes=protected_unexpected,baseline_inventory_verified=True,expected_change_only=expected,historical_checks_resolved=False)
    with (OUT/'results.json').open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(dict(expected_change_only=expected,raw_failures=len(full['failures']),historical_ids=len(original_links),changes=sorted(changes))),flush=True)
    return int(not expected)


if __name__=='__main__':
    raise SystemExit(main())
