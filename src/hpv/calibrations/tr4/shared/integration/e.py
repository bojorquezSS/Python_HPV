"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('_simulate_raw', 'simulate', 'simulate_segment')
__getattr__, __dir__ = _bind(__name__, {'_simulate_raw': ('hpv.models.tr4.four_transmission_blocks_experiment_E', '_simulate_raw'), 'simulate': ('hpv.models.tr4.four_transmission_blocks_experiment_E', 'simulate'), 'simulate_segment': ('hpv.models.tr4.four_transmission_blocks_experiment_E', 'simulate_segment')})
