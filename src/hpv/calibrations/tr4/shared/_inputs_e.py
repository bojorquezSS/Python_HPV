"""Preserved candidate input provenance; no search or seeds."""
from dataclasses import replace
from . import _inputs_d as d

def prepare_inputs():
    inputs, central = d.prepare_inputs()
    return (replace(inputs, provenance=dict(inputs.provenance, variant='E: four independent beta blocks')), central)

prepare_inputs.__module__ = 'hpv.models.tr4.four_transmission_blocks_experiment_E'

