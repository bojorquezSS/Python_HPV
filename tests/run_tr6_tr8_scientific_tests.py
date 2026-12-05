"""Run current scientific tests with documentation inaccessible.

Usage: python -B tests/run_tr6_tr8_scientific_tests.py
Historical certification is separately available with HPV_HISTORICAL_TESTS=1
and unittest discovery of test_baseline_package_integrity.py. Source snapshot
and revision-ledger assertions remain available by their original test IDs.
"""
from contextlib import ExitStack
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
MODULES = (
    'models.test_tr6_tr8_fixtures',
    'test_tr6_tr8_current_baseline',
    'test_tr6_tr8_scientific_contracts',
    'test_demography_modes',
    'test_demography_differentiated',
    'test_tr6_simulation',
    'test_tr8_simulation',
    'test_tr6',
    'test_tr8',
)
HISTORICAL_METHODS = {
    'test_tr6.Tr6Tests.test_source_snapshot',
    'test_tr8.Tr8Tests.test_source_snapshot',
    'test_demography_modes.DemographyModesTests.test_revision_record',
}


def install_guard():
    """Guard cold imports, reads, metadata queries and optimizer calls."""
    os.environ['HPV_SCIENTIFIC_TEST_GUARD'] = '1'
    blocked = tuple(os.path.normcase(os.path.join(str(ROOT), name))
                    for name in ('docs', 'docs_Anterior', 'audits'))

    def guard(path):
        if isinstance(path, (str, bytes, os.PathLike)):
            value = os.path.normcase(os.path.abspath(os.fsdecode(path)))
            if any(value == base or value.startswith(base + os.sep) for base in blocked):
                raise AssertionError('Scientific test accessed historical documentation: ' + value)

    def audit(event, args):
        if event in ('open', 'os.listdir', 'os.scandir', 'os.mkdir', 'os.remove', 'os.rmdir'):
            guard(args[0])

    sys.addaudithook(audit)
    original_resolve = Path.resolve

    def guarded_resolve(path, *args, **kwargs):
        guard(path)
        return original_resolve(path, *args, **kwargs)

    Path.resolve = guarded_resolve
    for name in ('stat', 'lstat'):
        original = getattr(os, name)

        def guarded(path, *args, _original=original, **kwargs):
            guard(path)
            return _original(path, *args, **kwargs)

        setattr(os, name, guarded)

    def profile(frame, event, arg):
        if event == 'call' and frame.f_code.co_name in {
            'least_squares', 'minimize', 'minimize_scalar', 'differential_evolution',
            'initializations', 'seeds', 'optimize_block',
        }:
            raise AssertionError('Optimization/search forbidden in scientific suite: ' + frame.f_code.co_name)

    sys.setprofile(profile)
    # CLI --help subprocesses must receive the same guard before any hpv import.
    original_run = subprocess.run

    def guarded_run(command, *args, **kwargs):
        if (isinstance(command, (list, tuple)) and len(command) >= 3
                and os.path.abspath(str(command[0])) == os.path.abspath(sys.executable)
                and str(command[1]) == '-B' and str(command[2]).endswith('.py')):
            bootstrap = (
                'import sys,runpy;sys.dont_write_bytecode=True;'
                'sys.path.insert(0,' + repr(str(ROOT / 'tests')) + ');'
                'from run_tr6_tr8_scientific_tests import install_guard;install_guard();'
                'sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name="__main__")'
            )
            command = [command[0], '-B', '-c', bootstrap, *command[2:]]
        return original_run(command, *args, **kwargs)

    subprocess.run = guarded_run


def scientific_suite():
    def leaves(suite):
        for test in suite:
            if isinstance(test, unittest.TestSuite):
                yield from leaves(test)
            else:
                yield test

    tests = unittest.defaultTestLoader.loadTestsFromNames(MODULES)
    return unittest.TestSuite(t for t in leaves(tests) if t.id() not in HISTORICAL_METHODS)


def main():
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / 'tests'))
    sys.path.insert(0, str(ROOT / 'src'))
    with tempfile.TemporaryDirectory(prefix='hpv_scientific_tests_') as temporary, ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, {'MPLCONFIGDIR': temporary}))
        install_guard()
        # Import first under the guard, then block RNG entry points for test execution.
        import numpy as np
        import scipy.optimize
        for module, names in ((np.random, ('seed', 'default_rng')),
                              (scipy.optimize, ('least_squares', 'minimize', 'minimize_scalar'))):
            for name in names:
                stack.enter_context(patch.object(module, name, side_effect=AssertionError('No optimization or seeds')))
        result = unittest.TextTestRunner(verbosity=2).run(scientific_suite())
        return int(not result.wasSuccessful())


if __name__ == '__main__':
    raise SystemExit(main())
