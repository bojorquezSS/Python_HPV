"""Resolve relocated result references without rewriting frozen manifests."""
from pathlib import Path
from contextlib import contextmanager
from contextvars import ContextVar
import os
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[3]
_LEXICAL_METADATA = ContextVar('hpv_lexical_result_metadata', default=False)


@contextmanager
def lexical_result_metadata():
    """Construct unused legacy reference constants without probing archived files.

    Only scientific-module initialization uses this scope. Actual input/output
    validation remains outside it and retains physical/symlink checks.
    """
    token = _LEXICAL_METADATA.set(True)
    try:
        yield
    finally:
        _LEXICAL_METADATA.reset(token)
RESULT_RELOCATIONS = (
    ('results/tr0', 'results/Tr0'),
    ('docs/tr0_figures', 'results/Tr0/visualizacion_referencia'),
    ('docs/tr0_main_sample', 'results/Tr0/muestra_principal'),
    ('docs/tr6_figures', 'results/Tr6/validacion_modelo'),
    ('docs/tr8_figures', 'results/Tr8/validacion_modelo'),
    ('docs/tr4_figures', 'results/Tr4/pruebas/validacion_modelo'),
    ('results/tr4_four_progression_blocks_experiment_F', 'results/Tr4/calibracion/F1'),
    ('results/tr4_joint_epidemiological_CI_experiment_G', 'results/Tr4/calibracion/G'),
    *tuple(('results/' + name, 'results/Tr4/pruebas/' + name) for name in (
        'tr4_stage2_initial_conditions', 'tr4_stage2_discrepancy',
        'tr4_constant_progression_audit', 'tr4_vaccination_scientific_audit',
        'tr4_vaccination_quinquennial_study', 'tr4_vaccination_population_selector',
        'tr4_epidemiological_plausibility', 'tr4_initial_conditions_progression_compatibility')),
    *tuple(('results/' + name, 'results/Tr4/historico/' + name) for name in (
        'retrospective_reconstruction', 'tr4_stage2_pl_calibration',
        'tr4_stage2_joint_least_squares', 'tr4_stage2_constrained_calibration',
        'tr4_constant_progression_calibration', 'tr4_joint_calibration',
        'tr4_time_varying_beta', 'tr4_temporal_weighted_calibration',
        'tr4_time_varying_progression', 'tr4_zero_initial_vaccination',
        'tr4_fixed_epidemiological_initial_conditions',
        'tr4_epidemiological_seed_time_varying_progression',
        'tr4_four_transmission_blocks_experiment_E', 'tr4_E2_F2_trajectory_comparison')),
)


def resolve_result_path(path, *, root=None, prefer_existing=False):
    """Map old project-relative result paths, preserving every internal suffix.

    Paths outside the project are rejected. Unmoved paths, including shared
    historical validation/migration packages, retain their original location.
    prefer_existing supports staged moves: use the old file until its canonical
    destination exists. It never creates aliases or duplicate result files.
    This function does not create, copy or modify files.
    """
    lexical = _LEXICAL_METADATA.get()
    absolute = (lambda value: Path(os.path.abspath(value))) if lexical else (lambda value: Path(value).resolve())
    root = absolute(root or PROJECT_ROOT)
    path = Path(str(path).replace('\\', '/'))
    if path.is_absolute():
        path = path.relative_to(root)
    original = candidate = absolute(root / path)
    if not candidate.is_relative_to(root):
        raise ValueError('Result reference escapes the project: ' + str(path))
    parts = path.parts
    for old, new in RESULT_RELOCATIONS:
        prefix = Path(old).parts
        if tuple(p.casefold() for p in parts[:len(prefix)]) == tuple(p.casefold() for p in prefix):
            candidate = absolute(root / new / Path(*parts[len(prefix):]))
            break
    if not candidate.is_relative_to(root):
        raise ValueError('Relocated result escapes the project: ' + str(path))
    if prefer_existing and not lexical and not candidate.exists() and original.exists():
        return original
    return candidate


def bind_tr4_result_references():
    """Rebind only legacy Path references; leave pinned F/E/G sources unchanged.

    Called at the common input boundary. No numerical functions, arrays, inputs
    or archived manifests are replaced. Repeated calls support group-by-group
    moves and modules imported after a previous call.
    """
    modules = ('time_varying_beta_calibration', 'temporal_weighted_calibration',
        'time_varying_progression_calibration', 'zero_initial_vaccination_calibration',
        'fixed_epidemiological_initial_conditions_calibration',
        'epidemiological_seed_time_varying_progression_calibration',
        'four_transmission_blocks_experiment_E', 'four_progression_blocks_experiment_F',
        'joint_epidemiological_CI_experiment_G')
    names = ('REFERENCE_ROOT', 'REFERENCE', 'REFERENCES', 'REFERENCE_A',
             'REFERENCE_B', 'F_ROOT', 'HISTORY_M1', 'HISTORICAL_M3', 'BASELINE')
    changes = []
    for name in modules:
        module = sys.modules.get('hpv.models.tr4.' + name)
        if module is None:
            continue
        for attribute in names:
            value = getattr(module, attribute, None)
            if isinstance(value, Path):
                replacement = resolve_result_path(value, prefer_existing=True)
            elif isinstance(value, dict) and value and all(isinstance(p, Path) for p in value.values()):
                replacement = {key: resolve_result_path(p, prefer_existing=True) for key, p in value.items()}
            else:
                continue
            if replacement != value:
                setattr(module, attribute, replacement)
                changes.append((name, attribute))
    return changes


def resolve_result_reference(path):
    """Resolve a legacy input while preserving support for external input files."""
    path = Path(path)
    if path.is_absolute() and not path.resolve().is_relative_to(PROJECT_ROOT):
        return path
    return resolve_result_path(path, prefer_existing=True)
