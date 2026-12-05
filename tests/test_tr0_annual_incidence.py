"""Verifica el operador, su orden de promediado y su correspondencia con Tr0."""
from dataclasses import replace
import numpy as np
import pytest
from numpy.testing import assert_allclose

from hpv.calibrations.Tr0.annual_incidence import annual_incidence, infection_and_cancer_flows
from hpv.calibrations.Tr0.Tr0_eA.experiment import Experiment, Config
from hpv.models.tr0.equations import drift, diffusion


@pytest.fixture(scope="module")
def experiment():
    return Experiment(Config(step=.02, seeds=(202200, 202201), max_nfev=1))


def test_flows_are_exact_entries_of_original_equations(experiment):
    p = experiment.parameters
    state = np.array([.60, .12, .08, .15, .05, .50, .1, .2, .2])
    qi, qc = infection_and_cancer_flows(state, p)
    dx = drift(state, p, experiment.initial, demography_mode="constant_population_differentiated")
    assert qi == pytest.approx(dx[2]+(p.prC+p.gamma_f+p.dF)*state[2], rel=1e-12)
    assert qc == pytest.approx(dx[4]+p.dc*state[4])
    assert diffusion(state, p)[4] == p.sigma*state[4]
    assert_allclose(infection_and_cancer_flows(state, replace(p, sigma=0)), [qi, qc])


def test_annual_quadrature_known_linear_and_constant_flows(experiment):
    t = np.arange(33)/4
    x = np.broadcast_to(experiment.initial.state, (2, len(t), 9)).copy()
    x[:, :, 0] = .6
    x[:, :, 1] = .1
    x[:, :, 2] = .01+.002*t
    x[:, :, 7] = .05
    # Nm deliberately differs from one to test its denominator, not a fixed 1.
    x[:, :, 5] = 1.5
    p = experiment.parameters
    values = annual_incidence(t, x, p)
    qi = infection_and_cancer_flows(x[:, 0], p)[:, 0]
    assert_allclose(values[:, :, 0], np.broadcast_to(qi[:, None], (2, 8)))
    expected_cc = p.prC*(.01+.002*(np.arange(8)+.5))
    assert_allclose(values[:, :, 1], np.broadcast_to(expected_cc, (2, 8)), rtol=1e-14)
    assert_allclose(values.sum(axis=1)[:, 1], p.prC*(.01*8+.001*8**2))


def test_integrates_each_path_before_mean_for_nonlinear_infection(experiment):
    t = np.arange(9, dtype=float)
    x = np.broadcast_to(experiment.initial.state, (2, 9, 9)).copy()
    x[0, :, 0], x[1, :, 0] = .8, .2
    x[0, :, 7], x[1, :, 7] = .2, .05
    x[:, :, 5] = 1-x[:, :, 7]
    per_path = annual_incidence(t, x, experiment.parameters)
    mean_first = annual_incidence(t, x.mean(axis=0, keepdims=True), experiment.parameters)[0]
    expected = np.mean([.8*.2, .2*.05])*experiment.parameters.beta_f
    assert_allclose(per_path.mean(axis=0)[:, 0], expected)
    assert not np.allclose(per_path.mean(axis=0)[:, 0], mean_first[:, 0], rtol=1e-3, atol=0)


def test_2022_objective_uses_integral_not_endpoint_stocks(experiment):
    z = experiment.z_reference
    t, states = experiment.ensemble(experiment.decode(z))
    p = experiment.model(experiment.decode(z))[1]
    prediction = experiment.prediction(z)
    assert_allclose(prediction, annual_incidence(t, states, p)[:, 6].mean(axis=0), rtol=0, atol=0)
    endpoint = np.flatnonzero(t == 7)[0]
    assert not np.allclose(prediction, states[:, endpoint, [2, 4]].mean(axis=0), rtol=1e-3, atol=0)


def test_missing_boundary_is_rejected(experiment):
    t = np.delete(np.arange(9, dtype=float), 7)
    x = np.broadcast_to(experiment.initial.state, (2, len(t), 9)).copy()
    with pytest.raises(ValueError, match="fronteras"):
        annual_incidence(t, x, experiment.parameters)
