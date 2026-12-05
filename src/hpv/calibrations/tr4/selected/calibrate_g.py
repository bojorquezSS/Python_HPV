"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('prepare_directory', 'run', 'snapshot', 'verify_preservation')
__getattr__, __dir__ = _bind(__name__, {'prepare_directory': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G', 'prepare_directory'), 'run': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G', 'run'), 'snapshot': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G', 'snapshot'), 'verify_preservation': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G', 'verify_preservation')})
