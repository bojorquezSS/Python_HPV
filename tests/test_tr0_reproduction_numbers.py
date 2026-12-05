"""Validación matemática de R0 y Rv de Tr0, sin referencias MATLAB ni simulaciones."""

from copy import deepcopy
from dataclasses import replace
from decimal import Decimal, localcontext
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hpv.data import original_dataset, recalculate
from hpv.model_analysis.r0 import (
    ReproductionNumberResult,
    basic_reproduction_number,
    vaccinated_reproduction_number,
)
from hpv.models.tr0.equations import drift
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameters import BetaMode, parameters_2022


class Tr0ReproductionNumbersTests(unittest.TestCase):
    # Obtiene una referencia existente por política beta, sin integrar el modelo.
    @classmethod
    def setUpClass(cls):
        general = recalculate(original_dataset())
        cls.initial = initial_conditions(general)
        # Conserva el caso base existente y selecciona explícitamente cada política.
        cls.by_mode = {mode: parameters_2022(general, cls.initial, beta_mode=mode)
                       for mode in BetaMode}
        cls.p = cls.by_mode[BetaMode.TR0_CALCULATED]

    # Contrasta R0 con aritmética decimal independiente de alta precisión.
    def test_basic_formula_decimal_for_both_beta_policies(self):
        # Comprueba que las dos políticas usan los coeficientes ya suministrados.
        for mode, p in self.by_mode.items():
            with self.subTest(mode=mode), localcontext() as context:
                context.prec = 70
                beta_f, beta_m, prC, gamma_f, gamma_m, dF, dM = (
                    Decimal.from_float(getattr(p, name))
                    for name in ("beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "dF", "dM")
                )
                expected = ((beta_f * beta_m) / ((prC + gamma_f + dF) * (gamma_m + dM))).sqrt()
                result = basic_reproduction_number(p, beta_mode=mode)
                assert_allclose(result.value, float(expected), rtol=2e-15, atol=0)

    # Verifica F, V y el radio espectral contra la linealización de las ecuaciones existentes.
    def test_next_generation_matrix_and_current_equations(self):
        # Usa variaciones algebraicas de tasas para comprobar ambos modos demográficos.
        for mode, base in self.by_mode.items():
            # Comprueba ausencia de vacunación y vacunación constante de uno o ambos sexos.
            for kF, kM in ((0.0, 0.0), (base.dF, 0.0), (base.dF, base.dM)):
                p = replace(base, kF=kF, kM=kM)
                # El DFE se construye directamente, sin utilizar el diagnóstico histórico.
                for demography in ("original", "constant_population_differentiated"):
                    with self.subTest(beta_mode=mode, kF=kF, kM=kM, demography=demography):
                        nf, nm = p.bF * self.initial.N0F / p.dF, p.bM * self.initial.N0M / p.dM
                        # El modo constante admite totales positivos fijados independientemente.
                        if demography == "constant_population_differentiated":
                            nf, nm = 2 * self.initial.N0F, 3 * self.initial.N0M
                        sf, sm = nf * p.dF / (p.dF + kF), nm * p.dM / (p.dM + kM)
                        vf, vm = nf * kF / (p.dF + kF), nm * kM / (p.dM + kM)
                        dfe = np.array([sf, vf, 0, 0, 0, sm, vm, 0, 0], dtype=float)
                        assert_allclose(drift(dfe, p, self.initial, demography_mode=demography), 0, atol=1e-15)
                        F = np.array([[0, p.beta_f * (sf + (1 - p.eV) * vf) / nm],
                                      [p.beta_m * (sm + (1 - p.eV) * vm) / nf, 0]])
                        V = np.diag([p.prC + p.gamma_f + p.dF, p.gamma_m + p.dM])
                        columns = []
                        epsilon = 1e-6 * min(nf, nm)
                        # Aproxima solo las columnas infecciosas del jacobiano mediante diferencias centrales.
                        for index in (2, 7):
                            perturbation = np.zeros(9)
                            perturbation[index] = epsilon
                            plus = drift(dfe + perturbation, p, self.initial, demography_mode=demography)
                            minus = drift(dfe - perturbation, p, self.initial, demography_mode=demography)
                            columns.append(((plus - minus) / (2 * epsilon))[[2, 7]])
                        assert_allclose(np.column_stack(columns), F - V, rtol=1e-10, atol=1e-12)
                        spectral_radius = max(abs(np.linalg.eigvals(np.linalg.solve(V.T, F.T).T)))
                        result = vaccinated_reproduction_number(p, beta_mode=mode)
                        assert_allclose(result.value, spectral_radius, rtol=2e-15, atol=0)

    # Comprueba la expresión completa de Rv con aritmética decimal independiente.
    def test_vaccinated_formula_decimal(self):
        p = replace(self.p, kF=self.p.dF, kM=self.p.dM)
        with localcontext() as context:
            context.prec = 70
            v = {name: Decimal.from_float(getattr(p, name))
                 for name in ("beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "dF", "dM", "eV", "kF", "kM")}
            qf = (v["dF"] + (1 - v["eV"]) * v["kF"]) / (v["dF"] + v["kF"])
            qm = (v["dM"] + (1 - v["eV"]) * v["kM"]) / (v["dM"] + v["kM"])
            expected = (v["beta_f"] * v["beta_m"] * qf * qm /
                        ((v["prC"] + v["gamma_f"] + v["dF"]) * (v["gamma_m"] + v["dM"]))).sqrt()
        assert_allclose(vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value,
                        float(expected), rtol=2e-15, atol=0)

    # Comprueba la identidad exacta sin vacunación en ambos sexos.
    def test_zero_vaccination_equals_basic(self):
        p = replace(self.p, kF=0.0, kM=0.0)
        self.assertEqual(vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value,
                         basic_reproduction_number(p, beta_mode=p.beta_mode).value)

    # Comprueba que la vacunación admisible nunca incrementa el umbral.
    def test_vaccination_does_not_increase_reproduction(self):
        # Incluye eficacia nula, intermedia y completa y vacunación de cada sexo por separado.
        for eV in (0.0, self.p.eV, 1.0):
            # Contrasta por separado las contribuciones femenina y masculina.
            for kF, kM in ((0.0, 0.0), (self.p.dF, 0.0), (0.0, self.p.dM), (self.p.dF, self.p.dM)):
                p = replace(self.p, eV=eV, kF=kF, kM=kM)
                with self.subTest(eV=eV, kF=kF, kM=kM):
                    rv = vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value
                    self.assertGreaterEqual(rv, 0)
                    self.assertLessEqual(rv, basic_reproduction_number(p, beta_mode=p.beta_mode).value)

    # Verifica la reducción estricta al vacunar únicamente a mujeres.
    def test_female_only_vaccination_reduces_reproduction(self):
        p = replace(self.p, kF=self.p.dF, kM=0.0)
        basic = basic_reproduction_number(p, beta_mode=p.beta_mode).value
        vaccinated = vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value
        self.assertLess(vaccinated, basic)
        assert_allclose(vaccinated / basic, np.sqrt(1 - p.eV / 2), rtol=2e-15, atol=0)

    # Verifica que la vacunación masculina también participa en Rv.
    def test_male_only_vaccination_reduces_reproduction(self):
        p = replace(self.p, kF=0.0, kM=self.p.dM)
        basic = basic_reproduction_number(p, beta_mode=p.beta_mode).value
        vaccinated = vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value
        self.assertLess(vaccinated, basic)
        assert_allclose(vaccinated / basic, np.sqrt(1 - p.eV / 2), rtol=2e-15, atol=0)

    # Comprueba la identidad exacta cuando la vacuna no reduce susceptibilidad.
    def test_zero_efficacy_equals_basic(self):
        p = replace(self.p, eV=0.0, kF=self.p.dF, kM=self.p.dM)
        self.assertEqual(vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value,
                         basic_reproduction_number(p, beta_mode=p.beta_mode).value)

    # Comprueba que mayor vacunación femenina reduce Rv con los demás parámetros fijos.
    def test_increasing_female_vaccination_reduces_reproduction(self):
        p = replace(self.p, kF=self.p.dF, kM=self.p.dM)
        other = replace(p, kF=2 * p.kF)
        self.assertLess(vaccinated_reproduction_number(other, beta_mode=p.beta_mode).value,
                        vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value)

    # Comprueba que R0 ignora los campos de vacunación del objeto recibido.
    def test_basic_number_is_independent_of_vaccination(self):
        other = replace(self.p, kF=self.p.dF, kM=self.p.dM, eV=1.0)
        self.assertEqual(basic_reproduction_number(other, beta_mode=other.beta_mode).value,
                         basic_reproduction_number(self.p, beta_mode=self.p.beta_mode).value)

    # Comprueba que la recuperación masculina reduce el tiempo infeccioso utilizado.
    def test_male_recovery_is_included(self):
        without = replace(self.p, gamma_m=0.0)
        current = basic_reproduction_number(self.p, beta_mode=self.p.beta_mode).value
        reference = basic_reproduction_number(without, beta_mode=without.beta_mode).value
        self.assertLess(current, reference)
        assert_allclose(current / reference, np.sqrt(self.p.dM / (self.p.gamma_m + self.p.dM)), rtol=2e-15)

    # Comprueba reproducción nula si falta cualquiera de los dos enlaces de transmisión.
    def test_zero_transmission(self):
        # Anula un coeficiente a la vez sin modificar las incidencias almacenadas.
        for name in ("beta_f", "beta_m"):
            p = replace(self.p, **{name: 0.0})
            self.assertEqual(basic_reproduction_number(p, beta_mode=p.beta_mode).value, 0)
            self.assertEqual(vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value, 0)

    # Comprueba que no se consultan incidencias ni se recalculan coeficientes beta.
    def test_beta_policy_is_explicit_and_incidence_is_not_used(self):
        p = replace(self.p, incidence_f=float("nan"), incidence_m=float("nan"))
        expected = basic_reproduction_number(self.p, beta_mode=self.p.beta_mode).value
        with patch("hpv.models.tr0.parameters.adjust_beta_for_tr0", side_effect=AssertionError("No recalcular beta")):
            self.assertEqual(basic_reproduction_number(p, beta_mode="tr0_calculated").value, expected)
            vaccinated_reproduction_number(p, beta_mode="tr0_calculated")

    # Rechaza políticas omitidas, desconocidas o incompatibles con los coeficientes recibidos.
    def test_invalid_beta_policy(self):
        # Las dos funciones exigen confirmar explícitamente la política existente.
        for function in (basic_reproduction_number, vaccinated_reproduction_number):
            with self.subTest(function=function.__name__):
                with self.assertRaises(TypeError):
                    function(self.p)
                with self.assertRaises(ValueError):
                    function(self.p, beta_mode="unknown")
                with self.assertRaises(ValueError):
                    function(self.p, beta_mode=BetaMode.MATLAB_REPRODUCTION)

    # Rechaza entradas no epidemiológicas o no escalares en cada tasa utilizada por R0.
    def test_invalid_basic_parameters(self):
        # Incluye valores no finitos, negativos, complejos, booleanos y series.
        for name in ("beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "dF", "dM"):
            # Evalúa cada clase de entrada inválida en la tasa seleccionada.
            for invalid in (-1.0, float("nan"), float("inf"), float("-inf"), True, 1j, "1", np.array([1.0])):
                p = replace(self.p, **{name: invalid})
                with self.subTest(name=name, invalid=repr(invalid)):
                    with self.assertRaises(ValueError):
                        basic_reproduction_number(p, beta_mode=p.beta_mode)
                    with self.assertRaises(ValueError):
                        vaccinated_reproduction_number(p, beta_mode=p.beta_mode)

    # Rechaza tasas vacunales inválidas y eficacias fuera del intervalo admisible.
    def test_invalid_vaccination_parameters(self):
        # Comprueba las tres entradas de vacunación por separado.
        for name in ("eV", "kF", "kM"):
            # Evalúa las entradas inválidas sin convertirlas a tasas ni aplicar recortes.
            for invalid in (-1.0, float("nan"), float("inf"), True, 1j, "1", np.array([1.0])):
                p = replace(self.p, **{name: invalid})
                with self.subTest(name=name, invalid=repr(invalid)), self.assertRaises(ValueError):
                    vaccinated_reproduction_number(p, beta_mode=p.beta_mode)
        with self.assertRaises(ValueError):
            vaccinated_reproduction_number(replace(self.p, eV=1.01), beta_mode=self.p.beta_mode)

    # Rechaza el borde singular del DFE y las salidas infecciosas no positivas.
    def test_nonpositive_denominators(self):
        # No sustituye denominadores nulos por valores pequeños ni aplica recortes.
        for changes in ({"dF": 0.0}, {"dM": 0.0},
                        {"prC": 0.0, "gamma_f": 0.0, "dF": 0.0},
                        {"gamma_m": 0.0, "dM": 0.0}):
            p = replace(self.p, **changes)
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    basic_reproduction_number(p, beta_mode=p.beta_mode)
                with self.assertRaises(ValueError):
                    vaccinated_reproduction_number(p, beta_mode=p.beta_mode)

    # Rechaza sumas de parámetros finitos que exceden el rango numérico.
    def test_nonfinite_combined_denominators(self):
        with self.assertRaises(ValueError):
            basic_reproduction_number(replace(self.p, prC=1e308, gamma_f=1e308), beta_mode=self.p.beta_mode)
        with self.assertRaises(ValueError):
            vaccinated_reproduction_number(replace(self.p, dF=1e308, kF=1e308), beta_mode=self.p.beta_mode)

    # Rechaza contenedores incompatibles sin adaptar ni inventar parámetros.
    def test_invalid_parameter_container(self):
        with self.assertRaises(TypeError):
            basic_reproduction_number({}, beta_mode=self.p.beta_mode)

    # Conserva los valores utilizados, la política y los metadatos de la referencia existente.
    def test_result_provenance_and_independent_copies(self):
        p = deepcopy(self.p)
        original = deepcopy(p)
        result = vaccinated_reproduction_number(p, beta_mode=p.beta_mode)
        self.assertIsInstance(result, ReproductionNumberResult)
        self.assertEqual(result.quantity, "Rv")
        self.assertEqual(result.beta_mode, p.beta_mode.value)
        self.assertEqual(result.reference_year, 2022)
        self.assertEqual(set(result.parameters), {"beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "dF", "dM", "eV", "kF", "kM"})
        self.assertEqual(result.metadata, {name: p.metadata[name] for name in result.parameters})
        result.parameters["beta_f"] = -1
        result.metadata.clear()
        self.assertEqual(p, original)
        basic = basic_reproduction_number(p, beta_mode=p.beta_mode)
        self.assertEqual(basic.quantity, "R0")
        self.assertNotIn("kF", basic.parameters)

    # Evita declarar una referencia temporal única cuando la procedencia no la demuestra.
    def test_missing_or_mixed_reference_years(self):
        p = replace(self.p, metadata={})
        self.assertIsNone(basic_reproduction_number(p, beta_mode=p.beta_mode).reference_year)
        metadata = deepcopy(self.p.metadata)
        metadata["prC"] = replace(metadata["prC"], years=(2030,))
        p = replace(self.p, metadata=metadata)
        result = basic_reproduction_number(p, beta_mode=p.beta_mode)
        self.assertIsNone(result.reference_year)
        self.assertEqual(result.metadata["prC"].years, (2030,))

    # Confirma que sigma, dc y los ingresos no intervienen en las dos expresiones.
    def test_no_stochastic_or_recruitment_dependency(self):
        p = replace(self.p, sigma=2 * self.p.sigma, dc=2 * self.p.dc,
                    bF=2 * self.p.bF, bM=3 * self.p.bM)
        self.assertEqual(basic_reproduction_number(p, beta_mode=p.beta_mode).value,
                         basic_reproduction_number(self.p, beta_mode=self.p.beta_mode).value)
        self.assertEqual(vaccinated_reproduction_number(p, beta_mode=p.beta_mode).value,
                         vaccinated_reproduction_number(self.p, beta_mode=self.p.beta_mode).value)

    # Comprueba en un proceso limpio que importar el módulo no carga simuladores ni diagnósticos.
    def test_import_is_independent_of_simulations_and_historical_diagnostics(self):
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import hpv.model_analysis.r0; "
                "assert 'hpv.models.tr0.simulation' not in sys.modules; "
                "assert 'hpv.models.tr0.diagnostics' not in sys.modules")
        completed = subprocess.run([sys.executable, "-B", "-c", code, str(ROOT / "src")],
                                   capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stderr)


# Permite ejecutar estas pruebas directamente o mediante el descubrimiento de unittest.
if __name__ == "__main__":
    unittest.main()
