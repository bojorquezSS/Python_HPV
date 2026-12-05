"""Distinct central-CI contract; the public type remains legacy Inputs."""
from dataclasses import dataclass
from . import contracts as w

@dataclass(frozen=True)
class Inputs:
    base: w.Inputs
    fixed: tuple
    initial: tuple
    source: dict

    @property
    def conditioning(self):
        return self.base.conditioning

    @property
    def observations(self):
        return self.base.observations

    @property
    def segments(self):
        return self.base.segments

Inputs.__module__ = 'hpv.models.tr4.fixed_epidemiological_initial_conditions_calibration'

