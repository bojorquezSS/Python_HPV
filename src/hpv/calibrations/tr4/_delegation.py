"""Lazy attribute delegation; scientific functions and globals remain in original modules."""
from importlib import import_module
import sys


def bind(module_name, exports):
    """Return module hooks without importing any implementation or copying its objects."""
    def get_attribute(name):
        try:
            source, attribute = exports[name]
        except KeyError:
            raise AttributeError(f"module {module_name!r} has no attribute {name!r}") from None
        return getattr(import_module(source), attribute)

    def directory():
        return sorted(set(vars(sys.modules[module_name])) | set(exports))

    return get_attribute, directory
