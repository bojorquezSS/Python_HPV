"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('scientific_reading', 'write_report')
__getattr__, __dir__ = _bind(__name__, {'scientific_reading': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G_report', 'scientific_reading'), 'write_report': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G_report', 'write_report')})
