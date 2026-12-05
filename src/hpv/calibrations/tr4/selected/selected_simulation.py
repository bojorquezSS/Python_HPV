"""Scientific F1/G simulation, selected reproduction and explicit provenance audit."""
import argparse
import csv
from dataclasses import asdict, fields
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
from uuid import uuid4

import numpy as np
import scipy
from hpv.utils.result_paths import resolve_result_path, bind_tr4_result_references, lexical_result_metadata

with lexical_result_metadata():
    from hpv.models.tr4 import four_progression_blocks_experiment_F as f
    from hpv.models.tr4 import joint_epidemiological_CI_experiment_G as g

from hpv.calibrations.tr4.shared._contracts_m0 import Conditioning, ObservationSet, PhaseInputs, _readonly
from hpv.calibrations.tr4.shared.contracts import Inputs


from hpv.utils.result_paths import PROJECT_ROOT as ROOT
SCIENTIFIC_CONFIGURATION = Path(__file__).with_name('scientific_configuration.json')
REFERENCES = {
    'F1': Path('results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4'),
    'G': Path('results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01'),
}
TEMPORAL_ROOT = Path('results/tr4_temporal_weighted_calibration/run_20261109_76b69df2')
TEMPORAL_DEPENDENCIES = tuple(TEMPORAL_ROOT / name for name in (
    'common_configuration.json', 'observations_all_fit.csv', 'scales.csv',
    'external_input_nodes.csv'))
COMPARISON_LIMITS = dict(states=1e-11, counts=1e-8, accumulations=1e-8,
                         objective=1e-11, time=1e-12)



def project_path(relative):
    """Resolve portable project-relative paths and reject escapes, including symlinks."""
    relative = Path(relative)
    if relative.is_absolute() or relative.drive:
        raise ValueError('Use a project-relative path: ' + str(relative))
    resolved = (ROOT / relative).resolve()
    if resolved == ROOT or not resolved.is_relative_to(ROOT):
        raise ValueError('Path must stay inside the project: ' + str(relative))
    return resolve_result_path(relative, root=ROOT, prefer_existing=True)
project_path.__module__ = 'hpv.models.tr4.selected_simulation'

def relative_path(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()
relative_path.__module__ = 'hpv.models.tr4.selected_simulation'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
sha.__module__ = 'hpv.models.tr4.selected_simulation'

def read_json(path):
    with Path(path).open(encoding='utf-8-sig') as stream:
        return json.load(stream)
read_json.__module__ = 'hpv.models.tr4.selected_simulation'

def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))
read_csv.__module__ = 'hpv.models.tr4.selected_simulation'

def require_files(paths):
    missing = [relative_path(p) for p in paths if not p.is_file()]
    if missing:
        raise FileNotFoundError('Missing required files: ' + ', '.join(missing))
require_files.__module__ = 'hpv.models.tr4.selected_simulation'

def verify_hashes(manifest):
    """Explicit historical-reference check; not a certificate of current code identity."""
    mismatches = {}
    for name, digest in manifest.items():
        path = project_path(name)
        require_files([path])
        if sha(path) != digest:
            mismatches[name] = digest
    if mismatches:
        from hpv.calibrations.tr4.shared._identity import verify_archived_sources
        try:
            verify_archived_sources(mismatches, ROOT, check_active_identity=False)
        except (OSError, ValueError, KeyError) as exc:
            raise ValueError('Archived source/reference hash mismatch: ' + ', '.join(mismatches)) from exc
verify_hashes.__module__ = 'hpv.models.tr4.selected_simulation'

