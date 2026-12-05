"""Tr4-specific fourteen-coordinate F adapter, shared by F1/F2/G; not a generic strategy."""
from dataclasses import replace
import numpy as np
from hpv.models.tr4 import four_transmission_blocks_experiment_E as e
ROOT = e.ROOT
NAMES = e.NAMES + ('b3', 'b4')
INDICATORS, COMPARTMENTS, MODE = (e.INDICATORS, e.COMPARTMENTS, e.MODE)
m0, m1 = (e.m0, e.m1)
derivatives, incidence_flows = (e.derivatives, e.incidence_flows)
weights, residual_from_counts, objectives = (e.weights, e.residual_from_counts, e.objectives)
ARMS = e.ARMS
write_json, write_csv, load, sha = (e.write_json, e.write_csv, e.load, e.sha)
RATE_SCALES = np.r_[e.RATE_SCALES, 1.0, 1.0]
COORDINATE_SCALES = np.r_[e.COORDINATE_SCALES, 1.0, 1.0]
PHYSICAL_SCALES = np.r_[e.PHYSICAL_SCALES, 1.0, 1.0]

def from_E(theta):
    theta = np.asarray(theta, float)
    if theta.shape != (12,):
        raise ValueError('Twelve E coordinates required')
    return np.r_[theta, theta[11], theta[11]]
from_E.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def validate_theta(theta, conditioning=None):
    theta = np.asarray(theta, float)
    if theta.shape != (14,) or not np.isfinite(theta).all() or np.any(theta < 0):
        raise ValueError('F requires fourteen nonnegative finite coordinates')
    e.validate_theta(theta[:12], conditioning)
    return theta
validate_theta.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def initial_state(theta, conditioning=None):
    return e.initial_state(validate_theta(theta, conditioning)[:12], conditioning)
initial_state.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def encode(theta, conditioning=None):
    theta = validate_theta(theta, conditioning)
    return np.r_[e.encode(theta[:12], conditioning), np.log1p(theta[12:])]
encode.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def decode(z, conditioning=None):
    z = np.asarray(z, float)
    if z.shape != (14,) or not np.isfinite(z).all() or np.any(z < 0):
        raise ValueError('Fourteen admissible transformed coordinates required')
    with np.errstate(over='raise', invalid='raise'):
        theta = np.r_[e.decode(z[:12], conditioning), np.expm1(z[12:])]
    return validate_theta(theta, conditioning)
decode.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def coordinate_bounds(conditioning, scenario):
    if scenario not in ('F1', 'F2'):
        raise ValueError('Only F1/F2 permitted')
    lower, upper = e.coordinate_bounds(conditioning, 'E1' if scenario == 'F1' else 'E2')
    return (np.r_[lower, 0.0, 0.0], np.r_[upper, np.inf, np.inf])
coordinate_bounds.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def check_scenario(theta, scenario):
    if scenario not in ('F1', 'F2'):
        raise ValueError('Only F1/F2 permitted')
    e.check_scenario(theta[:12], 'E1' if scenario == 'F1' else 'E2')
check_scenario.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def segment_parameter_at(t, theta, phase_inputs, conditioning=None, year_index=None):
    p = e.segment_parameter_at(t, theta[:12], phase_inputs, conditioning, year_index)
    year = int(phase_inputs.observations.years[year_index]) if year_index is not None else 2016 + float(t)
    b = 1.0 if year < 2019 else theta[11] if year < 2020 else theta[12] if year < 2022 else theta[13]
    return replace(p, PL=float(theta[8] * b), PH=float(theta[9] * b), PrC=float(theta[10] * b))
segment_parameter_at.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def parameter_at(t, theta, inputs, *, annual_year=None):
    year = min(2023, int(2016 + t)) if annual_year is None else int(annual_year)
    segment = inputs.segments[0 if year < 2022 else 1]
    return segment_parameter_at(t, theta, segment, inputs.conditioning, year - int(segment.observations.years[0]))
parameter_at.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

from hpv.calibrations.tr4._delegation import bind as _bind
__all__ = ('ARMS', 'COMPARTMENTS', 'COORDINATE_SCALES', 'INDICATORS', 'MODE', 'NAMES', 'PHYSICAL_SCALES', 'RATE_SCALES', 'ROOT', 'check_scenario', 'coordinate_bounds', 'decode', 'derivatives', 'e', 'encode', 'from_E', 'incidence_flows', 'initial_state', 'load', 'm0', 'm1', 'objectives', 'parameter_at', 'prepare_inputs', 'residual_from_counts', 'segment_parameter_at', 'sha', 'simulate', 'validate_theta', 'weights', 'write_csv', 'write_json')
__getattr__, __dir__ = _bind(__name__, {"simulate": ("hpv.calibrations.tr4.shared.integration.f", "simulate"), "prepare_inputs": ("hpv.calibrations.tr4.shared._inputs_f", "prepare_inputs")})
