"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('focal_identifiability', 'scientific_diagnostics')
__getattr__, __dir__ = _bind(__name__, {'focal_identifiability': ('hpv.models.tr4.time_varying_progression_calibration', 'focal_identifiability'), 'scientific_diagnostics': ('hpv.models.tr4.time_varying_progression_calibration', 'scientific_diagnostics')})