def load_candidate(calibration, *, vaccination_formulation=None):
    """Build the selected scientific inputs without reading historical evidence."""
    if calibration not in REFERENCES:
        raise ValueError('Calibration must be F1 or G')
    config = read_json(SCIENTIFIC_CONFIGURATION)
    formulation = config.get('vaccination_formulation', 'weighted_coverage') if vaccination_formulation is None else vaccination_formulation
    module = f if calibration == 'F1' else g
    if config['schema_version'] != 1 or config['model'] != 'Tr4':
        raise ValueError('Unsupported scientific configuration')
    if (config['parameter_names'] != list(module.NAMES) or len(module.NAMES) != 14
            or config['compartments'] != list(module.COMPARTMENTS)
            or config['indicators'] != list(module.INDICATORS)
            or config['demography_mode'] != module.MODE):
        raise ValueError('Scientific names, compartments, indicators or demography differ')
    numerical = config['integration']
    expected_numerical = dict(method='LSODA', rtol=1e-11, atol=1e-14, max_step=0.2,
                              dense=True, check_quadrature=True,
                              dense_samples_per_annual_interval=101,
                              quadrature=dict(epsabs=1e-12, epsrel=1e-8, limit=100))
    if numerical != expected_numerical:
        raise ValueError('Scientific integration settings differ from the F/G engine')
    calendar = config['calendar']
    expected_blocks = [(2016, 2019, 1.0, 1.0), (2019, 2020, 'a2', 'b2'),
                       (2020, 2022, 'a3', 'b3'), (2022, 2024, 'a4', 'b4')]
    blocks = [(b['start_year'], b['end_year_exclusive'], b['transmission_multiplier'],
               b['progression_multiplier']) for b in calendar['parameter_blocks']]
    if (calendar['origin_year'] != 2016 or calendar['end_year_exclusive'] != 2024
            or calendar['provider_closures'] != [2021, 2023] or blocks != expected_blocks
            or calendar['time_units'] != 'years_since_2016'
            or calendar['provider_interpolation'] != 'existing segment_parameter_at; preserve each segment interpolation and closure'
            or calendar['annual_endpoint_policy'] != 'provider fixed to the integrated annual year through its final endpoint'
            or calendar['state_transition'] != 'carry all eight states across annual and 2022 segment boundaries'
            or calendar['accumulator_transition'] != 'reset four annual accumulators to zero at each annual start'
            or calendar['provider_phase_labels_are_not_validation_sets'] is not True):
        raise ValueError('Scientific calendar or transition policy differs')

    def observations(spec):
        years = np.asarray(spec['years'])
        mask = np.asarray(spec['mask'])
        if years.ndim != 1 or not np.issubdtype(years.dtype, np.integer) or mask.dtype != bool:
            raise ValueError('Observation years and mask require integer/bool values')
        obs = ObservationSet(**{field.name: _readonly(spec[field.name],
            bool if field.name == 'mask' else int if field.name in ('years', 'sample_counts') else float)
            for field in fields(ObservationSet)})
        if (obs.counts.shape != (len(years), 4) or obs.mask.shape != obs.counts.shape
                or obs.denominators.shape != (len(years),) or obs.scales.shape != (4,)
                or obs.sample_counts.shape != (4,) or not np.array_equal(np.isfinite(obs.counts), obs.mask)
                or np.any(obs.counts[obs.mask] <= 0)
                or not np.isfinite(obs.denominators).all() or np.any(obs.denominators <= 0)
                or not np.isfinite(obs.scales).all() or np.any(obs.scales <= 0)):
            raise ValueError('Invalid scientific observations, denominators or scales')
        return obs

    raw = config['inputs']
    conditioning = Conditioning(**raw['conditioning'])
    c_values = np.array(list(asdict(conditioning).values()), dtype=float)
    if (not np.isfinite(c_values).all() or np.any(c_values < 0)
            or conditioning.vf0 != 0.0 or not 0 <= conditioning.im0 <= 1
            or not 0 <= conditioning.eV <= 1):
        raise ValueError('Invalid scientific conditioning')
    segments = tuple(PhaseInputs(observations(p['observations']), _readonly(p['demographic']),
                                 _readonly(p['k_f']), p['metadata']) for p in raw['segments'])
    if len(segments) != 2:
        raise ValueError('Exactly two original provider segments are required')
    for segment, years in zip(segments, (np.arange(2016, 2022), np.arange(2022, 2024))):
        if (not np.array_equal(segment.observations.years, years)
                or segment.metadata['closure_year'] != int(years[-1])
                or segment.demographic.shape != (len(years), 3) or segment.k_f.shape != (len(years),)
                or not np.isfinite(segment.demographic).all() or np.any(segment.demographic < 0)
                or not np.isfinite(segment.k_f).all() or np.any(segment.k_f < 0)):
            raise ValueError('Invalid scientific provider nodes or closures')
    inputs = Inputs(observations(raw['observations']), segments, conditioning, raw['provenance'])
    obs = inputs.observations
    if (not np.array_equal(obs.years, np.arange(2016, 2024)) or obs.mask.sum() != 31
            or obs.mask[0, 3] or not obs.mask[:, :3].all() or not obs.mask[1:, 3].all()
            or not np.array_equal(obs.sample_counts, obs.mask.sum(axis=0))
            or not np.array_equal(obs.scales, np.nanmean(obs.counts, axis=0))
            or not np.array_equal(obs.counts, np.vstack([s.observations.counts for s in segments]), equal_nan=True)
            or not np.array_equal(obs.denominators, np.concatenate([s.observations.denominators for s in segments]))):
        raise ValueError('The 31 scientific observations or provider partitions differ')
    processing = config['observation_processing']
    if (processing['arm'] != 'B_temporal' or processing['comparable_observations'] != 31
            or processing['annual_prediction_cells'] != 32
            or processing['missing_observation'] != dict(year=2016, indicator='CC')
            or not np.array_equal(processing['temporal_weights'], module.weights(obs, 'B_temporal'))):
        raise ValueError('Scientific observation weighting differs')
    selected = config['candidates'][calibration]
    if set(selected['parameters']) != set(module.NAMES):
        raise ValueError('Exactly fourteen named physical parameters are required')
    theta = _readonly([selected['parameters'][name] for name in module.NAMES])
    module.validate_theta(theta, conditioning)
    module.check_scenario(theta, calibration)
    if not np.array_equal(module.initial_state(theta, conditioning), selected['initial_state']):
        raise ValueError('Scientific initial state differs from the selected parameters')
    policy = selected['initial_condition_policy']
    if calibration == 'G':
        domains = {name: [float(lo), float(hi)] for name, lo, hi in zip(module.NAMES[:3], module.LOWER, module.UPPER)}
        if policy.get('conditional_domains') != domains or policy.get('domain_interpretation') != module.INTERPRETATION:
            raise ValueError('Scientific conditional G domains differ')
    elif 'conditional_domains' in policy:
        raise ValueError('G domains must not be imposed on F1')
    # Reference paths are inert metadata here; no existence checks or reads.
    with lexical_result_metadata():
        reference = resolve_result_path(REFERENCES[calibration], root=ROOT)
    contract = dict(names=list(module.NAMES), conditioning=asdict(conditioning),
                    strict_rtol=numerical['rtol'], strict_atol=numerical['atol'], max_step=numerical['max_step'])
    candidate = dict(calibration=calibration, module=module, reference=reference, folder=reference / calibration,
                theta=theta, inputs=inputs, contract=contract,
                selected=dict(model=calibration, theta=dict(zip(module.NAMES, theta))),
                tolerances=dict(rtol=numerical['rtol'], atol=numerical['atol']),
                files={SCIENTIFIC_CONFIGURATION}, scientific_configuration=config)
    from .vaccination_formulations import with_vaccination_formulation
    updated = with_vaccination_formulation(candidate, vaccination_formulation=formulation)
    if formulation == 'weighted_rate':
        # Preserve the historical provider metadata as well as its exact rates.
        for original, rebuilt in zip(inputs.segments, updated['inputs'].segments):
            np.testing.assert_array_equal(original.k_f, rebuilt.k_f)
        updated['inputs'] = inputs
    return updated
