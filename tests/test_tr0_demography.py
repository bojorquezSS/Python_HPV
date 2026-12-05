"""Balances demográficos de Tr0: pruebas focalizadas sin exportar resultados."""
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal

from hpv.data import original_dataset, recalculate
from hpv.models.demography import effective_demography
from hpv.models.tr0.equations import drift, diffusion, population_totals
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameters import parameters_2022
from hpv.models.tr0.simulation import (
    euler_maruyama_step, simulate, simulate_deterministic, simulate_scenarios,
)
from hpv.models.tr0.main import RunConfig, _parser, run

CONSTANT = "constant_population_differentiated"


@pytest.fixture(scope="module")
def reference():
    general = recalculate(original_dataset())
    initial = initial_conditions(general)
    return general, initial


@pytest.mark.parametrize("case", range(7))
def test_algebraic_balances_and_only_recruitment_changes(reference, case):
    general, initial = reference
    p = parameters_2022(general, initial, case=case, sigma=0)
    # Incluye totales distintos de uno: la cancelación depende del estado actual.
    for x in (initial.state, np.array([.6, .1, .02, .03, .005, .65, .08, .03, .04])):
        nf, nm = population_totals(x)
        old = drift(x, p, initial)
        new = drift(x, p, initial, demography_mode=CONSTANT)
        assert_allclose([sum(old[:5]), sum(old[5:])],
                        [p.bF*initial.N0F-p.dF*(nf-x[4])-p.dc*x[4],
                         p.bM*initial.N0M-p.dM*nm], rtol=0, atol=1e-15)
        assert_allclose([sum(new[:5]), sum(new[5:])], 0, rtol=0, atol=1e-15)
        assert_array_equal(new[[1, 2, 3, 4, 6, 7, 8]], old[[1, 2, 3, 4, 6, 7, 8]])
        # Mismo proveedor matemático que Tr4; no compara trayectorias epidemiológicas.
        d = effective_demography(SimpleNamespace(J_df=p.dF, J_dm=p.dM, J_d=p.dc),
                                 nf, nm, Cf=x[4], demography_mode=CONSTANT)
        assert new[0] == d.A_f-(p.kF+p.beta_f*(x[7]/nm)+p.dF)*x[0]
        assert new[5] == d.A_m-(p.kM+p.beta_m*(x[2]/nf)+p.dM)*x[5]
        assert new[4] == p.prC*x[2]-p.dc*x[4]
        assert p.dc != p.dF


@pytest.mark.parametrize("method", ["lsoda", "rk4", "euler_maruyama"])
def test_numerical_conservation_seven_scenarios(reference, method):
    general, initial = reference
    before = initial.state.copy()
    errors = np.zeros(2)
    minimum = np.inf
    for case in range(7):
        p = parameters_2022(general, initial, case=case, sigma=0)
        original_parameters = deepcopy(p)
        result = simulate(p, initial, method=method, duration=25, step=.1,
                          brownian_increments=np.zeros(250), rtol=1e-10, atol=1e-20,
                          demography_mode=CONSTANT)
        assert result.demography_mode == CONSTANT
        assert np.all(np.isfinite(result.states))
        assert np.min(result.states) >= -1e-14
        totals = np.array([population_totals(x) for x in result.states])
        current = np.max(abs(totals-1), axis=0)
        errors = np.maximum(errors, current)
        minimum = min(minimum, float(np.min(result.states)))
        assert_allclose(totals, 1, rtol=0, atol=2e-12)
        assert p == original_parameters
        assert_array_equal(initial.state, before)
    print(f"\n{method}: 7 cases, 25 years; max errors F/M={errors.tolist()}; min={minimum}")


def test_current_states_at_rk4_substeps(reference):
    general, initial = reference
    p = parameters_2022(general, initial, sigma=0)
    with patch("hpv.models.tr0.equations.effective_demography", wraps=effective_demography) as provider:
        simulate_deterministic(p, initial, method="rk4", duration=.1,
                               demography_mode=CONSTANT)
    assert provider.call_count == 4
    cancers = [call.kwargs["Cf"] for call in provider.call_args_list]
    assert len(set(cancers)) > 1


def test_original_defaults_and_population_change(reference):
    general, initial = reference
    p = parameters_2022(general, initial, sigma=0)
    a = simulate_deterministic(p, initial, duration=25, rtol=1e-10, atol=1e-20)
    b = simulate_deterministic(p, initial, duration=25, rtol=1e-10, atol=1e-20,
                               demography_mode="original")
    assert_array_equal(a.states, b.states)
    assert a.demography_mode == "original"
    nf, nm = population_totals(a.states[-1])
    assert nf > 1 and nm > 1
    # Nm posee solución cerrada independiente de los flujos epidemiológicos.
    expected = p.bM*initial.N0M/p.dM + (initial.N0M-p.bM*initial.N0M/p.dM)*np.exp(-p.dM*25)
    assert nm == pytest.approx(expected, abs=2e-10)
    print(f"\noriginal, case 0, 25 years: Nf={nf:.15g}, Nm={nm:.15g}; min={a.states.min():.4g}")


def test_original_noise_unchanged_and_not_population_conserving(reference):
    general, initial = reference
    p = parameters_2022(general, initial)  # sigma original: .0003
    x = initial.state
    noise = diffusion(x, p)
    assert_array_equal(noise, [0, 0, 0, 0, p.sigma*x[4], 0, 0, 0, 0])
    dt, dw = .1, .2
    y = euler_maruyama_step(x, p, initial, dt, dw, demography_mode=CONSTANT)
    nf, nm = population_totals(y)
    assert nf == pytest.approx(1+p.sigma*x[4]*dw, rel=0, abs=1e-15)
    assert abs(nf-1) > 1e-9
    assert nm == pytest.approx(1, abs=2e-16)
    # El paso original predeterminado sigue siendo idéntico al explícito.
    assert_array_equal(euler_maruyama_step(x, p, initial, dt, dw),
                       euler_maruyama_step(x, p, initial, dt, dw, demography_mode="original"))


def test_seven_scenario_dispatch(reference):
    general, _ = reference
    with patch("hpv.models.tr0.simulation.simulate", side_effect=lambda p, ci, **kw: kw) as solver:
        results = simulate_scenarios(general, sigma=0, demography_mode=CONSTANT)
    assert solver.call_count == 7
    assert all(value["demography_mode"] == CONSTANT for value in results.values())


def test_configuration_and_terminal(reference):
    general, _ = reference
    assert RunConfig().demography_mode == "original"
    assert _parser().parse_args(["--demography-mode", CONSTANT]).demography_mode == CONSTANT
    with patch("hpv.models.tr0.main.recalculate", return_value=general), \
         patch("hpv.models.tr0.main.simulate", side_effect=RuntimeError("solver disabled")) as solver:
        with pytest.raises(RuntimeError, match="solver disabled"):
            run(RunConfig(mode="deterministic", demography_mode=CONSTANT, figures=False))
    assert solver.call_args.kwargs["demography_mode"] == CONSTANT
    assert solver.call_args.args[0].sigma == 0


def test_invalid_mode_rejected(reference):
    general, initial = reference
    p = parameters_2022(general, initial, sigma=0)
    for mode in ("unknown", "constant_population"):
        with pytest.raises(ValueError, match="demography_mode"):
            drift(initial.state, p, initial, demography_mode=mode)
        with pytest.raises(ValueError, match="demography_mode"):
            simulate(p, initial, duration=.1, demography_mode=mode)
        with pytest.raises(ValueError, match="demography_mode"):
            simulate_deterministic(p, initial, duration=.1, demography_mode=mode)
