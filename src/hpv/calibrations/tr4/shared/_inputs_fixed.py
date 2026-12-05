"""Preserved central initial-state construction and provenance."""
from dataclasses import replace
from pathlib import Path
import inspect
import numpy as np
from hpv.parameters import initial_conditions as central_ci
from . import _inputs_zero as zero
from . import _contracts_fixed as fixed_contracts
from .families import m1
from .io import sha

def prepare_inputs():
    ci = central_ci.calculate_initial_conditions(coverage=0.0)
    base = zero.prepare_inputs()
    c = replace(base.conditioning, cf0=float(ci.pf['CI_C']), im0=float(ci.pm['CI_Im']))
    base = replace(base, conditioning=c)
    fixed = tuple((float(ci.pf[k]) for k in ('CI_If', 'CI_L', 'CI_H')))
    initial = tuple(m1.initial_state(np.r_[fixed, np.ones(6)], c))
    expected = (0.9686812, 0.0, 0.024, 0.0062832, 0.0007176, 0.000318, 0.95, 0.05)
    np.testing.assert_allclose(initial, expected, rtol=0, atol=2e-16)
    assert c.vf0 == 0.0 and initial[1] == 0.0
    names = ('CI_If', 'CI_Im', 'hpv16_L', 'prevalence_L', 'hpv16_H', 'prevalence_H', 'hpv16_C', 'prevalence_C_100k')
    source = dict(path='src/hpv/parameters/initial_conditions.py', sha256=sha(Path(central_ci.__file__)), original_defaults={k: inspect.signature(central_ci.calculate_initial_conditions).parameters[k].default for k in names}, explicit_experiment_override={'coverage': 0.0}, pf=ci.pf, pm=ci.pm, annual_vaccination_unchanged=True, initial_conditions_estimated=False)
    return fixed_contracts.Inputs(base, fixed, initial, source)

prepare_inputs.__module__ = 'hpv.models.tr4.fixed_epidemiological_initial_conditions_calibration'

