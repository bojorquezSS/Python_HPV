"""Lazy delegation view; implementation and globals remain at the registered origins."""
from hpv.calibrations.tr4._delegation import bind as _bind

__all__ = ('PROJECT_ROOT', 'RESULT_RELOCATIONS', 'bind_tr4_result_references', 'resolve_result_path', 'resolve_result_reference')
__getattr__, __dir__ = _bind(__name__, {'PROJECT_ROOT': ('hpv.utils.result_paths', 'PROJECT_ROOT'), 'RESULT_RELOCATIONS': ('hpv.utils.result_paths', 'RESULT_RELOCATIONS'), 'bind_tr4_result_references': ('hpv.utils.result_paths', 'bind_tr4_result_references'), 'resolve_result_path': ('hpv.utils.result_paths', 'resolve_result_path'), 'resolve_result_reference': ('hpv.utils.result_paths', 'resolve_result_reference')})
