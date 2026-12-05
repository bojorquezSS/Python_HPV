"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('simulate', 'simulate_segment')
__getattr__, __dir__ = _bind(__name__, {'simulate': ('hpv.models.tr4.time_varying_progression_calibration', 'simulate'), 'simulate_segment': ('hpv.models.tr4.time_varying_progression_calibration', 'simulate_segment')})
