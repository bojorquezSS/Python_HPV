"""Comprueba balances y cotas de la reconstrucción de estados de Tr4."""
import unittest
import numpy as np

from hpv.retrospective_reconstruction.endpoint import (
    initial_state, load_reference, reachability_bounds, simulate, INFECTED)


class EndpointReconstructionTests(unittest.TestCase):
    # Comprueba el balance del modo seleccionado sin renormalizar las salidas.
    def test_forward_population_balance(self):
        for scenario in ("F1", "G"):
            _, parameters, _, _ = load_reference(scenario)
            initial = initial_state([.3, .4, .5, .2, .8], .001)
            years, states = simulate(initial, parameters, 5, dense=True)
            self.assertEqual(years[0], 2011)
            self.assertEqual(years[-1], 2016)
            self.assertGreaterEqual(states.min(), 0)
            np.testing.assert_allclose(states[:, :5].sum(axis=1), 1, atol=1e-12, rtol=0)
            np.testing.assert_allclose(states[:, 5:].sum(axis=1), 1, atol=1e-12, rtol=0)

    # Contrasta la cota cooperativa con simulaciones de distintas composiciones.
    def test_comparison_bound_dominates_forward_endpoints(self):
        target, parameters, _, _ = load_reference("G")
        upper, _ = reachability_bounds(parameters, target, 10, .001)
        for coordinates in ([1, 0, 0, 0, 1], [.01, .99, .1, .1, .01], [.01, .01, .99, .99, .99]):
            _, states = simulate(initial_state(coordinates, .001), parameters, 10)
            self.assertTrue(np.all(states[-1, INFECTED] <= upper + 1e-12))

    # Verifica que la cota inferior de HPV es válida para un estado alcanzado.
    def test_female_HPV_lower_bound_for_an_attainable_state(self):
        _, parameters, _, _ = load_reference("F1")
        _, states = simulate(initial_state([.3, .4, .5, .2, .8], .001), parameters, 5)
        _, lower = reachability_bounds(parameters, states[-1], 5, .001)
        self.assertGreaterEqual(states[-1, 1], lower)


if __name__ == "__main__":
    unittest.main()
