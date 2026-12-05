"""Unfiltered integration diagnosis; writes only new files beside this script."""
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import io
import json
import math
import os
from pathlib import Path
import platform
import sys
import time
import unittest

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
CURRENT_TEST=None
SIMULATIONS=[]
ACTIVE={}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def serial(value):
    if isinstance(value,float) and not math.isfinite(value): return repr(value)
    if is_dataclass(value): return serial(asdict(value))
    if isinstance(value,dict): return {str(k):serial(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)): return [serial(v) for v in value]
    if hasattr(value,'tolist'): return serial(value.tolist())
    return value


def digest(value):
    return sha(json.dumps(serial(value),sort_keys=True,default=str).encode())


def inventory():
    result={}
    for directory in ('src','tests','examples','docs'):
        for p in (ROOT/directory).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and OUT not in p.parents:
                result[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())
    result['pyproject.toml']=sha((ROOT/'pyproject.toml').read_bytes())
    return result


def profile(frame,event,arg):
    # Observe only actual production simulate calls; no monkeypatch or return replacement.
    if event=='call':
        if frame.f_code.co_name!='simulate': return
        filename=frame.f_code.co_filename.replace('\\','/')
        if '/src/hpv/models/' not in filename or not filename.endswith('/simulation.py'): return
        values=frame.f_locals
        try:
            p,x=values.get('parameters'),values.get('initial')
            numeric=dict(values=getattr(p,'values',None),years=getattr(p,'years',None),
                         initial=getattr(x,'state',None),year=getattr(x,'year',None),
                         N0F=getattr(x,'N0F',None),N0M=getattr(x,'N0M',None),policy=getattr(x,'male_policy',None))
            row=dict(test=CURRENT_TEST or 'class_or_module_fixture',source=filename,
                     model=filename.split('/models/')[1].split('/')[0],
                     step=serial(values.get('step')),duration=serial(values.get('duration')),
                     mode=values.get('demography_mode','original'),numeric_input_sha256=digest(numeric),
                     complete_input_sha256=digest(dict(parameters=p,initial=x)),
                     started=time.perf_counter(),completed=False)
            SIMULATIONS.append(row); ACTIVE[id(frame)]=row
        except Exception as exc:
            SIMULATIONS.append(dict(test=CURRENT_TEST,observation_error=str(exc)))
    elif event=='return':
        row=ACTIVE.pop(id(frame),None)
        if row is not None:
            row['seconds']=time.perf_counter()-row.pop('started')
            row['completed']=arg is not None and hasattr(arg,'states')
            if row['completed']:
                row['output_sha256']=sha(arg.t.tobytes()+arg.states.tobytes())
                row['samples']=len(arg.t)


def flatten(suite):
    for item in suite:
        if isinstance(item,unittest.TestSuite): yield from flatten(item)
        else: yield item.id()