load_candidate.__module__ = 'hpv.models.tr4.selected_simulation'


def _load_archived_candidate(calibration):
    if calibration not in REFERENCES:
        raise ValueError('Calibration must be F1 or G')
    module = f if calibration == 'F1' else g
    bind_tr4_result_references()
    reference = project_path(REFERENCES[calibration])
    folder = reference / calibration
    files = [reference / name for name in ('execution_contract.json', 'source_hashes.json', 'observations_all_fit.csv')]
    files += [folder / name for name in ('selected_solution.json', 'configuration.json', 'selection_freeze_manifest.json', 'numerical_checks.json', 'initial_conditions.csv', 'annual_predictions_2016_2023.csv', 'trajectories.csv', 'annual_accumulation_curves.csv', 'boundary_states.json')]
    files += [project_path(p) for p in TEMPORAL_DEPENDENCIES]
    require_files(files)
    source_hashes = read_json(reference / 'source_hashes.json')
    from hpv.calibrations.tr4.shared._identity import verify_archived_sources
    identity_files = verify_archived_sources(source_hashes, ROOT, check_active_identity=False)
    frozen = read_json(folder / 'selection_freeze_manifest.json')
    verify_hashes({relative_path(folder / name): digest for name, digest in frozen.items()})
    contract = read_json(reference / 'execution_contract.json')
    selected = read_json(folder / 'selected_solution.json')
    if selected['model'] != calibration or contract['names'] != list(module.NAMES):
        raise ValueError('Archived calibration/parameter names do not match')
    if set(selected['theta']) != set(module.NAMES) or len(module.NAMES) != 14:
        raise ValueError('Exactly fourteen named physical parameters are required')
    theta = np.array([selected['theta'][name] for name in module.NAMES], dtype=float)
    inputs, _ = module.prepare_inputs()
    module.validate_theta(theta, inputs.conditioning)
    module.check_scenario(theta, calibration)
    if asdict(inputs.conditioning) != contract['conditioning']:
        raise ValueError('Archived conditioning differs from current inputs')
    tolerances = dict(rtol=contract['strict_rtol'], atol=contract['strict_atol'])
    numerical = read_json(folder / 'numerical_checks.json')
    if tolerances != dict(rtol=1e-11, atol=1e-14) or contract['max_step'] != 0.2 or numerical['method'] != 'LSODA' or (numerical['demography_mode'] != module.MODE) or any((numerical[key] != value for key, value in tolerances.items())):
        raise ValueError('Unsupported or inconsistent archived strict integration contract')
    files += list(identity_files)
    files += [project_path(name) for name in source_hashes]
    files += [folder / name for name in frozen]
    return dict(calibration=calibration, module=module, reference=reference, folder=folder, theta=theta, inputs=inputs, contract=contract, selected=selected, tolerances=tolerances, files=set(files))

