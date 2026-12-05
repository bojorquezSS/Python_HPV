"""Validación B2.5: pruebas nuevas, compatibilidad, suite, 49 regresiones y PEI."""
import ast
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import time

DOC=Path(__file__).resolve().parent
OUT=DOC
ROOT=DOC.parents[1]


# Carga utilidades documentales de lectura sin ejecutar sus main.
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


# Captura salida completa antes de guardarla; ninguna salida anterior se sobrescribe.
def execute(name,arguments,parser=None):
    command=[sys.executable,'-B','-X','utf8',*map(str,arguments)]
    print('Iniciando '+name,flush=True)
    start=time.perf_counter()
    process=subprocess.run(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    output=process.stdout.decode('utf-8')
    with (OUT/(name+'.log')).open('xb') as stream:
        stream.write(process.stdout)
    stage=dict(stage=name,command=command,returncode=process.returncode,
               elapsed_seconds=time.perf_counter()-start,log=name+'.log')
    if parser:
        normalized=output.replace('\r\n','\n').replace('\r','\n')
        stage.update(parser.parse(normalized))
        stage['passed_ids']=re.findall(r'^\w+ \(([^)]+)\) \.\.\. ok$',normalized,re.M)
    print(json.dumps({k:stage[k] for k in ('stage','returncode','elapsed_seconds','tests','passed','failed_methods') if k in stage}),flush=True)
    return stage


# Ejecuta todos los grupos autorizados y separa fallos de suite, PEI e integridad.
def main():
    global OUT
    if sys.argv[1:] not in ([],['--final']):
        raise ValueError('Solo se permite --final para conservar otro registro completo')
    if sys.argv[1:]:
        OUT=DOC/'final'
        OUT.mkdir(exist_ok=False)
    parser=module(ROOT/'docs/test_separation_2D2A_2026-11-03/validate.py','existing_parser_b25')
    groups=[('integration_tests',[ROOT/'run_tests.py','test_pei1_integration','-v']),
        ('compatibility_125',[ROOT/'run_tests.py','test_historical_functional_complements',
            'test_historical_visibility_support','test_historical_evidence_protocol','test_assertion_mapping',
            'test_documentary_evidence','test_integrity_catalog','test_historical_snapshot_integrity',
            'test_source_revision_traceability','-v']),('full_suite',[ROOT/'run_tests.py']),
        ('regressions_49',[DOC/'regressions.py','--report',OUT/'regression_results.json'])]
    stages=[execute(name,args,parser) for name,args in groups]
    diagnostic=execute('pei_diagnostic',[ROOT/'tests/pei1_diagnostic.py','--output',OUT/'pei_diagnostic.json'])
    data=json.loads((OUT/'pei_diagnostic.json').read_text(encoding='utf-8'))
    regressions=json.loads((OUT/'regression_results.json').read_text(encoding='utf-8'))
    old=json.loads((ROOT/'docs/test_separation_2D2C_B1_3_2026-11-04/results.json').read_text(encoding='utf-8'))
    previous=next(s for s in old['stages'] if s['stage']=='full_suite')
    current=stages[2]
    old_by_id={r['id']:r for r in previous['failures']}
    current_by_id={r['id']:r for r in current['failures']}
    original=json.loads((ROOT/'docs/test_separation_2D1_2026-11-03/comparison.json').read_text(encoding='utf-8'))
    links=[]
    for record in original['records']:
        parent=next(m['id'] for m in original['methods'] if record['number'] in m['original_record_numbers'])
        actual=[r for r in current['failures'] if r['parent']==parent]
        same_id=current_by_id.get(record['original_id'])
        links.append(dict(number=record['number'],original_id=record['original_id'],parent=parent,
            parent_still_fails=bool(actual),exact_original_id_still_present=same_id is not None,
            current_parent_failure_ids=[r['id'] for r in actual],
            original_assertion_message=record.get('old_assertion_message'),
            current_exact_message=same_id.get('assertion_message') if same_id else None,resolved=False))
    comparison=dict(previous_tests=previous['tests'],previous_passed=previous['passed'],
        current_tests=current['tests'],current_passed=current['passed'],
        added_methods=current['tests']-previous['tests'],
        expected_added_by_stage=dict(B2_2=35,B2_3=25,B2_4=14,B2_5=28),
        new_failure_ids=sorted(set(current_by_id)-set(old_by_id)),
        missing_previous_failure_ids=sorted(set(old_by_id)-set(current_by_id)),
        changed_assertion_messages=[key for key in sorted(set(old_by_id)&set(current_by_id))
            if old_by_id[key].get('assertion_message')!=current_by_id[key].get('assertion_message')],
        original_26=links)
    with (OUT/'comparison.json').open('x',encoding='utf-8') as stream:
        json.dump(comparison,stream,ensure_ascii=False,indent=2,allow_nan=False)
    before=json.loads((Path(tempfile.gettempdir())/'hpv_b25_before.json').read_text(encoding='utf-8'))
    changed=[path for path,expected in before.items() if not (ROOT/path).is_file()
             or hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=expected]
    additions=sorted(p.relative_to(ROOT).as_posix() for folder in ('src','tests','docs','examples')
        for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts
        and p.relative_to(ROOT).as_posix() not in before)
    sys.path.insert(0,str(ROOT/'tests'))
    import m03_pilot_support as m03
    import m17_pilot_support as m17
    base=ROOT/'docs/baseline_tr6_tr8_2026-11-03'
    protected=json.loads((base/'protected_inventory.json').read_text(encoding='utf-8'))
    matching,recognized,unexpected=0,[],[]
    for path,expected in protected.items():
        raw=(ROOT/path).read_bytes()
        if hashlib.sha256(raw).hexdigest()==expected: matching+=1
        elif path==m03.FILE and hashlib.sha256(m03.verified_original_view(ROOT,raw,expected)).hexdigest()==expected: recognized.append(path)
        elif path==m17.FILE and hashlib.sha256(m17.verified_original_view(ROOT,raw,expected)).hexdigest()==expected: recognized.append(path)
        else: unexpected.append(path)
    baseline=module(base/'baseline.py','frozen_inventory_only_b25')
    baseline.verify_inventory(json.loads((base/'manifest.json').read_text(encoding='utf-8')))
    paths=['tests/pei1_diagnostic.py','tests/test_pei1_integration.py',
           'docs/test_separation_2D2C_B2_5_2026-11-04/validate.py',
           'docs/test_separation_2D2C_B2_5_2026-11-04/regressions.py']
    missing_comments=[]
    for path in paths:
        text=(ROOT/path).read_text(encoding='utf-8');lines=text.splitlines()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and not lines[node.lineno-2].lstrip().startswith('#'):
                missing_comments.append(dict(path=path,line=node.lineno,function=node.name))
    scientific_ids=[key for key in current['passed_ids'] if key.startswith('test_tr6_tr8_scientific_contracts.')]
    expected=(stages[0]['tests']==28 and stages[1]['tests']==125
        and all(s['returncode']==0 and not s['failures'] and not s['errors'] and not s['skips'] for s in [stages[0],stages[1],stages[3]])
        and current['tests']==previous['tests']+sum(comparison['expected_added_by_stage'].values())
        and current['failed_methods']==18 and len(current['failures'])==72 and not current['errors'] and not current['skips']
        and not comparison['new_failure_ids'] and not comparison['missing_previous_failure_ids']
        and not comparison['changed_assertion_messages'] and diagnostic['returncode']==1
        and data['policy']['code']==1 and data['counts']['unique_instance_ids']==609
        and regressions['tests']==49 and regressions['all_exact']
        and not changed and not unexpected and not missing_comments)
    report=dict(environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform()),
        stages=stages,diagnostic_command=diagnostic,pei_counts=data.get('counts'),pei_policy=data.get('policy'),
        scientific_contracts_passed_ids=scientific_ids,comparison=comparison,
        prior_files_checked=len(before),changed_prior_files=changed,additions_at_check=additions,
        protected_matching=matching,existing_authorized_pilots=recognized,protected_unexpected=unexpected,
        baseline_64_verified=True,comments_missing=missing_comments,
        new_code_sha256={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in paths},
        historical_checks_resolved=False,corrections_applied=False,validation_matches_expected_diagnosis=expected)
    with (OUT/'results.json').open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(dict(validation_matches_expected_diagnosis=expected,full_suite_tests=current['tests'],
        passed=current['passed'],failed_methods=current['failed_methods'],failure_records=len(current['failures']),
        infrastructure_errors=len(current['errors']),skips=len(current['skips']),pei_code=data['policy']['code'],changed=changed)),flush=True)
    return int(not expected)


if __name__=='__main__':
    raise SystemExit(main())
