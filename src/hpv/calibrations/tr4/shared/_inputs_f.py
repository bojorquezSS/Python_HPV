"""Preserved candidate input provenance; no search or seeds."""
from dataclasses import replace
from . import _inputs_e as e

def prepare_inputs():
    inputs, central = e.prepare_inputs()
    return (replace(inputs, provenance=dict(inputs.provenance, variant='F: four beta and four shared progression blocks')), central)

prepare_inputs.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

