"""Canonical weighted data contract and lazy views of distinct historical types."""
from dataclasses import dataclass
from . import _contracts_m0 as m0

@dataclass(frozen=True)
class Inputs:
    observations: m0.ObservationSet
    segments: tuple
    conditioning: m0.Conditioning
    provenance: dict

Inputs.__module__ = 'hpv.models.tr4.temporal_weighted_calibration'


from hpv.calibrations.tr4._delegation import bind as _bind
__all__ = ('Conditioning', '_readonly', 'ObservationSet', 'PhaseInputs', 'PreparedInputs', '_default', 'Inputs', 'FixedInitialConditionsInputs')
__getattr__, __dir__ = _bind(__name__, {
    **{n: ('hpv.calibrations.tr4.shared._contracts_m0', n) for n in ('Conditioning', '_readonly', 'ObservationSet', 'PhaseInputs', 'PreparedInputs')},
    '_default': ('hpv.models.tr4.joint_temporal_calibration', '_default'),
    'FixedInitialConditionsInputs': ('hpv.calibrations.tr4.shared._contracts_fixed', 'Inputs')})