def audit_candidate(calibration):
    """Explicit read-only historical audit; never simulate or certify a new active revision."""
    archived = _load_archived_candidate(calibration)
    scientific = load_candidate(calibration, vaccination_formulation='weighted_rate')
    if not np.array_equal(archived['theta'], scientific['theta']):
        raise ValueError('Scientific parameters differ from the historical selection')
    if asdict(archived['inputs'].conditioning) != asdict(scientific['inputs'].conditioning):
        raise ValueError('Scientific conditioning differs from the historical selection')
    for actual, expected in [(scientific['inputs'].observations, archived['inputs'].observations),
                             *[(a.observations, b.observations) for a, b in zip(scientific['inputs'].segments, archived['inputs'].segments)]]:
        if any(not np.array_equal(getattr(actual, field.name), getattr(expected, field.name), equal_nan=True)
               for field in fields(ObservationSet)):
            raise ValueError('Scientific observations differ from the historical selection')
    for actual, expected in zip(scientific['inputs'].segments, archived['inputs'].segments):
        if (not np.array_equal(actual.demographic, expected.demographic)
                or not np.array_equal(actual.k_f, expected.k_f) or actual.metadata != expected.metadata):
            raise ValueError('Scientific provider nodes/calendars differ from the historical selection')
    return dict(passed=True, calibration=calibration, operation='historical_provenance_audit',
                historical_sources_verified=True, selected_files_verified=True,
                scientific_configuration_matches_selection=True,
                active_revision_identity_checked=False, simulation_executed=False)
