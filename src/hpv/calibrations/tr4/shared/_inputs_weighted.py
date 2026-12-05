"""Preserved 31-observation assembly; no calibration or seed construction."""
import numpy as np
from hpv.utils.result_paths import bind_tr4_result_references
from . import _inputs_m0 as m0
from . import contracts

def prepare_inputs(raw=None):
    bind_tr4_result_references()
    old = m0.prepare_inputs(raw)
    pieces = (old.training, old.validation)
    counts = np.vstack([p.observations.counts for p in pieces])
    mask = np.isfinite(counts)
    if mask.sum() != 31 or np.any(counts[mask] <= 0):
        raise ValueError('Exactly 31 positive female observations; CC 2016 absent')
    obs = m0.ObservationSet(m0._readonly(range(2016, 2024), int), m0._readonly(counts), m0._readonly(np.concatenate([p.observations.denominators for p in pieces])), m0._readonly(mask, bool), m0._readonly(np.nanmean(counts, axis=0)), m0._readonly(mask.sum(axis=0), int))
    provenance = {k: v for k, v in old.provenance.items() if k not in ('training_years', 'validation_years', 'no_previous_fit_initializations', 'external_information_status')}
    provenance.update(design='descriptive fit; all 2016-2023 used; no validation set', fit_years=[2016, 2023], observations=31, historical_fit_seeds_used=True, synthetic_male_incidence_used=False, external_provider_segments=[[2016, 2021], [2022, 2023]], closure_2021_preserved=True, closure_2023_preserved=True)
    return contracts.Inputs(obs, pieces, old.conditioning, provenance)

prepare_inputs.__module__ = 'hpv.models.tr4.temporal_weighted_calibration'

