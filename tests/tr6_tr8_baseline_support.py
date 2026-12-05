"""Read-only baseline readers and in-memory runs of current src/hpv only."""
from contextlib import redirect_stdout
from dataclasses import asdict, is_dataclass, replace
from functools import lru_cache
import hashlib
import importlib
import io
import json
from pathlib import Path
import platform
import sys
import time
import zipfile

import numpy as np
from tr6_tr8_scientific_support import (assert_current_origins, current_imports, central, scenario, source_fingerprint)

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'docs/baseline_tr6_tr8_2026-11-03'
MODES = ('original', 'constant_population', 'constant_population_differentiated')
STEPS = (.1, .05, .025)
OMEGA = dict(group='A16', alpha=.01, variant='central', source='group')
SHARED = [0,1,2,3,4,5,6,8]
ORDERS = {'tr6': ('Sf','Vf','If','L','H','Cf','Sm','Im'),
          'tr8': ('Sf','Vf','If','L','H','Cf','Sm','Vm','Im')}
RUN_METRICS = {}
_RUN_CACHE = {}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else Path(value).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def serial(value):
    if is_dataclass(value): return serial(asdict(value))
    if isinstance(value, dict): return {str(k):serial(v) for k,v in value.items()}
    if isinstance(value, (list,tuple)): return [serial(v) for v in value]
    if isinstance(value, np.ndarray): return value.tolist()
    if isinstance(value, np.generic): return value.item()
    return value


def inside(base, relative):
    path = (base/relative).resolve()
    require(path.is_relative_to(base.resolve()), 'Reference path outside declared root: '+str(relative))
    return path


def expected_ids():
    names = []
    for scenario in ('tr6_case0','tr8_case0','tr6_case1','tr8_case1','tr8_case4'):
        names.extend(run_id(scenario,m,h) for m in MODES for h in STEPS)
    for scenario in ('tr6_case1_diagnostic','tr8_case4_diagnostic'):
        names.extend(run_id(scenario,m,.05) for m in MODES[1:])
    return sorted(names)


def run_id(scenario, mode, step):
    return scenario+'__'+mode+'__h'+str(step).replace('.','p')


@lru_cache(None)
def manifest():
    require(sha(BASE/'manifest.json') == (BASE/'manifest.sha256').read_text().split()[0],
            'Baseline manifest checksum mismatch')
    return read_json(BASE/'manifest.json')


def descriptor(key):
    matches = [r for r in manifest()['runs'] if r['id']==key]
    require(len(matches)==1, 'Missing/duplicate descriptor: '+key)
    return matches[0]


def verify_artifact(relative):
    matches = [a for a in manifest()['artifacts'] if a['path']==relative]
    require(len(matches)==1, 'Missing/duplicate artifact: '+relative)
    path = inside(BASE,relative)
    require(path.is_file(), 'Missing artifact: '+relative)
    require(path.stat().st_size==matches[0]['bytes'] and sha(path)==matches[0]['sha256'],
            'Altered artifact: '+relative)
    return path