audit_candidate.__module__ = 'hpv.models.tr4.selected_simulation'

def simulate_candidate(candidate, *, vaccination_formulation=None):
    """Propagate the candidate's formula unless an explicit override is supplied."""
    formulation = vaccination_formulation if vaccination_formulation is not None else candidate.get('vaccination_formulation', 'weighted_coverage')
    from .vaccination_formulations import with_vaccination_formulation
    candidate = with_vaccination_formulation(candidate, vaccination_formulation=formulation)
    return candidate['module'].simulate(candidate['theta'], candidate['inputs'], **candidate['tolerances'], dense=True, check_quadrature=True)
simulate_candidate.__module__ = 'hpv.models.tr4.selected_simulation'

def compare_candidate(candidate, result):
    """Compare all states, 32 predictions, 31 observations and annual accumulators."""
    module, inputs, folder = (candidate['module'], candidate['inputs'], candidate['folder'])
    selected_reference = read_json(folder / 'selected_solution.json')
    years = list(map(int, inputs.observations.years))
    keys = [(year, name) for year in years for name in module.INDICATORS]
    annual = read_csv(folder / 'annual_predictions_2016_2023.csv')
    observed = read_csv(candidate['reference'] / 'observations_all_fit.csv')

    def indexed(rows):
        table = {(int(r['year']), r['indicator']): r for r in rows}
        if len(rows) != 32 or len(table) != 32 or set(table) != set(keys):
            raise ValueError('Expected exactly 32 unique year/indicator reference rows')
        return table
    annual, observed = (indexed(annual), indexed(observed))
    counts = np.array([float(annual[key]['predicted']) for key in keys]).reshape(8, 4)
    observed_errors = []
    for i, year in enumerate(years):
        for j, name in enumerate(module.INDICATORS):
            row, obs = (annual[year, name], observed[year, name])
            included = bool(inputs.observations.mask[i, j])
            if obs['included'] != str(included) or bool(row['observed']) != included or float(obs['denominator']) != inputs.observations.denominators[i]:
                raise ValueError('Observation mask or denominator differs from archive')
            if included:
                value = float(inputs.observations.counts[i, j])
                observed_errors.extend([abs(float(row['observed']) - value), abs(float(obs['observed']) - value)])
            elif obs['observed']:
                raise ValueError('Missing CC 2016 observation must remain absent')
    if inputs.observations.mask.sum() != 31 or max(observed_errors) != 0:
        raise ValueError('The 31 archived observations have changed')
    trajectory = read_csv(folder / 'trajectories.csv')
    states = np.array([[float(r[n]) for n in module.COMPARTMENTS] for r in trajectory])
    times = np.array([float(r['t']) for r in trajectory])
    calendar = np.array([float(r['year']) for r in trajectory])
    curves = read_csv(folder / 'annual_accumulation_curves.csv')
    accumulations = np.array([[float(r[k]) for k in ('year', 'month', *module.INDICATORS)] for r in curves])
    boundaries = read_json(folder / 'boundary_states.json')
    if boundaries['years'] != list(range(2016, 2025)):
        raise ValueError('Archived boundary calendar differs')

    def difference(actual, expected):
        actual, expected = (np.asarray(actual), np.asarray(expected))
        if actual.shape != expected.shape or not np.isfinite(actual).all() or (not np.isfinite(expected).all()):
            raise ValueError('Reference shape or finite-value check failed')
        return float(np.max(np.abs(actual - expected)))
    objectives = module.objectives(result['counts'], inputs.observations, 'B_temporal')
    metrics = dict(max_state_difference=difference(result['states'], states), max_time_difference=difference(result['times'], times), max_calendar_difference=difference(result['times'] + 2016, calendar), max_annual_prediction_difference=difference(result['counts'], counts), max_comparable_prediction_difference=difference(result['counts'][inputs.observations.mask], counts[inputs.observations.mask]), max_observed_data_difference=max(observed_errors), max_boundary_state_difference=difference(result['boundary_states'], boundaries['states']), max_accumulation_difference=difference(np.asarray(result['annual_curves'])[:, 2:], accumulations[:, 2:]), max_accumulation_calendar_difference=difference(np.asarray(result['annual_curves'])[:, :2], accumulations[:, :2]), max_objective_difference=max((abs(objectives[k] - selected_reference[k]) for k in ('J_bal', 'J_raw', 'J_uniform'))))
    limits = COMPARISON_LIMITS
    passed = metrics['max_state_difference'] <= limits['states'] and metrics['max_boundary_state_difference'] <= limits['states'] and (metrics['max_annual_prediction_difference'] <= limits['counts']) and (metrics['max_accumulation_difference'] <= limits['accumulations']) and (metrics['max_objective_difference'] <= limits['objective']) and (max((metrics[k] for k in ('max_time_difference', 'max_calendar_difference', 'max_accumulation_calendar_difference'))) <= limits['time'])
    return dict(passed=passed, comparable_observations=31, annual_predictions=32, trajectory_shape=list(result['states'].shape), limits=limits, **metrics, objectives=objectives)
