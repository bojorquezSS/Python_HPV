"""External input construction, unchanged operations and historical split closures."""
import numpy as np
from hpv.data import original_dataset
from hpv.utils.vaccination import vaccination_schedule
from . import _contracts_m0 as contracts

def prepare_inputs(raw=None):
    """Split raw observations before any transformation; no central recalculation."""
    dataset = original_dataset() if raw is None else raw
    original, constants = (dataset.original_data, dataset.constants)
    demo, obs, lesions = (original['demography'], original['sicam'], original['lesions'])
    train = np.column_stack([np.asarray(obs['casos_HPV_f'])[:6], np.asarray(lesions['casos_LSIL'])[:6], np.asarray(lesions['casos_HSIL'])[:6], np.r_[np.nan, np.asarray(lesions['casos_CC'])[:5]]]).astype(float)
    held = np.column_stack([np.asarray(obs['casos_HPV_f'])[6:8], np.asarray(lesions['casos_LSIL'])[6:8], np.asarray(lesions['casos_HSIL'])[6:8], np.asarray(lesions['casos_CC'])[5:7]]).astype(float)
    mask = np.isfinite(train)
    if train.shape != (6, 4) or held.shape != (2, 4) or mask.sum() != 23:
        raise ValueError('Exactly 23 training and eight held-out female observations required')
    if np.any(train[mask] <= 0):
        raise ValueError('Positive finite training counts required; only CC 2016 is missing')
    scales = np.nanmean(train, axis=0)
    sample_counts = mask.sum(axis=0)
    train_obs = contracts.ObservationSet(contracts._readonly(range(2016, 2022), int), contracts._readonly(train), contracts._readonly(obs['Pob_F'][:6]), contracts._readonly(mask, bool), contracts._readonly(scales), contracts._readonly(sample_counts, int))
    val_obs = contracts.ObservationSet(contracts._readonly(range(2022, 2024), int), contracts._readonly(held), contracts._readonly(obs['Pob_F'][6:8]), contracts._readonly(np.ones((2, 4)), bool), contracts._readonly(scales), contracts._readonly(sample_counts, int))
    width = float(constants['demography_assumptions']['cohort_width'])
    m_c = float(np.sum(demo['Def_CC_15_49'][:5]) / np.sum(demo['Nf_datos'][1:6]))
    m_c_as = float(np.sum(demo['Def_CC_15mas'][:5]) / np.sum(demo['Nf_15mas'][1:6]))
    mu_c = float(constants['demography']['muertes_CC_GLOBOCAN'] / constants['demography']['prevalencia5_CC'])
    nf, nm = (np.asarray(demo['Nf_datos'], float)[:8], np.asarray(demo['Nm_datos'], float)[:8])
    df = (np.asarray(demo['P45_49_f'], float)[:8] / width + np.asarray(demo['Def_f_15_49'], float)[:8]) / nf - m_c
    dm = (np.asarray(demo['P45_49_m'], float)[:8] / width + np.asarray(demo['Def_m_15_49'], float)[:8]) / nm
    d = np.asarray(demo['Def_f_15mas'], float)[:8] / np.asarray(demo['Nf_15mas'], float)[:8] - m_c_as + mu_c
    demographic = np.column_stack([df, dm, d])
    schedule = vaccination_schedule(scenario='historical_then_fixed', case=0, years=range(2016, 2024))
    weights = np.asarray(demo['P15_19_f'], float)[:8] / nf
    if not np.all(np.isfinite(demographic)) or np.any(demographic < 0):
        raise ValueError('Invalid experimental demographic hazards')
    if np.any(weights <= 0) or np.any(weights > 1):
        raise ValueError('Invalid susceptible age-composition weights')
    k_eff = schedule.k_f * weights
    ci_defaults = constants['initial_conditions']
    vf0 = float(demo['P15_19_f'][0] / width / demo['Nf_datos'][0] * ci_defaults['coverage'])
    cf0 = float(ci_defaults['hpv16_C'] * ci_defaults['prevalence_C_100k'] / 100000.0)
    c = contracts.Conditioning(vf0=vf0, cf0=cf0, im0=float(ci_defaults['CI_Im']), gamma_f=float(constants['transmission']['gammaf']), gamma_m=float(constants['transmission']['gammam']), r_I=float(constants['progression']['rL']), r_L=float(constants['progression']['rH']), eV=float(constants['transmission']['eV']))
    provenance = {'mC_train': m_c, 'mCAs_train': m_c_as, 'muC_external': mu_c, 'mortality_window': [2017, 2021], 'vaccination_population': 'quinquenio_15_19', 'no_SICAM_derived_rates': True, 'no_previous_fit_initializations': True, 'training_years': [2016, 2021], 'validation_years': [2022, 2023], 'external_information_status': 'Retrospective conditional evaluation; external references may postdate 2021', 'initial_reference': {'If0': float(ci_defaults['CI_If']), 'L0': float(ci_defaults['hpv16_L'] * ci_defaults['prevalence_L']), 'H0': float(ci_defaults['hpv16_H'] * ci_defaults['prevalence_H'])}}

    def phase(observations, start, end):
        return contracts.PhaseInputs(observations, contracts._readonly(demographic[start:end]), contracts._readonly(k_eff[start:end]), {'phase': 'training' if start == 0 else 'validation', 'closure_year': int(observations.years[-1]), 'mC_train': m_c, 'mCAs_train': m_c_as, 'muC_external': mu_c, 'vaccination_population': 'quinquenio_15_19', 'coverage': list(map(float, schedule.coverage_f[start:end])), 'vaccination_original_rates': list(map(float, schedule.k_f[start:end])), 'vaccination_weights': list(map(float, weights[start:end]))})
    return contracts.PreparedInputs(phase(train_obs, 0, 6), phase(val_obs, 6, 8), c, provenance)

prepare_inputs.__module__ = 'hpv.models.tr4.joint_temporal_calibration'


def __getattr__(name):
    if name in ('Conditioning', 'ObservationSet', 'PhaseInputs', 'PreparedInputs', '_readonly'):
        return getattr(contracts, name)
    raise AttributeError(name)
