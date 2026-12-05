"""Selected Tr4 G adapter and conditional CI domains; no generic strategy or parameter transfer."""
import numpy as np
from hpv.models.tr4 import four_progression_blocks_experiment_F as f
ROOT = f.ROOT
NAMES, INDICATORS, COMPARTMENTS, MODE = (f.NAMES, f.INDICATORS, f.COMPARTMENTS, f.MODE)
m0, m1, ARMS = (f.m0, f.m1, f.ARMS)
write_json, write_csv, load, sha = (f.write_json, f.write_csv, f.load, f.sha)
weights, residual_from_counts, objectives = (f.weights, f.residual_from_counts, f.objectives)
parameter_at, derivatives, incidence_flows = (f.parameter_at, f.derivatives, f.incidence_flows)
RATE_SCALES = f.RATE_SCALES.copy()
COORDINATE_SCALES = np.ones(14)
LOWER = np.array([0.021, 0.0053856, 0.0005911])
UPPER = np.array([0.028, 0.0072336, 0.0008556])
WIDTH = UPPER - LOWER
PHYSICAL_SCALES = np.r_[WIDTH, f.PHYSICAL_SCALES[3:]]
INTERPRETATION = {'If0': 'Conditional R521 interpretation for If outside lesions; not independently verified', 'L0': 'Sensitivity conditional on general LSIL prevalence fixed at 0.0528; not a complete confidence interval', 'H0': 'Sensitivity conditional on general HSIL prevalence fixed at 0.0023; not a complete confidence interval', 'joint_95_percent_region': False}

def validate_theta(theta, conditioning=None):
    theta = f.validate_theta(theta, conditioning)
    if np.any(theta[:3] < LOWER) or np.any(theta[:3] > UPPER):
        raise ValueError('Physical If0/L0/H0 outside approved G sensitivity domains')
    return theta
validate_theta.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

def check_scenario(theta, scenario='G'):
    if scenario != 'G':
        raise ValueError('Only G can be estimated by this module')
    validate_theta(theta)
check_scenario.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

def initial_state(theta, conditioning=None):
    return f.initial_state(validate_theta(theta, conditioning), conditioning)
initial_state.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

def encode(theta, conditioning=None):
    theta = validate_theta(theta, conditioning)
    return np.r_[(theta[:3] - LOWER) / WIDTH, np.log1p(theta[3:] / RATE_SCALES)]
encode.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

def decode(z, conditioning=None):
    z = np.asarray(z, float)
    if z.shape != (14,) or not np.isfinite(z).all() or np.any(z < 0) or np.any(z[:3] > 1):
        raise ValueError('G coordinates outside unit CI box / nonnegative rates')
    with np.errstate(over='raise', invalid='raise'):
        theta = np.r_[LOWER + WIDTH * z[:3], RATE_SCALES * np.expm1(z[3:])]
    return validate_theta(theta, conditioning)
decode.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

def coordinate_bounds(conditioning=None, scenario='G'):
    if scenario != 'G':
        raise ValueError('Only G is authorized here')
    return (np.zeros(14), np.r_[np.ones(3), np.full(11, np.inf)])
coordinate_bounds.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

def simulate(theta, inputs, **kwargs):
    validate_theta(theta, inputs.conditioning)
    return f.simulate(theta, inputs, **kwargs)
simulate.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

from hpv.calibrations.tr4._delegation import bind as _bind
__all__ = ('ARMS', 'COMPARTMENTS', 'COORDINATE_SCALES', 'INDICATORS', 'INTERPRETATION', 'LOWER', 'MODE', 'NAMES', 'PHYSICAL_SCALES', 'RATE_SCALES', 'ROOT', 'UPPER', 'WIDTH', 'check_scenario', 'coordinate_bounds', 'decode', 'derivatives', 'encode', 'f', 'incidence_flows', 'initial_state', 'load', 'm0', 'm1', 'objectives', 'parameter_at', 'prepare_inputs', 'residual_from_counts', 'sha', 'simulate', 'validate_theta', 'weights', 'write_csv', 'write_json')
__getattr__, __dir__ = _bind(__name__, {"prepare_inputs": ("hpv.calibrations.tr4.shared._inputs_g", "prepare_inputs")})
