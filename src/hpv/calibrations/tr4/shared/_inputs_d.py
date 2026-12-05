"""Preserved candidate input provenance; no search or seeds."""
from dataclasses import replace
from . import _inputs_fixed as fixed

def prepare_inputs():
    source = fixed.prepare_inputs()
    provenance = dict(source.base.provenance, initial_conditions='If/L/H free; central prevalences seeds only', progression='shared b2 from start 2019', variant='D_epidemiological_seeds_Vf0_zero')
    inputs = replace(source.base, provenance=provenance)
    assert inputs.conditioning.vf0 == 0.0
    return (inputs, source)

prepare_inputs.__module__ = 'hpv.models.tr4.epidemiological_seed_time_varying_progression_calibration'

