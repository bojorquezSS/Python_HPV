"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('simulate',)
__getattr__, __dir__ = _bind(__name__, {'simulate': ('hpv.models.tr4.time_varying_beta_calibration', 'simulate')})
