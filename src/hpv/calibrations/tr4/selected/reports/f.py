"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('write_report',)
__getattr__, __dir__ = _bind(__name__, {'write_report': ('hpv.models.tr4.four_progression_blocks_experiment_F_report', 'write_report')})
