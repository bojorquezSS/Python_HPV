"""Validación B2.2: núcleo de datos y compatibilidad focalizada; sin suite general."""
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

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]


# Registra pruebas y metadatos sin generar nuevos esperados ni ejecutar simulaciones.
def main():
    if sys.argv[1:] not in ([],['--verified'],['--final']):
        raise ValueError('Only --verified or --final is supported by this validation recorder')
    suffix=('_verified' if sys.argv[1:]==['--verified'] else '_final') if sys.argv[1:] else ''
    spec=importlib.util.spec_from_file_location('existing_result_parser',ROOT/'docs/test_separation_2D2A_2026-11-03/validate.py')
    parser=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    sys.path.insert(0,str(ROOT/'tests'))
    import historical_evidence_protocol as protocol
    archive=protocol.loads_document((ROOT/'docs/test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json').read_bytes())['catalog']
    comparison=protocol.loads_document((ROOT/protocol.COMPARISON_PATH).read_bytes())
    converted=protocol.from_b11(archive,comparison)
    errors=protocol.validate_catalog(converted,expected_counts=(55,609,26))
    purity=not any(n in sys.modules for n in ('historical_assertion_support','m03_pilot_support','m17_pilot_support','integrity_catalog','numpy','hpv'))
    vectors=dict(canonical_utf8=protocol.canonical_bytes({'z':True,'a':'\u00f1'}).decode('ascii'),
        typed_numbers=protocol.typed_value([1,1.0,-0.0]),
        example_instance_ids=[dict(point=e['point_id'],legacy_id=e['legacy_instance_id'],pei_id=protocol.instance_id(e))
                              for e in [next(e for e in converted['instances'] if e['point_id']==p) for p in ('M03.a','M17.a','M04.c')]])
    new_count=sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(ast.parse((ROOT/'tests/test_historical_evidence_protocol.py').read_bytes())))
    groups=[('protocol_tests',['test_historical_evidence_protocol','-v']),
        ('compatibility_51',['test_assertion_mapping','test_documentary_evidence','test_integrity_catalog','test_historical_snapshot_integrity','test_source_revision_traceability','-v'])]
    stages=[]
    for name,args in groups:
        command=[sys.executable,'-B',str(ROOT/'run_tests.py'),*args]
        print('Iniciando '+name,flush=True)
        start=time.perf_counter()
        log=OUT/(name+suffix+'.log')
        with log.open('xb') as stream:
            process=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
        stage=dict(stage=name,command=command,returncode=process.returncode,elapsed_seconds=time.perf_counter()-start,
            log=log.name,**parser.parse(log.read_text(encoding='utf-8')))
        stages.append(stage)
        print(json.dumps({k:stage[k] for k in ('stage','tests','passed','failed_methods','returncode','elapsed_seconds')}),flush=True)
    inventory=json.loads((Path(tempfile.gettempdir())/'hpv_b22_before.json').read_text(encoding='utf-8'))
    changed=[p for p,h in inventory.items() if not (ROOT/p).is_file() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
    import m03_pilot_support as m03
    import m17_pilot_support as m17
    base=ROOT/'docs/baseline_tr6_tr8_2026-11-03'
    protected=json.loads((base/'protected_inventory.json').read_text(encoding='utf-8'))
    matching=0; recognized=[]; unexpected=[]
    for path,expected in protected.items():
        raw=(ROOT/path).read_bytes()
        if hashlib.sha256(raw).hexdigest()==expected: matching+=1
        elif path==m03.FILE and hashlib.sha256(m03.verified_original_view(ROOT,raw,expected)).hexdigest()==expected: recognized.append(path)
        elif path==m17.FILE and hashlib.sha256(m17.verified_original_view(ROOT,raw,expected)).hexdigest()==expected: recognized.append(path)
        else: unexpected.append(path)
    spec=importlib.util.spec_from_file_location('frozen_inventory_only',base/'baseline.py')
    baseline=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    baseline.verify_inventory(json.loads((base/'manifest.json').read_text(encoding='utf-8')))
    success=(purity and not errors and not changed and not unexpected
        and [s['tests'] for s in stages]==[new_count,51]
        and all(s['returncode']==0 and not s['failures'] and not s['errors'] and not s['skips'] for s in stages))
    report=dict(environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),date='2026-11-04',timezone='America/Hermosillo'),
        stages=stages,data_compatibility=dict(points=len(converted['points']),instances=len(converted['instances']),historical_ids=len(converted['historical_links']),
            unique_pei_ids=len({protocol.instance_id(e) for e in converted['instances']}),validation_issues=errors,
            canonical_catalog_sha256=hashlib.sha256(protocol.canonical_bytes(converted)).hexdigest(),vectors=vectors),
        core_import_purity=purity,prior_files_checked=len(inventory),changed_prior_files=changed,
        protected_matching=matching,existing_authorized_pilots=recognized,protected_unexpected=unexpected,baseline_64_verified=True,
        full_suite_executed=False,numerical_regressions_executed=False,exit_policy_integrated=False,historical_checks_resolved=False,validation_success=success)
    with (OUT/('results'+suffix+'.json')).open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(dict(validation_success=success,new_tests=new_count,compatibility_tests=51,changed=changed)),flush=True)
    return int(not success)


if __name__=='__main__':
    raise SystemExit(main())
