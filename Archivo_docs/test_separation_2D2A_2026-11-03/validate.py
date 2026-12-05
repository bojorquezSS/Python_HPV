"""Controlled encoding validation; preserves complete logs and original failures."""
import importlib.util
import json
import locale
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]


def parse(log):
    match=re.search(r'Ran (\d+) tests? in ([\d.]+)s',log)
    if match is None: raise ValueError('No unittest completion summary')
    blocks=list(re.finditer(r'^(FAIL|ERROR): (\w+) \(([^)]+)\)([^\n]*)\n',log,re.M))
    entries=[]
    for i,m in enumerate(blocks):
        body=log[m.end():blocks[i+1].start() if i+1<len(blocks) else len(log)]
        body=body.split('\n======================================================================')[0]
        body=re.split(r'\n-{10,}\nRan \d+ tests?',body)[0]
        entries.append(dict(kind=m.group(1),id=m.group(3)+m.group(4).rstrip(),parent=m.group(3),traceback=body,
                            assertion_message=body.split('AssertionError:',1)[1].strip() if 'AssertionError:' in body else None))
    failures=[r for r in entries if r['kind']=='FAIL']; errors=[r for r in entries if r['kind']=='ERROR']
    skips=re.findall(r'^.*?\.\.\. skipped .+$',log,re.M)
    failed={r['parent'] for r in failures}; erroneous={r['parent'] for r in errors}
    expected=re.findall(r'^.*?\.\.\. expected failure$',log,re.M)
    unexpected=re.findall(r'^.*?\.\.\. unexpected success$',log,re.M)
    return dict(tests=int(match[1]),unittest_seconds=float(match[2]),failures=failures,errors=errors,
                failed_methods=len(failed),passed=int(match[1])-len(failed|erroneous)-len(skips)-len(expected)-len(unexpected),
                skips=skips,expected_failures=expected,unexpected_successes=unexpected)


def main():
    if (OUT/'results.json').exists(): raise FileExistsError('Refusing to overwrite validation results')
    spec=importlib.util.spec_from_file_location('project_test_launcher',ROOT/'run_tests.py')
    launcher=importlib.util.module_from_spec(spec); spec.loader.exec_module(launcher)
    before_env=dict(os.environ); env=launcher.test_environment()
    if dict(os.environ)!=before_env: raise AssertionError('Launcher modified caller environment')
    code='import sys,locale,json,os; print(json.dumps(dict(utf8_mode=sys.flags.utf8_mode,stdout=sys.stdout.encoding,stderr=sys.stderr.encoding,preferred=locale.getpreferredencoding(False),PYTHONUTF8=os.environ.get("PYTHONUTF8"),PYTHONIOENCODING=os.environ.get("PYTHONIOENCODING"))))'
    probe=subprocess.run([sys.executable,'-B','-c',code],env=env,cwd=ROOT,capture_output=True)
    child=json.loads(probe.stdout.decode('utf-8'))
    stages=[
        ('isolated',['test_antibody_comparison.AntibodyComparisonTests.test_cli_overlay_implies_compare_and_prints_table','-v']),
        ('related_cli',['discover','-s','tests','-p','test_antibody*.py','-v']),
        ('separation_86',['test_integrity_catalog','test_historical_snapshot_integrity',
                          'test_source_revision_traceability','test_baseline_package_integrity',
                          'test_tr6_tr8_current_baseline','test_tr6_tr8_scientific_contracts','-v']),
        ('full_suite',[]),
    ]
    results=[]
    for name,args in stages:
        path=OUT/(name+'.log')
        if path.exists(): raise FileExistsError(path)
        command=[sys.executable,'-B','-X','utf8',str(ROOT/'run_tests.py'),*args]
        print('Starting '+name,flush=True)
        start=time.perf_counter()
        # Capture raw bytes; unittest's UTF-8 stdout/stderr are preserved together.
        with path.open('xb') as stream:
            process=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
        entry=dict(stage=name,command=command,returncode=process.returncode,
                   elapsed_seconds=time.perf_counter()-start,log=path.name,**parse(path.read_text(encoding='utf-8')))
        results.append(entry)
        print(json.dumps({k:entry[k] for k in ['stage','tests','passed','failed_methods','returncode','elapsed_seconds']}),flush=True)
    old=json.loads((ROOT/'docs/test_separation_2D1_2026-11-03/results_verified.json').read_text(encoding='utf-8'))
    full=results[-1]
    previous={r['id']:r for r in old['failures']}; current={r['id']:r for r in full['failures']}
    comparison=[]
    for key,record in previous.items():
        prior=record['traceback'].split('AssertionError:',1)[1].strip()
        comparison.append(dict(id=key,persistent=key in current,
                               same_assertion_message=key in current and current[key]['assertion_message']==prior,
                               resolved=False))
    removed_errors=[r['id'] for r in old['errors'] if r['id'] not in {e['id'] for e in full['errors']}]
    new_errors=[r['id'] for r in full['errors'] if r['id'] not in {e['id'] for e in old['errors']}]
    expected=(all(x['returncode']==0 and not x['failures'] and not x['errors'] and not x['skips'] for x in results[:3])
              and results[0]['tests']==1 and results[2]['tests']==86 and full['tests']==440
              and full['returncode']==1 and len(full['failures'])==26 and not full['errors'] and not full['skips']
              and len(comparison)==26 and all(x['persistent'] and x['same_assertion_message'] for x in comparison)
              and not(set(current)-set(previous)) and len(removed_errors)==1)
    report=dict(environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
                                 parent_utf8_mode=sys.flags.utf8_mode,parent_preferred=locale.getpreferredencoding(False)),
                configured_test_environment={k:env[k] for k in ['PYTHONUTF8','PYTHONIOENCODING','PYTHONPATH']},
                configured_child_without_X_utf8=child,caller_environment_unchanged=dict(os.environ)==before_env,
                stages=results,comparison_2D1=comparison,removed_error_ids=removed_errors,new_error_ids=new_errors,
                new_failure_ids=sorted(set(current)-set(previous)),expected_change_only=expected,
                historical_checks_resolved=False)
    with (OUT/'results.json').open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(dict(expected_change_only=expected,full_suite_returncode=full['returncode'],
                         full_suite_tests=full['tests'],full_suite_passed=full['passed'],
                         historical_failure_records=len(full['failures']),errors=len(full['errors']))))
    return int(not expected)


if __name__=='__main__': raise SystemExit(main())
