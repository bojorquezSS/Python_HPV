"""Keep legacy mock destinations and function globals synchronized with moved support."""
from importlib import import_module
import sys
from types import ModuleType

_targets = {}
_links = {}


class _LinkedModule(ModuleType):
    def __getattribute__(self, name):
        module_name = ModuleType.__getattribute__(self, '__name__')
        target = _targets.get((module_name, name))
        if target is not None:
            return getattr(import_module(target[0]), target[1])
        return ModuleType.__getattribute__(self, name)

    def __setattr__(self, name, value):
        module_name = ModuleType.__getattribute__(self, '__name__')
        target = _targets.get((module_name, name))
        if target is not None:
            setattr(import_module(target[0]), target[1], value)
            return
        ModuleType.__setattr__(self, name, value)
        for legacy_name, legacy_attr in _links.get((module_name, name), ()):
            legacy = sys.modules.get(legacy_name)
            if legacy is not None:
                ModuleType.__setattr__(legacy, legacy_attr, value)

    def __delattr__(self, name):
        module_name = ModuleType.__getattribute__(self, '__name__')
        target = _targets.get((module_name, name))
        if target is not None:
            delattr(import_module(target[0]), target[1])
            return
        ModuleType.__delattr__(self, name)
        for legacy_name, legacy_attr in _links.get((module_name, name), ()):
            legacy = sys.modules.get(legacy_name)
            if legacy is not None and legacy_attr in vars(legacy):
                ModuleType.__delattr__(legacy, legacy_attr)


def bind_legacy(module_name, bindings):
    """Link only explicitly moved names; do not redirect unrelated imported aliases."""
    legacy = sys.modules[module_name]
    legacy.__class__ = _LinkedModule
    for name, (target_name, target_attr) in bindings.items():
        canonical = import_module(target_name)
        canonical.__class__ = _LinkedModule
        _targets[module_name, name] = (target_name, target_attr)
        links = _links.setdefault((target_name, target_attr), [])
        if (module_name, name) not in links:
            links.append((module_name, name))
        ModuleType.__setattr__(legacy, name, getattr(canonical, target_attr))
