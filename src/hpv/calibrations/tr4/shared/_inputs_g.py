"""Preserved candidate input provenance; no search or seeds."""
from dataclasses import replace
from . import _inputs_f as f

def prepare_inputs():
    inputs, central = f.prepare_inputs()
    return (replace(inputs, provenance=dict(inputs.provenance, variant='G: jointly bounded conditional CI')), central)

prepare_inputs.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

