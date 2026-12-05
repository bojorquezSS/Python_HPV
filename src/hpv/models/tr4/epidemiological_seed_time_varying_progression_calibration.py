"""Isolated M3-like D: free CI, central epidemiological seeds, Vf0=0."""
from hpv.utils.result_paths import resolve_result_path
from dataclasses import asdict,replace
from datetime import datetime,timezone
from pathlib import Path
import argparse
import platform
import shutil
import time

import numpy as np
import scipy

from . import fixed_epidemiological_initial_conditions_calibration as fixed
from . import time_varying_progression_calibration as m3
from . import temporal_weighted_calibration as w
from . import zero_initial_vaccination_calibration as zero

ROOT=w.ROOT
NAMES,INDICATORS=m3.NAMES,m3.INDICATORS
REFERENCES={'reference_A':fixed.REFERENCE_A,'reference_B':fixed.REFERENCE_B,
    'reference_C':resolve_result_path(ROOT/'results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/fixed_CI_M1', prefer_existing=True)}
HISTORICAL_M3=resolve_result_path(ROOT/'results/tr4_time_varying_progression/run_20261109_5a73c9e1/M3', prefer_existing=True)
PROTOCOL=ROOT/'docs/tr4_epidemiological_seed_time_varying_progression_protocol.md'
REPORT=ROOT/'docs/tr4_epidemiological_seed_time_varying_progression_results.md'
BUDGET=dict(starts=6,block_nfev=[10,15,80],simulations_per_start=1100,max_simulations=6600,max_seconds=1320.,
    diagnostic_max_simulations=120,diagnostic_max_seconds=60.)
write_json,write_csv,load,sha=w.write_json,w.write_csv,zero.load,zero.sha


from hpv.calibrations.tr4.shared._inputs_d import prepare_inputs as prepare_inputs


def initializations():
    inputs,central=prepare_inputs();ci=np.array(central.fixed)
    common=load(zero.REFERENCE_ROOT/'common_configuration.json')['seeds']
    numeric=np.array(common[2]['theta'][3:],float)
    independent1=np.array(common[3]['theta'][3:],float)
    independent2=np.array(common[4]['theta'][3:],float)
    b=load(REFERENCES['reference_B']/'selected_solution.json')['theta']
    c=load(REFERENCES['reference_C']/'selected_solution.json')['theta']
    historical=load(HISTORICAL_M3/'selected_solution.json')['theta']
    result=[('epidemiological_primary',np.r_[ci,[c[n] for n in fixed.NAMES],1.]),
        ('epidemiological_numeric',np.r_[ci,numeric,1.]),
        ('epidemiological_M1B_rates',np.r_[ci,[b[n] for n in fixed.NAMES],1.]),
        ('alternative_small_CI',np.r_[ci*.1,independent1,.8]),
        ('alternative_half_CI',np.r_[ci*.5,independent2,1.2]),
        ('alternative_large_CI_M3_rates',np.r_[ci*1.5,[historical[n] for n in NAMES[3:]]])]
    for _,theta in result:
        m3.validate_theta(theta,inputs.conditioning)
        np.testing.assert_allclose(m3.decode(m3.encode(theta,inputs.conditioning),inputs.conditioning),theta,rtol=1e-14,atol=1e-16)
    return result


def simulate(theta,inputs,**kwargs):
    if inputs.conditioning.vf0!=0.: raise ValueError('D requires Vf0=0')
    result=m3.simulate(theta,inputs,**kwargs)
    np.testing.assert_array_equal(result['boundary_states'][0],m3.initial_state(theta,inputs.conditioning))
    if kwargs.get('dense'):
        np.testing.assert_allclose(result['states'][0],result['boundary_states'][0],rtol=0,atol=1e-14)
        result['states'][0]=result['boundary_states'][0]
    return result














# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'prepare_inputs': ['hpv.calibrations.tr4.shared._inputs_d', 'prepare_inputs']})
# END SHARED COMPATIBILITY


# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'snapshot': ('hpv.experiments.tr4.historical.epidemiological_seed_time_varying_progression_calibration', 'snapshot'), 'verify_preservation': ('hpv.experiments.tr4.historical.epidemiological_seed_time_varying_progression_calibration', 'verify_preservation'), 'prepare_directory': ('hpv.experiments.tr4.historical.epidemiological_seed_time_varying_progression_calibration', 'prepare_directory'), 'run': ('hpv.experiments.tr4.historical.epidemiological_seed_time_varying_progression_calibration', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);p.add_argument('--prepare-only',action='store_true')
    args=p.parse_args()
    if args.prepare_only: prepare_directory(args.output)
    else: run(args.output)