@lru_cache(None)
def reference(key):
    r = descriptor(key)
    order = ORDERS[r['model']]
    require(tuple(r['compartments'])==order, 'Invalid compartment order: '+key)
    config = read_json(verify_artifact(r['configuration']))
    require(r['scenario']==config['name'] and r['model']==config['model'] and r['case']==config['case'],
            'Descriptor/configuration scenario mismatch: '+key)
    require(r['demography_mode'] in config['modes'] and r['step'] in config['steps'] and
            r['duration_years']==config['duration'], 'Descriptor/configuration integration mismatch: '+key)
    path = verify_artifact(r['path'])
    if r['storage']=='external_csv_reference':
        require(read_json(path)==r, 'Reference pointer differs from descriptor: '+key)
        csv = inside(ROOT,r['external_path'])
        require(sha(csv)==r['external_sha256'], 'External CSV hash mismatch: '+key)
        require(csv.read_text(encoding='utf-8').splitlines()[0].split(',')==['t','year',*order],
                'External CSV column order: '+key)
        data = np.loadtxt(csv,delimiter=',',skiprows=1)
        t, states = data[:,0], data[:,2:]
        require(np.array_equal(data[:,1],2016+t), 'CSV year/time mismatch: '+key)
        require(r['csv_columns']==dict(t=0,year=1,states_start=2), 'CSV descriptor columns: '+key)
        totals = np.column_stack((states[:,:6].sum(1),states[:,6:].sum(1)))
        arrays = dict(t=t,states=states,totals=totals,deviations=totals-totals[0])
    else:
        require(r['storage']=='owned_npz', 'Unknown reference format: '+key)
        with np.load(path,allow_pickle=False) as archive:
            require(set(archive.files)==set(r['array_keys'])=={'t','states','totals','deviations'},
                    'Invalid NPZ keys: '+key)
            arrays = {k:archive[k].copy() for k in archive.files}
    n = int(round(r['duration_years']/r['step']))+1
    require(arrays['states'].shape==(n,len(order)) and arrays['t'].shape==(n,) and
            arrays['totals'].shape==(n,2) and arrays['deviations'].shape==(n,2), 'Reference dimensions: '+key)
    require(np.array_equal(arrays['t'],np.linspace(0,r['duration_years'],n)), 'Reference time grid: '+key)
    require(np.array_equal(arrays['states'][0],config['initial_state']), 'Reference initial state: '+key)
    totals = np.column_stack((arrays['states'][:,:6].sum(1),arrays['states'][:,6:].sum(1)))
    require(np.array_equal(totals,arrays['totals']) and
            np.array_equal(totals-totals[0],arrays['deviations']), 'Reference totals/deviations: '+key)
    for a in arrays.values():
        require(np.isfinite(a).all(), 'Nonfinite reference: '+key)
        a.setflags(write=False)
    require((arrays['states']>=0).all(), 'Negative reference: '+key)
    return arrays


def package_integrity():
    errors = []
    for a in manifest()['artifacts']:
        try: verify_artifact(a['path'])
        except (AssertionError,OSError,ValueError) as exc: errors.append(str(exc))
    try:
        require(sorted(p.relative_to(BASE).as_posix() for p in BASE.rglob('*') if p.is_file())==
                sorted(manifest()['new_files']), 'Unexpected/missing files inside baseline')
        require(sorted(r['id'] for r in manifest()['runs'])==expected_ids(), 'Expected 49 unique reference IDs')
        with zipfile.ZipFile(verify_artifact('source_snapshot.zip')) as archive:
            require(len(archive.namelist())==len(set(archive.namelist())), 'Duplicate ZIP members')
            require(set(archive.namelist())=={s['path'] for s in manifest()['production_sources']}, 'ZIP member inventory')
            for s in manifest()['production_sources']:
                inside(BASE,s['path'])
                raw = archive.read(s['path'])
                require(sha(raw)==s['sha256'] and len(raw)==s['bytes'], 'ZIP source hash/size: '+s['path'])
    except (AssertionError,OSError,ValueError,zipfile.BadZipFile,KeyError) as exc: errors.append(str(exc))
    for key in expected_ids():
        try: reference(key)
        except (AssertionError,OSError,ValueError,KeyError) as exc: errors.append(key+': '+str(exc))
    return errors












def execute(key):
    r=descriptor(key)
    initial,parameters,sim,eq,config=scenario(r['scenario'])
    assert_current_origins()
    cache_key=(json.dumps(r,sort_keys=True),json.dumps(config,sort_keys=True),source_fingerprint(),str(ROOT/'src'))
    if cache_key not in _RUN_CACHE:
        start=time.perf_counter()
        before=serial(parameters)
        result=sim.simulate(parameters,initial,step=r['step'],duration=r['duration_years'],
                            demography_mode=r['demography_mode'], method='rk4')
        require(serial(parameters)==before, 'Simulation mutated parameters: '+key)
        for a in (result.t,result.states): a.setflags(write=False)
        _RUN_CACHE[cache_key]=result
        RUN_METRICS[key]=dict(seconds=time.perf_counter()-start,origin='current_src',status='executed')
    assert_current_origins()
    return _RUN_CACHE[cache_key]


def environment_status():
    recorded=manifest()['environment']
    capture=io.StringIO()
    with redirect_stdout(capture): np.show_config()
    actual=dict(python=sys.version,python_version=platform.python_version(),platform=platform.platform(),
                numpy=np.__version__,numpy_configuration=capture.getvalue())
    expected=dict(python=recorded['python'],python_version=recorded['python_version'],platform=recorded['platform'],
                  numpy=recorded['packages']['numpy'],numpy_configuration=recorded['numpy_configuration'])
    return dict(certified=actual==expected,actual=actual,differences={k:dict(expected=expected[k],actual=actual[k])
                for k in actual if actual[k]!=expected[k]})


