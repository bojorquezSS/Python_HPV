"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('e_initializations', 'f_initializations', 'g_initializations', 'g_reference_theta')
__getattr__, __dir__ = _bind(__name__, {'e_initializations': ('hpv.models.tr4.four_transmission_blocks_experiment_E', 'initializations'), 'f_initializations': ('hpv.models.tr4.four_progression_blocks_experiment_F', 'initializations'), 'g_initializations': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G', 'initializations'), 'g_reference_theta': ('hpv.models.tr4.joint_epidemiological_CI_experiment_G', 'reference_theta')})
