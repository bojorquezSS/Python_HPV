"""Original M0 data contracts; legacy type paths and annotations are preserved."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class Conditioning:
    vf0: float = 0.027775595742206824
    cf0: float = 0.000318
    im0: float = 0.05
    gamma_f: float = 0.72
    gamma_m: float = 1.36
    r_I: float = 0.32
    r_L: float = 0.22
    eV: float = 0.93

Conditioning.__module__ = 'hpv.models.tr4.joint_temporal_calibration'

def _readonly(value, dtype=float):
    result = np.array(value, dtype=dtype, copy=True)
    result.setflags(write=False)
    return result

_readonly.__module__ = 'hpv.models.tr4.joint_temporal_calibration'

@dataclass(frozen=True)
class ObservationSet:
    years: np.ndarray
    counts: np.ndarray
    denominators: np.ndarray
    mask: np.ndarray
    scales: np.ndarray
    sample_counts: np.ndarray

ObservationSet.__module__ = 'hpv.models.tr4.joint_temporal_calibration'

@dataclass(frozen=True)
class PhaseInputs:
    observations: ObservationSet
    demographic: np.ndarray
    k_f: np.ndarray
    metadata: dict

PhaseInputs.__module__ = 'hpv.models.tr4.joint_temporal_calibration'

@dataclass(frozen=True)
class PreparedInputs:
    training: PhaseInputs
    validation: PhaseInputs
    conditioning: Conditioning
    provenance: dict

PreparedInputs.__module__ = 'hpv.models.tr4.joint_temporal_calibration'