class Result(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.events=[]; self.observations=[]; self.outcome={}
    def startTest(self,test):
        global CURRENT_TEST
        CURRENT_TEST=test.id(); self.started=time.perf_counter()
        self.outcome[test.id()]='passed'; super().startTest(test)
    def addFailure(self,test,err):
        self.events.append(dict(kind='failure',id=test.id(),parent=test.id(),traceback=self._exc_info_to_string(err,test)))
        self.outcome[test.id()]='failed'; super().addFailure(test,err)
    def addError(self,test,err):
        self.events.append(dict(kind='error',id=test.id(),parent=test.id(),traceback=self._exc_info_to_string(err,test)))
        self.outcome[test.id()]='error'; super().addError(test,err)
    def addSubTest(self,test,subtest,err):
        if err is not None:
            kind='failure' if issubclass(err[0],test.failureException) else 'error'
            self.events.append(dict(kind=kind,id=subtest.id(),parent=test.id(),traceback=self._exc_info_to_string(err,test)))
            if self.outcome.get(test.id())!='error': self.outcome[test.id()]='failed' if kind=='failure' else 'error'
        super().addSubTest(test,subtest,err)
    def addSkip(self,test,reason):
        self.events.append(dict(kind='skip',id=test.id(),parent=getattr(test,'test_case',test).id(),reason=reason))
        self.outcome[getattr(test,'test_case',test).id()]='skipped'; super().addSkip(test,reason)
    def stopTest(self,test):
        global CURRENT_TEST
        self.observations.append(dict(id=test.id(),status=self.outcome[test.id()],seconds=time.perf_counter()-self.started))
        CURRENT_TEST=None; super().stopTest(test)


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--suffix',default='')
    args=parser.parse_args()
    if args.suffix not in ('','_verified'): raise ValueError('Unsupported diagnostic output suffix')
    logfile='full_tests'+args.suffix+'.log'
    resultfile='results'+args.suffix+'.json'
    for filename in (logfile,resultfile):
        if (OUT/filename).exists(): raise FileExistsError('Refusing to overwrite '+filename)
    previous=inventory()
    sys.path.insert(0,str(ROOT/'src'))
    import numpy as np
    capture=io.StringIO()
    with redirect_stdout(capture): np.show_config()
    packages={}
    for name in ('numpy','scipy','matplotlib'):
        try: packages[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: packages[name]=None
    environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
                     packages=packages,numpy_configuration=capture.getvalue(),cwd=str(Path.cwd()),
                     pythonhashseed=os.environ.get('PYTHONHASHSEED'),pythonpath=os.environ.get('PYTHONPATH'))
    command=[sys.executable,'-B','-X','utf8',str(Path(__file__).relative_to(ROOT)),*sys.argv[1:]]
    start=time.perf_counter(); began=datetime.now(timezone.utc).isoformat()
    with (OUT/logfile).open('x',encoding='utf-8',buffering=1) as log:
        saved=(os.dup(1),os.dup(2))
        try:
            sys.stdout.flush(); sys.stderr.flush(); os.dup2(log.fileno(),1); os.dup2(log.fileno(),2)
            with redirect_stdout(log),redirect_stderr(log):
                print('Command:',command,flush=True)
                print('Discovery: start_dir=tests; pattern=test*.py; failfast=False; buffer=False; verbosity=2',flush=True)
                suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern='test*.py')
                ids=list(flatten(suite))
                print('Discovered:',len(ids),flush=True)
                sys.setprofile(profile)
                try: result=unittest.TextTestRunner(stream=log,verbosity=2,failfast=False,buffer=False,resultclass=Result).run(suite)
                finally: sys.setprofile(None)
        finally:
            os.dup2(saved[0],1); os.dup2(saved[1],2); os.close(saved[0]); os.close(saved[1])
    duration=time.perf_counter()-start
    now=inventory()
    protection=dict(previous_files=len(previous),changed=[p for p,h in previous.items() if now.get(p)!=h],
                    added_outside_report=sorted(set(now)-set(previous)))
    historical=json.loads((ROOT/'docs/constant_population_differentiated_2026-11-03/full_tests.json').read_text(encoding='utf-8'))
    failed=[e['id'] for e in result.events if e['kind']=='failure']
    data=dict(environment=environment,command=command,started_utc=began,seconds=duration,
              discovery=dict(start_dir='tests',pattern='test*.py',failfast=False,buffer=False,ids=ids),
              tests=result.testsRun,passed=sum(r['status']=='passed' for r in result.observations),
              failed_methods=len({e['parent'] for e in result.events if e['kind']=='failure'}),
              failures=[e for e in result.events if e['kind']=='failure'],errors=[e for e in result.events if e['kind']=='error'],
              skips=[e for e in result.events if e['kind']=='skip'],expected_failures=[str(t) for t,_ in result.expectedFailures],
              unexpected_successes=[str(t) for t in result.unexpectedSuccesses],test_results=result.observations,
              comparison=dict(historical_ids=historical['failures'],persistent=[i for i in historical['failures'] if i in failed],
                              no_longer_failing=[i for i in historical['failures'] if i not in failed],
                              new_failure_ids=[i for i in failed if i not in historical['failures']]),
              simulations=SIMULATIONS,preservation=protection,
              observer='sys.setprofile; no production/test replacement; current process only; timings include overhead')
    if 'tr6_tr8_baseline_support' in sys.modules:
        support=sys.modules['tr6_tr8_baseline_support']
        data['current_baseline']=dict(runs=support.RUN_METRICS,long_simulations=len(support._RUN_CACHE),
                                      modules=support.assert_current_origins())
    with (OUT/resultfile).open('x',encoding='utf-8') as stream:
        json.dump(serial(data),stream,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(dict(tests=data['tests'],passed=data['passed'],failure_records=len(data['failures']),
                         failed_methods=data['failed_methods'],errors=len(data['errors']),skips=len(data['skips']),
                         seconds=duration,preservation=protection)))
    return int(not result.wasSuccessful())


if __name__=='__main__': raise SystemExit(main())