def compare_run(key):
    actual=execute(key); ref=reference(key); r=descriptor(key)
    require(tuple(actual.compartments)==tuple(r['compartments']), 'Current state order: '+key)
    require(actual.demography_mode==r['demography_mode'], 'Current demographic mode: '+key)
    require(actual.states.shape==ref['states'].shape and actual.t.shape==ref['t'].shape, 'Current dimensions: '+key)
    totals=np.column_stack((actual.states[:,:6].sum(1),actual.states[:,6:].sum(1)))
    fields=dict(t=actual.t,states=actual.states,totals=totals,deviations=totals-totals[0])
    differences={}
    for k in fields:
        with np.errstate(invalid='ignore',over='ignore'):
            maximum=float(np.max(np.abs(fields[k]-ref[k])))
        differences[k]=maximum if np.isfinite(maximum) else None
    exact=all(np.array_equal(fields[k],ref[k]) for k in fields)
    RUN_METRICS[key].update(max_differences=differences,exact=exact,
                            finite=bool(np.isfinite(actual.states).all()),nonnegative=bool((actual.states>=0).all()))
    require(np.isfinite(actual.states).all() and (actual.states>=0).all(), 'Nonfinite/negative current states: '+key)
    require(np.array_equal(actual.states[0],scenario(r['scenario'])[0].state), 'Current CI not preserved: '+key)
    require(exact, 'Current regression differs; no tolerance widening: '+key+' '+json.dumps(differences))
    RUN_METRICS[key]['status']='passed'
    return differences


def main():
    """Run only 2C plus the 23 2A/2B tests; write a new diagnostic report, never references."""
    import argparse
    import unittest
    parser=argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    if args.report is not None:
        require(not args.report.exists(),'Refusing to overwrite an existing report: '+str(args.report))
        require(args.report.resolve().is_relative_to((ROOT/'docs/test_separation_2C_2026-11-03').resolve()),
                'Diagnostic reports belong only in the new 2C report directory')
    # unittest imports the shared support by its normal name, even when this file is __main__.
    shared=importlib.import_module('tr6_tr8_baseline_support')
    observations=[]
    class RecordedResult(unittest.TextTestResult):
        def startTest(self,test):
            self.started=time.perf_counter()
            super().startTest(test)
        def stopTest(self,test):
            failed=any(t is test or getattr(t,'test_case',None) is test for t,_ in self.failures)
            errored=any(t is test or getattr(t,'test_case',None) is test for t,_ in self.errors)
            observations.append(dict(test=test.id(),seconds=time.perf_counter()-self.started,
                                     status='error' if errored else 'failed' if failed else 'passed'))
            super().stopTest(test)
    names=['test_baseline_package_integrity.BaselinePackageIntegrityTests','test_tr6_tr8_current_baseline',
           'test_tr6_tr8_scientific_contracts','test_integrity_catalog',
           'test_historical_snapshot_integrity','test_source_revision_traceability']
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
    start=time.perf_counter()
    result=unittest.TextTestRunner(verbosity=2,resultclass=RecordedResult).run(suite)
    diagnostics={}
    for key,operation in [('environment',shared.environment_status),('loaded_hpv_modules',shared.assert_current_origins)]:
        try: diagnostics[key]=operation()
        except Exception as exc: diagnostics[key]={'error':str(exc)}
    data=dict(tests=result.testsRun,failures=[dict(test=str(t),traceback=s) for t,s in result.failures],
              errors=[dict(test=str(t),traceback=s) for t,s in result.errors],
              skipped=[dict(test=str(t),reason=reason) for t,reason in result.skipped],
              seconds=time.perf_counter()-start,test_results=observations,
              long_simulations=len(importlib.import_module('tr6_tr8_scientific_support')._RUN_CACHE),
              expected_references=shared.expected_ids(),
              runs=importlib.import_module('tr6_tr8_scientific_support').RUN_METRICS,**diagnostics)
    if args.report is not None:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        with args.report.open('x',encoding='utf-8') as stream:
            json.dump(data,stream,indent=2,ensure_ascii=False,allow_nan=False)
            stream.write('\n')
    print(json.dumps(dict(tests=data['tests'],failures=len(data['failures']),errors=len(data['errors']),
                         skipped=len(data['skipped']),seconds=data['seconds'],long_simulations=data['long_simulations'])))
    return int(not result.wasSuccessful())


if __name__=='__main__':
    raise SystemExit(main())
