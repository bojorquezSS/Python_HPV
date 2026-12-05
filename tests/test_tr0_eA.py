"""Contratos científicos focalizados de Tr0_eA; no exportan ejecuciones del experimento."""
from copy import deepcopy
from datetime import datetime
from unittest.mock import patch
import numpy as np
import pytest
from numpy.testing import assert_array_equal

from hpv.calibrations.Tr0.Tr0_eA.experiment import (
    Config, Experiment, observations_2022, coupled_brownian, population_diagnostics, reserve_run,
    observations_annual, annual_indices, calendar_date,
)
from hpv.calibrations.Tr0.Tr0_eA.plotting import comparison_figure
from hpv.calibrations.Tr0.annual_incidence import annual_incidence
from hpv.parameters.transmission import original_observations as transmission_observations
from hpv.parameters.progression import original_observations as progression_observations


@pytest.fixture(scope="module")
def experiment():
    return Experiment(Config(step=.02, seeds=(202200, 202201, 202202, 202203), max_nfev=2))


def test_only_2022_and_own_cc_axis():
    t, p = transmission_observations(), progression_observations()
    expected = observations_2022()
    t.casos_HPV_f[t.years != 2022] = 999999
    p.casos_LSIL[p.years != 2022] = 999999
    p.casos_HSIL[p.years != 2022] = 999999
    p.casos_CC[p.cc_years != 2022] = 999999
    with patch("hpv.calibrations.Tr0.Tr0_eA.experiment.transmission_observations", return_value=t), \
         patch("hpv.calibrations.Tr0.Tr0_eA.experiment.progression_observations", return_value=p):
        current = observations_2022()
    assert_array_equal(current["normalized"], expected["normalized"])
    assert_array_equal(current["counts"], expected["counts"])
    assert current["counts"][0] == current["components"]["HPV_f"]+current["components"]["LSIL"]+current["components"]["HSIL"]
    assert current["year"] == 2022


def test_invalid_2022_axis_fails():
    t = transmission_observations()
    t.years[:] = 2021
    with patch("hpv.calibrations.Tr0.Tr0_eA.experiment.transmission_observations", return_value=t):
        with pytest.raises(ValueError, match="única observación"):
            observations_2022()


def test_constraints_and_fixed_parameters(experiment):
    p = experiment.parameters
    snapshot = deepcopy(p)
    for shift in (0., -4., 2.):
        theta = experiment.decode(experiment.z_reference+shift)
        ci, fitted = experiment.model(theta)
        assert ci.S0F > .5 and ci.S0M > .5
        assert ci.V0F == ci.V0M == ci.R0F == ci.R0M == 0
        assert np.all(ci.state >= 0)
        assert sum(ci.state[:5]) == pytest.approx(1, abs=2e-16)
        assert sum(ci.state[5:]) == pytest.approx(1, abs=2e-16)
        for name in ("bF", "bM", "dF", "dM", "dc", "gamma_f", "gamma_m", "eV", "kF", "kM", "sigma"):
            assert getattr(fitted, name) == getattr(p, name)
    assert p == snapshot
    assert p.sigma == .0003 and p.eV == .93 and p.kM == 0
    assert p.scenario.coverage_f == .4801
    assert p.scenario.vaccination_population == "quinquenio_15_19"


def test_reference_roundtrip(experiment):
    np.testing.assert_allclose(experiment.decode(experiment.z_reference), experiment.reference, rtol=1e-14)


def test_fixed_brownian_bank_and_refinement(experiment):
    coarse, fine = coupled_brownian(experiment.config)
    assert_array_equal(coarse, experiment.brownian)
    assert_array_equal(fine, experiment.fine_brownian)
    assert_array_equal(coarse, fine.reshape(4, -1, 2).sum(axis=2))
    assert not coarse.flags.writeable


def test_objective_two_data_and_optional_initial_burden(experiment):
    z = experiment.z_reference.copy()
    z[5] -= 1
    a = experiment.residual(z, .001)
    b = experiment.residual(z, .01)
    assert a.shape == b.shape == (5,)
    assert_array_equal(a[:2], b[:2])
    np.testing.assert_allclose(b[2:], np.sqrt(10)*a[2:], atol=1e-15)
    assert_array_equal(a, experiment.residual(z, .001))
    assert experiment.prediction(z).shape == (2,)
    assert_array_equal(experiment.residual(z, 0), a[:2])


def test_stochastic_balance_without_renormalization(experiment):
    _, states = experiment.ensemble(experiment.reference)
    diagnostics = population_diagnostics(states, experiment.brownian, .0003)
    assert diagnostics["all_finite"] and diagnostics["min_state"] >= 0
    assert diagnostics["max_abs_Nf_minus_1"] > 0
    assert diagnostics["max_abs_Nm_minus_1"] < 1e-14
    assert diagnostics["max_female_stochastic_balance_roundoff"] < 2e-15
    _, again = experiment.ensemble(experiment.reference)
    assert_array_equal(states, again)


def test_two_panels_and_annual_points(experiment):
    t, states = experiment.ensemble(experiment.reference)
    incidence = annual_incidence(t, states, experiment.parameters).mean(axis=0)
    figure = comparison_figure(incidence, experiment.annual_observations, experiment.config)
    assert len(figure.axes) == 2
    for j, axis in enumerate(figure.axes):
        assert len(axis.lines) == 1 and axis.lines[0].get_color() == "#0072B2"
        assert len(axis.collections) == 2
        assert axis.collections[0].get_offsets().shape == (7 if j == 0 else 6, 2)
        assert axis.collections[1].get_offsets().shape == (1, 2)
        assert axis.collections[1].get_offsets()[0, 0] == 2022
        assert_array_equal(axis.lines[0].get_xdata(), np.arange(2016, 2024))
        assert_array_equal(axis.lines[0].get_ydata(), incidence[:, j]*1e5)
        assert "Casos nuevos anuales" in axis.get_ylabel()
    assert any("Hipótesis operativa" in item.get_text() for item in figure.texts)
    figure.clear()


