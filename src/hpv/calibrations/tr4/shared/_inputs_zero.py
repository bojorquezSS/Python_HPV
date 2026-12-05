"""Frozen temporal inputs and zero initial vaccination policy."""
from dataclasses import asdict, replace
import csv
import numpy as np
from hpv.utils.result_paths import PROJECT_ROOT, resolve_result_path
from . import _inputs_weighted as w
from . import io
REFERENCE_ROOT = resolve_result_path(PROJECT_ROOT/"results/tr4_temporal_weighted_calibration/run_20261109_76b69df2", prefer_existing=True)
INDICATORS = ("HPV_f", "LSIL", "HSIL", "CC")
CONFIG_SHA = "d3fee2c520f76955511e78074c7c2afc285daa9f9c41e2c74c1f6fb16b9375dc"

def require_zero(inputs):
    if inputs.conditioning.vf0 != 0.0:
        raise ValueError('This experiment requires exactly Vf0=0')
    return inputs

require_zero.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

def prepare_inputs():
    original = w.prepare_inputs()
    if io.sha(REFERENCE_ROOT / 'common_configuration.json') != CONFIG_SHA:
        raise ValueError('Archived common configuration changed')
    archived = io.load(REFERENCE_ROOT / 'common_configuration.json')
    if asdict(original.conditioning) != archived['conditioning']:
        raise ValueError('Historical conditioning changed')
    obs = original.observations
    with (REFERENCE_ROOT / 'observations_all_fit.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            i, j = (int(r['year']) - 2016, INDICATORS.index(r['indicator']))
            if bool(obs.mask[i, j]) != (r['included'] == 'True') or float(r['denominator']) != obs.denominators[i] or (r['included'] == 'True' and float(r['observed']) != obs.counts[i, j]):
                raise ValueError('Observation contract changed')
    with (REFERENCE_ROOT / 'scales.csv').open(encoding='utf-8') as f:
        for j, r in enumerate(csv.DictReader(f)):
            if r['indicator'] != INDICATORS[j] or float(r['scale_cases']) != obs.scales[j]:
                raise ValueError('Archived scales changed')
    expected = []
    for seg in original.segments:
        for i, y in enumerate(seg.observations.years):
            expected.append([int(y), *seg.demographic[i], seg.k_f[i], seg.metadata['closure_year']])
    with (REFERENCE_ROOT / 'external_input_nodes.csv').open(encoding='utf-8') as f:
        actual = [[float(r[k]) for k in ('year', 'df', 'dm', 'd', 'k_effective', 'provider_closure')] for r in csv.DictReader(f)]
    np.testing.assert_array_equal(actual, expected)
    provenance = dict(original.provenance, initial_vaccination_policy='zero_at_start_2016', historical_kf_before_2016=0.0, only_scientific_change='Vf0=0; Sf0 closes the balance', reference_initial_vaccinated=original.conditioning.vf0)
    return require_zero(replace(original, conditioning=replace(original.conditioning, vf0=0.0), provenance=provenance))

prepare_inputs.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

