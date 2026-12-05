"""Vacunación Tr0 de referencia 2022; sin integrar trayectorias epidemiológicas."""
from copy import deepcopy
from dataclasses import fields
from unittest.mock import patch

import numpy as np
import pytest
from numpy.testing import assert_array_equal

from hpv.data import original_dataset, recalculate
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameters import parameters_2022
from hpv.models.tr0.vaccination import vaccination_scenario
from hpv.models.tr0.equations import drift
from hpv.models.tr0.simulation import simulate_scenarios
from hpv.models.tr0.main import _parser, RunConfig, run
from hpv.models.tr4.parameters import adapt_parameters, vaccination_population_weights
from hpv.utils.vaccination import vaccination_schedule, coverage_to_rate


@pytest.fixture(scope="module")
def general():
    return recalculate(original_dataset())


@pytest.mark.parametrize("population", ["quinquenio_15_19", "poblacion_total"])
@pytest.mark.parametrize("case", range(7))
def test_scenarios_match_tr4_and_preserve_other_parameters(general, case, population):
    ci = initial_conditions(general)
    before = ci.state.copy()
    schedule = vaccination_schedule(scenario="fixed", case=case)
    tr4 = adapt_parameters(general, vaccination_schedule=schedule, vaccination_population=population)
    p = parameters_2022(general, ci, case=case, vaccination_population=population)
    old = parameters_2022(general, ci, case=case, vaccination_population="poblacion_total")
    s = p.scenario
    assert p.kF == tr4.at_time(6).k_f
    assert s.coverage_f == schedule.selected_coverage[0]
    assert s.coverage_m == schedule.selected_coverage[1]
    assert 0 <= s.effective_coverage_f < 1
    assert p.kF == pytest.approx(float(coverage_to_rate(s.effective_coverage_f)))
    assert p.metadata["kF"].units == "year^-1"
    assert p.eV == .93
    for field in fields(p):
        if field.name not in ("kF", "metadata", "scenario"):
            assert getattr(p, field.name) == getattr(old, field.name)
    assert_array_equal(ci.state, before)
    assert_array_equal(initial_conditions(general).state, before)
    assert sum(before[:5]) == sum(before[5:]) == 1
    assert np.all(np.isfinite(drift(ci.state, p, ci)))  # Evalúa derivadas; no integra.
    if case == 0:
        assert p.kF == p.kM == s.effective_coverage_f == 0
    if case <= 3:
        assert p.kM == 0


def test_historical_2022_is_explicit_and_frozen(general):
    ci = initial_conditions(general)
    schedule = vaccination_schedule(scenario="historical_then_fixed", case=0)
    tr4 = adapt_parameters(general, vaccination_schedule=schedule)
    p = parameters_2022(general, ci, case=1, coverage_source="historical_2022")
    assert p.scenario.coverage_f == .4801
    assert p.kF == tr4.at_time(6).k_f
    assert p.scenario.reference_year == 2022
    assert p.scenario.population_weight == 5571193 / 35326534
    assert p.kM == 0
    assert "investigadora" in p.scenario.female_source
    hypothetical = parameters_2022(general, ci, case=1)
    assert hypothetical.scenario.coverage_f == .48
    assert hypothetical.scenario.coverage_source == "scenario"
    assert hypothetical.kF != p.kF


def test_weight_uses_current_conapo_once_not_sicam(general):
    altered = deepcopy(general)
    altered.inputs.original_data["demography"]["P15_19_f"] = (
        general.inputs.original_data["demography"]["P15_19_f"] / 2)
    altered.inputs.original_data["sicam"]["Pob_F"][:] = 1
    original = vaccination_scenario(1, general=general)
    a = vaccination_scenario(1, general=altered)
    b = vaccination_scenario(1, general=altered)
    assert a.kF == b.kF == original.kF / 2
    assert original.population_weight == vaccination_population_weights(general)[6]
    assert original.kF == original.original_kF * original.population_weight


def test_period_and_reproduction_options(general):
    a = vaccination_scenario(4, general=general)
    b = vaccination_scenario(4, target_years=2, general=general)
    assert b.kF == a.kF / 2
    assert b.kM == a.kM / 2
    assert b.effective_coverage_f == a.effective_coverage_f
    legacy = vaccination_scenario(4, vaccination_population="poblacion_total")
    assert legacy.kF == float(coverage_to_rate(.48))
    assert legacy.effective_coverage_f == .48


@pytest.mark.parametrize("options", [
    {"vaccination_population": "invalid"}, {"coverage_source": "invalid"},
    {"target_years": 0}, {"case": 7}, {"coverage_source": "historical_2022", "case": 0},
])
def test_invalid_options(general, options):
    with pytest.raises(ValueError):
        vaccination_scenario(general=general, **options)


def test_missing_population_fails():
    with pytest.raises(ValueError, match="demographic inputs"):
        vaccination_scenario(1)


def test_seven_scenario_dispatch_without_simulation(general):
    with patch("hpv.models.tr0.simulation.simulate", side_effect=lambda p, ci, **kw: p) as solver:
        scenarios = simulate_scenarios(general, vaccination_population="quinquenio_15_19")
    assert solver.call_count == 7
    assert set(scenarios) == set(range(7))
    assert scenarios[0].kF == 0
    for case, p in scenarios.items():
        assert p.scenario.case == case


def test_cli_options():
    args = _parser().parse_args(["--coverage-source", "historical_2022",
                                 "--vaccination-population", "poblacion_total"])
    assert args.coverage_source == "historical_2022"
    assert args.vaccination_population == "poblacion_total"
    assert RunConfig().coverage_source == "scenario"
    assert RunConfig().vaccination_population == "quinquenio_15_19"


def test_run_forwards_selection_without_entering_solver(general):
    with patch("hpv.models.tr0.main.recalculate", return_value=general), \
         patch("hpv.models.tr0.main.simulate", side_effect=RuntimeError("solver disabled")) as solver:
        with pytest.raises(RuntimeError, match="solver disabled"):
            run(RunConfig(scenario=1, mode="deterministic", figures=False,
                          coverage_source="historical_2022", vaccination_population="poblacion_total"))
    p = solver.call_args.args[0]
    assert p.scenario.coverage_f == .4801
    assert p.scenario.vaccination_population == "poblacion_total"