compare_candidate.__module__ = 'hpv.models.tr4.selected_simulation'

def _verify_runtime_files(expected):
    """Check this execution's current sources/inputs, never historical identity."""
    changed = [name for name, digest in expected.items() if sha(ROOT / name) != digest]
    if changed:
        raise ValueError('Runtime input/source changed: ' + ', '.join(changed))


def _comparison_files(candidate):
    """Numerical reference data only; no source/protocol/freeze manifests."""
    return {candidate['reference'] / 'observations_all_fit.csv',
            *(candidate['folder'] / name for name in (
                'selected_solution.json', 'annual_predictions_2016_2023.csv',
                'trajectories.csv', 'annual_accumulation_curves.csv', 'boundary_states.json'))}


def run(calibration, output=None, *, operation='simulate', vaccination_formulation=None):
    if calibration not in REFERENCES:
        raise ValueError('Calibration must be F1 or G')
    if operation not in ('simulate', 'reproduce'):
        raise ValueError('Use simulate/reproduce; audit_candidate is a separate read-only operation')
    if output is None:
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
        output = Path('results/Tr4/simulaciones') / calibration / ('run_' + stamp + '_' + uuid4().hex[:8])
    destination = project_path(output)
    if destination.exists():
        raise FileExistsError('Output must be a new directory: ' + relative_path(destination))
    from .selected_simulation_figures import write_figures
    import matplotlib
    if operation == 'reproduce':
        if vaccination_formulation not in (None, 'weighted_rate'):
            raise ValueError('Historical reproduction requires weighted_rate')
        vaccination_formulation = 'weighted_rate'
    candidate = load_candidate(calibration, vaccination_formulation=vaccination_formulation)
    source_files = {Path(m.__file__).resolve() for name, m in list(sys.modules.items()) if name == 'hpv' or name.startswith('hpv.') if getattr(m, '__file__', None)}
    files = candidate['files'] | source_files | {Path(__file__).resolve()}
    if operation == 'reproduce':
        references = _comparison_files(candidate)
        require_files(references)
        files |= references
    before = {relative_path(p): sha(p) for p in sorted(files)}
    result = simulate_candidate(candidate)
    if operation == 'reproduce':
        verification = compare_candidate(candidate, result)
        verification.update(operation=operation, comparison_performed=True)
    else:
        verification = dict(passed=True, operation=operation, comparison_performed=False,
                            comparable_observations=int(candidate['inputs'].observations.mask.sum()),
                            annual_predictions=int(result['counts'].size),
                            trajectory_shape=list(result['states'].shape), numerical_checks=result['checks'])
    _verify_runtime_files(before)
    destination.mkdir(parents=True, exist_ok=False)
    try:
        f.write_json(destination / 'verification.json', verification)
        if not verification['passed']:
            raise ValueError('Archived reproduction tolerances exceeded; see verification.json')
        f._save_outcome(destination, candidate['theta'], candidate['inputs'], result, 'B_temporal')
        f.write_json(destination / 'parameters.json', dict(zip(f.NAMES, candidate['theta'])))
        f.write_json(destination / 'numerical_checks.json', result['checks'])
        inputs = candidate['inputs']
        configuration = dict(vaccination_formulation=candidate['vaccination_formulation'], operation='selected_parameter_simulation', calibration=calibration, selected_operation=operation, reference=relative_path(candidate['folder']) if operation == 'reproduce' else None, scientific_configuration=relative_path(SCIENTIFIC_CONFIGURATION), output=relative_path(destination), parameter_names=f.NAMES, conditioning=asdict(inputs.conditioning), demography_mode=candidate['module'].MODE, method='LSODA', **candidate['tolerances'], max_step=candidate['contract']['max_step'], dense=True, check_quadrature=True, fit_years=[2016, 2023], end_year_exclusive=2024, observations=31, optimizer_called=False, seeds_generated=False, temporal_dependencies=[], resolved_temporal_dependencies=[], segments=[dict(years=s.observations.years, demographic=s.demographic, k_f=s.k_f, metadata=s.metadata) for s in inputs.segments], observation_years=inputs.observations.years, observation_counts=np.where(inputs.observations.mask, inputs.observations.counts, 0), observation_mask=inputs.observations.mask, denominators=inputs.observations.denominators, scales=inputs.observations.scales, provenance=inputs.provenance, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, matplotlib=matplotlib.__version__), created_utc=datetime.now(timezone.utc).isoformat())
        f.write_json(destination / 'configuration.json', configuration)
        figures = write_figures(destination, calibration, result, inputs)
        _verify_runtime_files(before)
        f.write_json(destination / 'sources.json', dict(sha256=before, temporal_dependencies=[], original_files_unchanged=True,
                                                       scope='current_scientific_inputs_and_loaded_sources'))
        products = {p.relative_to(destination).as_posix(): sha(p) for p in sorted(destination.rglob('*')) if p.is_file()}
        f.write_json(destination / 'manifest.json', dict(status='complete', calibration=calibration, operation='simulation_without_recalibration', files_sha256=products, figures=figures))
    except Exception as exc:
        f.write_json(destination / 'failure.json', dict(status='failed', error=type(exc).__name__, message=str(exc), calibration=calibration))
        raise
    return destination