def test_run_directories_do_not_overwrite(tmp_path):
    now = datetime(2026, 11, 13, 12, 34, 56)
    first = reserve_run(tmp_path, now)
    (first/"prior.txt").write_text("preserved", encoding="utf-8")
    second = reserve_run(tmp_path, now)
    assert first.name == "run_20261113_123456"
    assert second.name == "run_20261113_123456_01"
    assert (first/"prior.txt").read_text(encoding="utf-8") == "preserved"


def test_reproducible_bounded_optimization(experiment):
    silent = lambda *args, **kwargs: None
    a = experiment.fit(.01, silent)
    b = experiment.fit(.01, silent)
    assert_array_equal(a["theta"], b["theta"])
    assert_array_equal(a["prediction"], b["prediction"])
    assert a["data_jacobian"].shape == (2, 6)
    assert np.linalg.matrix_rank(a["data_jacobian"]) <= 2


def test_invalid_configuration():
    for config in (Config(step=.03), Config(seeds=(1, 1)), Config(selected_regularization=-1)):
        with pytest.raises(ValueError):
            config.validate()


def test_full_horizon_and_objective_at_close_of_2022(experiment):
    t, states = experiment.ensemble(experiment.reference)
    assert t[0] == 0 and t[-1] == 8
    assert calendar_date(t[0]) == datetime(2016, 1, 1)
    assert calendar_date(t[-1]) == datetime(2024, 1, 1)
    idx = annual_indices(t)[6]
    assert t[idx] == 7 and calendar_date(t[idx]) == datetime(2023, 1, 1)
    assert_array_equal(states[:, 0], np.broadcast_to(experiment.initial.state, (4, 9)))
    # Alterar solo el cierre de 2023 no cambia ninguna predicción del objetivo.
    changed = states.copy()
    changed[:, -1, 2] += .1
    changed[:, -1, 4] += .1
    z = experiment.z_reference.copy()
    with patch.object(experiment, "ensemble", return_value=(t, changed)):
        experiment._last_z = None
        pred = experiment.prediction(z)
    p = experiment.model(experiment.decode(z))[1]
    assert_array_equal(pred, annual_incidence(t, states, p)[:, 6].mean(axis=0))
    experiment._last_z = None


def test_historical_vaccination_every_year(experiment):
    from hpv.utils.vaccination import vaccination_schedule
    from hpv.models.tr4.parameters import vaccination_population_weights
    from hpv.models.tr4.central_inputs import central_inputs
    g = central_inputs()
    schedule = vaccination_schedule(scenario="historical_then_fixed", case=1, years=tuple(range(2016, 2024)))
    assert_array_equal(experiment.vaccination["coverage_f"], schedule.coverage_f)
    assert_array_equal(experiment.vaccination["population_weight"], vaccination_population_weights(g)[:8])
    assert_array_equal(experiment.vaccination["kF"], schedule.k_f*vaccination_population_weights(g)[:8])
    assert len(set(experiment.vaccination["kF"])) == 8
    assert_array_equal(experiment.vaccination["kM"], np.zeros(8))


def test_no_reinitialization_at_annual_boundaries(experiment):
    from dataclasses import replace
    from hpv.models.tr0.simulation import simulate
    t, states = experiment.ensemble(experiment.reference)
    initial, parameters = experiment.model(experiment.reference)
    per_year = round(1/experiment.config.step)
    boundary = states[0, per_year]
    names = ("S0F", "V0F", "I0F", "R0F", "C0F", "S0M", "V0M", "I0M", "R0M")
    carried = replace(initial, **dict(zip(names, boundary)))
    second_year = simulate(replace(parameters, kF=float(experiment.vaccination["kF"][1])),
        carried, step=experiment.config.step, duration=1.,
        brownian_increments=experiment.brownian[0, per_year:2*per_year],
        demography_mode="constant_population_differentiated")
    assert_array_equal(states[0, per_year:2*per_year+1], second_year.states)
    idx_2022 = annual_indices(t)[5]
    assert not np.array_equal(states[0, idx_2022], initial.state)


def test_annual_observations_are_visual_only_and_cc_2016_missing():
    annual = observations_annual()
    assert annual["normalized"].shape == (8, 2)
    assert not annual["observed"][0, 1]
    assert np.isnan(annual["normalized"][0, 1])
    assert annual["used_in_objective"].sum() == 2
    assert_array_equal(np.flatnonzero(annual["used_in_objective"][:, 0]), [6])
    assert_array_equal(annual["normalized"][6], observations_2022()["normalized"])


def test_alternate_start_does_not_define_regularization_center(experiment):
    reference = experiment.reference.copy()
    start = experiment.z_reference.copy()
    start[0] += .1
    silent = lambda *args, **kwargs: None
    fitted = experiment.fit(.01, silent, z_initial=start, start_label="test_alternate")
    assert fitted["start_label"] == "test_alternate"
    assert_array_equal(fitted["initial_theta"], experiment.decode(start))
    assert_array_equal(reference, experiment.reference)
    expected = .01*sum((fitted["theta"][:3]/.5)**2)
    assert fitted["regularization_objective"] == pytest.approx(expected)
