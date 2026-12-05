"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('scientific_diagnostics',)
__getattr__, __dir__ = _bind(__name__, {'scientific_diagnostics': ('hpv.models.tr4.time_varying_beta_calibration', 'scientific_diagnostics')})