run.__module__ = 'hpv.models.tr4.selected_simulation'

def reproduce(calibration, output=None):
    """Same simulation plus numerical comparison, without historical provenance audit."""
    return run(calibration, output, operation='reproduce')
reproduce.__module__ = 'hpv.models.tr4.selected_simulation'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--calibration', required=True, choices=tuple(REFERENCES))
    parser.add_argument('--output', type=Path, help='New project-relative folder; default: results/Tr4/simulaciones/<candidate>/run_*')
    parser.add_argument('--operation', choices=('simulate', 'reproduce', 'audit'), default='simulate',
                        help='Scientific simulation (default), numerical comparison, or read-only historical audit')
    parser.add_argument('--vaccination-formulation', choices=('weighted_coverage', 'weighted_rate'), default=None,
                        help='Default: scientific configuration; reproduce uses historical weighted_rate')
    args = parser.parse_args(argv)
    if args.operation == 'audit' and args.output is not None:
        parser.error('Audit creates no output files; omit --output')
    try:
        if args.operation == 'audit':
            print(json.dumps(audit_candidate(args.calibration)))
            return
        destination = run(args.calibration, args.output, operation=args.operation, vaccination_formulation=args.vaccination_formulation)
    except (OSError, ValueError, RuntimeError, KeyError, ImportError) as exc:
        parser.exit(1, 'Simulation failed: ' + str(exc) + '\n')
    print(json.dumps(dict(status='complete', output=relative_path(destination))))
main.__module__ = 'hpv.models.tr4.selected_simulation'

if __name__ == "__main__":
    main()
