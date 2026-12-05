"""Isolated nine-parameter M1 with Vf(2016)=0; historical defaults unchanged."""
from hpv.utils.result_paths import resolve_result_path
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path
import csv
import hashlib
import json
import platform
import shutil
import time

import numpy as np
import scipy

from . import temporal_weighted_calibration as w
from . import time_varying_beta_calibration as m1

ROOT = w.ROOT
REFERENCE_ROOT = resolve_result_path(ROOT/'results/tr4_temporal_weighted_calibration/run_20261109_76b69df2', prefer_existing=True)
REFERENCE = REFERENCE_ROOT/'B_temporal'
CONTRACT = ROOT/'docs/tr4_zero_initial_vaccination_review.md'
REPORT = ROOT/'docs/tr4_zero_initial_vaccination_results.md'
NAMES, INDICATORS, BUDGET = w.NAMES, w.INDICATORS, dict(w.BUDGET)
CONFIG_SHA = 'd3fee2c520f76955511e78074c7c2afc285daa9f9c41e2c74c1f6fb16b9375dc'
write_json, write_csv = w.write_json, w.write_csv


from hpv.calibrations.tr4.shared.io import sha as sha


from hpv.calibrations.tr4.shared.io import load as load


from hpv.calibrations.tr4.shared._inputs_zero import require_zero as require_zero


from hpv.calibrations.tr4.shared._inputs_zero import prepare_inputs as prepare_inputs


def seeds(inputs):
    require_zero(inputs)
    archived = load(REFERENCE_ROOT/'common_configuration.json')
    result = [(r['label'],np.array(r['theta'],float)) for r in archived['seeds']]
    if len(result)!=6:
        raise ValueError('Exactly six archived physical starts required')
    for _,theta in result:
        m1.validate_theta(theta,inputs.conditioning)
        np.testing.assert_allclose(m1.decode(m1.encode(theta,inputs.conditioning),inputs.conditioning), theta, rtol=1e-14,atol=1e-16)
    return result


def initial_state(theta, inputs):
    return m1.initial_state(theta, require_zero(inputs).conditioning)


def simulate(theta, inputs, **kwargs):
    require_zero(inputs)
    result = w.simulate(theta, inputs, **kwargs)
    if kwargs.get('dense') and result['states'][0,1] != 0.:
        raise RuntimeError('Initial vaccination was silently replaced')
    return result
















# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'sha': ['hpv.calibrations.tr4.shared.io', 'sha'], 'load': ['hpv.calibrations.tr4.shared.io', 'load'], 'require_zero': ['hpv.calibrations.tr4.shared._inputs_zero', 'require_zero'], 'prepare_inputs': ['hpv.calibrations.tr4.shared._inputs_zero', 'prepare_inputs'], 'REFERENCE_ROOT': ['hpv.calibrations.tr4.shared._inputs_zero', 'REFERENCE_ROOT'], 'CONFIG_SHA': ['hpv.calibrations.tr4.shared._inputs_zero', 'CONFIG_SHA']})
# END SHARED COMPATIBILITY


# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'snapshot': ('hpv.experiments.tr4.historical.zero_initial_vaccination_calibration', 'snapshot'), 'prepare_directory': ('hpv.experiments.tr4.historical.zero_initial_vaccination_calibration', 'prepare_directory'), 'verify_preservation': ('hpv.experiments.tr4.historical.zero_initial_vaccination_calibration', 'verify_preservation'), 'run_single': ('hpv.experiments.tr4.historical.zero_initial_vaccination_calibration', 'run_single'), 'run': ('hpv.experiments.tr4.historical.zero_initial_vaccination_calibration', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    if args.prepare_only:
        prepare_directory(Path(args.output))
    else:
        run(Path(args.output))
