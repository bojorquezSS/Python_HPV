"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('_save_outcome',)
__getattr__, __dir__ = _bind(__name__, {'_save_outcome': ('hpv.models.tr4.four_transmission_blocks_experiment_E', '_save_outcome')})
