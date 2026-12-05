"""Scientific RK4 scenarios and exact numeric fixtures; no historical package access."""
from dataclasses import asdict, is_dataclass, replace
from functools import lru_cache
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'tests/fixtures/tr6_tr8'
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



def descriptor(key):
    require(key in expected_ids(), 'Unknown scientific reference: '+key)
    name, mode, step = key.split('__')
    config = read_json(inside(BASE, 'configurations/'+name+'.json'))
    step = float(step[1:].replace('p','.'))
    require(mode in config['modes'] and step in config['steps'], 'Invalid scientific calendar: '+key)
    return dict(id=key, scenario=name, model=config['model'], case=config['case'],
                demography_mode=mode, step=step, duration_years=config['duration'],
                compartments=ORDERS[config['model']])


@lru_cache(None)
def reference(key):
    r=descriptor(key)
    config=read_json(inside(BASE,'configurations/'+r['scenario']+'.json'))
    with np.load(inside(BASE,'simulations/'+key+'.npz'),allow_pickle=False) as archive:
        require(set(archive.files)=={'t','states','totals','deviations'}, 'Invalid numeric fixture fields: '+key)
        arrays={k:archive[k].copy() for k in archive.files}
    n=int(round(r['duration_years']/r['step']))+1
    require(arrays['states'].shape==(n,len(r['compartments'])) and arrays['t'].shape==(n,) and
            arrays['totals'].shape==(n,2) and arrays['deviations'].shape==(n,2), 'Reference dimensions: '+key)
    require(np.array_equal(arrays['t'],np.linspace(0,r['duration_years'],n)), 'Reference time grid: '+key)
    require(np.array_equal(arrays['states'][0],config['initial_state']), 'Reference initial state: '+key)
    totals=np.column_stack((arrays['states'][:,:6].sum(1),arrays['states'][:,6:].sum(1)))
    require(np.array_equal(totals,arrays['totals']) and np.array_equal(totals-totals[0],arrays['deviations']),
            'Reference totals/deviations: '+key)
    for a in arrays.values():
        require(np.isfinite(a).all(), 'Nonfinite reference: '+key)
        a.setflags(write=False)
    require((arrays['states']>=0).all(), 'Negative reference: '+key)
    return arrays


def demographic_reference(model, case, mode, step):
    key=run_id(f'tr{model}_case{case}',mode,step)
    if model!=4:return reference(key)['states']
    require(case==0 and mode in MODES[:2] and step in STEPS, 'Unknown Tr4 demographic reference')
    with np.load(ROOT/'tests/fixtures/tr4_demography'/(key+'.npz'),allow_pickle=False) as archive:
        expected=np.linspace(0,24,int(round(24/step))+1)
        require(set(archive.files)=={'t','states'} and np.array_equal(archive['t'],expected), 'Invalid Tr4 time grid')
        states=archive['states'].copy()
        require(states.shape==(len(expected),8) and np.isfinite(states).all() and (states>=0).all(), 'Invalid Tr4 states')
    states.setflags(write=False)
    return states



def assert_current_origins():
    loaded = []
    for name,module in sorted(tuple(sys.modules.items())):
        if name=='hpv' or name.startswith('hpv.'):
            path = getattr(module,'__file__',None)
            require(path is not None and Path(path).resolve().is_relative_to((ROOT/'src/hpv').resolve()),
                    'Historical/foreign HPV module already imported; use a clean process: '+name+' '+str(path))
            loaded.append(dict(module=name,path=str(Path(path).resolve())))
    return loaded



def current_imports():
    assert_current_origins()
    source = str((ROOT/'src').resolve())
    if source not in sys.path[:1]: sys.path.insert(0,source)
    data = importlib.import_module('hpv.data')
    utils = importlib.import_module('hpv.utils')
    assert_current_origins()
    return data,utils



@lru_cache(None)
def central():
    data,_ = current_imports()
    inputs = data.original_dataset()
    require(serial(inputs)==read_json(BASE/'central_inputs.json'), 'Current central inputs differ')
    return data.recalculate(inputs)



@lru_cache(None)
def scenario(name):
    _,utils = current_imports()
    diagnostic = name.endswith('_diagnostic')
    model = name.split('_')[0]
    case = int(name.split('case')[1].split('_')[0])
    module = importlib.import_module('hpv.models.'+model)
    sim = importlib.import_module('hpv.models.'+model+'.simulation')
    eq = importlib.import_module('hpv.models.'+model+'.equations')
    initial = module.initial_conditions(central())
    schedule = utils.vaccination_schedule(scenario='historical_then_fixed',case=case)
    options = dict(beta_mode='explicit' if diagnostic else model+'_calculated',
                   vaccination_schedule=schedule,omega_selection=module.OmegaSelection(**OMEGA))
    if diagnostic: options.update(beta_f=.5,beta_m=.8,beta_source='Synthetic nonunit verification; not calibration')
    if model=='tr8': options['reference_male_policy']=initial.male_policy
    parameters = module.adapt_parameters(central(),**options)
    if diagnostic:
        x=initial.state.copy(); x[:6]*=1.3; x[6:]*=.7
        initial=replace(initial,values=tuple(x),N0F=1.3,N0M=.7)
    actual=serial(dict(name=name,model=model,case=case,
        kind='mathematical_diagnostic_not_epidemiological' if diagnostic else 'documented_reference',
        beta_mode=options['beta_mode'],omega_selection=OMEGA,initial=initial,initial_state=initial.state,
        vaccination=schedule,parameters=parameters,modes=MODES[1:] if diagnostic else MODES,
        steps=[.05] if diagnostic else STEPS,duration=24.,reference_year=2016,
        total_definition={'female':'Sf+Vf+If+L+H+Cf','male':'Sm+Vm+Im' if model=='tr8' else 'Sm+Im'}))
    require(actual==read_json(inside(BASE,'configurations/'+name+'.json')), 'Current adapter configuration differs: '+name)
    assert_current_origins()
    for a in parameters.values.values():
        if isinstance(a,np.ndarray): a.setflags(write=False)
    return initial,parameters,sim,eq,actual



def source_fingerprint():
    return tuple((p.relative_to(ROOT).as_posix(),sha(p)) for p in sorted((ROOT/'src/hpv').rglob('*.py')))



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

