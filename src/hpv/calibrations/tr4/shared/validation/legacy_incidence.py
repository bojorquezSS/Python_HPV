"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('incidence_flows',)
__getattr__, __dir__ = _bind(__name__, {'incidence_flows': ('hpv.models.tr4.stage2_diagnostics', 'incidence_flows')})
