"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('initial_state', 'simulate')
__getattr__, __dir__ = _bind(__name__, {'initial_state': ('hpv.models.tr4.zero_initial_vaccination_calibration', 'initial_state'), 'simulate': ('hpv.models.tr4.zero_initial_vaccination_calibration', 'simulate')})
