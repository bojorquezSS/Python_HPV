"""Run unittest with UTF-8 inherited by Python CLI subprocesses.

Usage: python run_tests.py [unittest arguments]
With no arguments, discover the entire tests/test*.py suite without failfast.
Only the child test environment is configured; the calling shell is unchanged.
"""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def test_environment():
    env = os.environ.copy()
    env.update(PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    paths = [str(ROOT/'src'), str(ROOT/'tests')]
    if env.get('PYTHONPATH'):
        paths.append(env['PYTHONPATH'])
    env['PYTHONPATH'] = os.pathsep.join(paths)
    return env


def main():
    arguments = sys.argv[1:] or ['discover', '-s', 'tests', '-p', 'test*.py', '-v']
    return subprocess.run([sys.executable, '-B', '-X', 'utf8', '-m', 'unittest', *arguments],
                          cwd=ROOT, env=test_environment()).returncode


if __name__ == '__main__':
    raise SystemExit(main())
