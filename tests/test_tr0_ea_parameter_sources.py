"""Fuente eA: lectura exacta, selección temporal e indicadores sin simulaciones."""

from copy import deepcopy
import csv
from dataclasses import fields, replace
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from numpy.testing import assert_allclose

from hpv.data import original_dataset, recalculate
from hpv.model_analysis.r0.adapters import ea_experiment_snapshot, tr0_ea_snapshot
from hpv.model_analysis.r0.tr0 import basic_reproduction_number, vaccinated_reproduction_number
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameter_sources import EA_RUN_DIRECTORY, EA_VERSION, load_ea_source
from hpv.models.tr0.parameters import BetaMode, CalibratedBetaMode, parameters_2022


class EAParameterSourceTests(unittest.TestCase):
    # Prepara únicamente entradas existentes y carga los archivos archivados de eA.
    @classmethod
    def setUpClass(cls):
        cls.source = load_ea_source()
        general = recalculate(original_dataset())
        cls.initial = initial_conditions(general)
        cls.base = parameters_2022(general, cls.initial, case=1)
        with (EA_RUN_DIRECTORY / "block_parameters.csv").open(encoding="utf-8", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))

    # Comprueba que la referencia es la versión temporal seleccionada de Tr0_eA.
    def test_selected_source_identity(self):
        self.assertEqual(self.source.run_directory, EA_RUN_DIRECTORY.resolve())
        self.assertEqual(self.source.name, "eA")
        self.assertEqual(self.source.methodology_version, EA_VERSION)
        self.assertEqual(self.source.demography_mode, "constant_population_differentiated")
        self.assertEqual(len(self.source.blocks), 4)

    # Compara cada valor recuperado con el número completo del CSV original.
    def test_exact_values_of_all_four_blocks(self):
        # Incluye cada año histórico para comprobar también los años interiores.
        for row in self.rows:
            expected = {name: float(row[name]) for name in ("beta_f", "beta_m", "prC")}
            # Comprueba que cada año interior conserva el mismo valor archivado.
            for year in range(int(row["start_year"]), int(row["end_year_inclusive"]) + 1):
                with self.subTest(year=year):
                    self.assertEqual(self.source.rates_at_year(year), expected)

    # Comprueba ambos lados de cada frontera, incluido el comienzo de la continuación.
    def test_block_boundaries(self):
        # Los cambios ocurren al comenzar el año, sin interpolar valores vecinos.
        for year, block in ((2016, 1), (2018, 1), (2019, 2), (2020, 3),
                            (2021, 3), (2022, 4), (2023, 4), (2024, 4), (2040, 4)):
            with self.subTest(year=year):
                self.assertEqual(self.source.block_at_year(year).block, block)

    # Comprueba que todos los años futuros conservan exactamente el último valor histórico.
    def test_constant_continuation_2024_to_2040(self):
        expected = self.source.rates_at_year(2023)
        # No deriva ninguna tendencia desde los bloques anteriores.
        for year in range(2024, 2041):
            self.assertEqual(self.source.rates_at_year(year), expected)

    # Rechaza años fuera de cobertura y tiempos que no son años calendario enteros.
    def test_invalid_years(self):
        # El selector anual no acepta booleanos ni fechas fraccionarias.
        for year in (2015, 2041, 2023.5, 2022.0, "2022", True, None):
            with self.subTest(year=year), self.assertRaises(ValueError):
                self.source.rates_at_year(year)

    # Verifica que aplicar tasas no sobrescribe ningún otro parámetro o política.
    def test_only_three_rates_and_provenance_change(self):
        scenario = replace(self.base.scenario, kF=2 * self.base.kF, kM=self.base.dM)
        base = replace(self.base, dF=2 * self.base.dF, gamma_m=2 * self.base.gamma_m,
                       kF=scenario.kF, kM=scenario.kM, scenario=scenario)
        before = deepcopy(base)
        actual = self.source.parameters_at_year(2040, base)
        # Compara todos los campos ajenos a las tasas y a la identificación de procedencia.
        for field in fields(base):
            if field.name not in ("beta_f", "beta_m", "prC", "beta_mode", "metadata"):
                self.assertEqual(getattr(actual, field.name), getattr(base, field.name))
        self.assertEqual(base, before)
        self.assertEqual(actual.metadata["kF"], base.metadata["kF"])
        self.assertEqual(actual.metadata["dF"], base.metadata["dF"])
        actual.metadata.clear()
        self.assertEqual(base, before)

    # Identifica las tasas calibradas y evita cualquier transformación desde incidencias.
    def test_explicit_calibrated_policy_and_no_beta_recalculation(self):
        with patch("hpv.models.tr0.parameters.adjust_beta_for_tr0", side_effect=AssertionError("No recalcular beta")):
            actual = self.source.parameters_at_year(2022, self.base)
        self.assertEqual(actual.beta_mode, CalibratedBetaMode.EA)
        self.assertNotIn(actual.beta_mode, tuple(BetaMode))
        self.assertEqual(actual.metadata["beta_f"].classification, "calibrated")
        self.assertIn(str(self.source.run_directory), actual.metadata["beta_f"].source)
        self.assertIn(self.source.file_hashes["block_parameters.csv"], actual.metadata["beta_f"].references)

    # Conserva el conjunto y los resultados de los dos modos de parametrización anteriores.
    def test_existing_beta_modes_are_unchanged(self):
        self.assertEqual(tuple(mode.value for mode in BetaMode), ("matlab_reproduction", "tr0_calculated"))
        general = recalculate(original_dataset())
        # Los constructores anteriores no se convierten en cargadores implícitos de eA.
        for mode in BetaMode:
            p = parameters_2022(general, self.initial, beta_mode=mode, case=1)
            before = deepcopy(p)
            self.source.parameters_at_year(2023, p)
            self.assertEqual(p, before)
            self.assertEqual(parameters_2022(general, self.initial, beta_mode=mode, case=1), before)
        with self.assertRaises(ValueError):
            parameters_2022(general, self.initial, beta_mode=CalibratedBetaMode.EA)

    # Comprueba las CI optimizadas contra el archivo completo, sin usar las CI centrales.
    def test_saved_initial_conditions_are_exact(self):
        data = json.loads((EA_RUN_DIRECTORY / "initial_conditions.json").read_text(encoding="utf-8"))
        # Conserva todos los compartimentos y los totales archivados.
        for name, value in data.items():
            self.assertEqual(getattr(self.source.initial_conditions, name), value)
        self.assertNotEqual(self.source.initial_conditions.I0F, self.initial.I0F)

    # Comprueba que la configuración histórica recupera exactamente sus valores fijos.
    def test_experiment_settings_use_archived_fixed_parameters(self):
        modified = replace(self.base, gamma_f=2 * self.base.gamma_f, sigma=0.0)
        snapshot = ea_experiment_snapshot(2022, modified, source=self.source)
        # La selección explícita de la configuración eA utiliza el archivo, no los valores del objeto auxiliar.
        for name, value in self.source.fixed_parameters.items():
            self.assertEqual(getattr(snapshot.parameters, name), value)
        self.assertTrue(snapshot.uses_experiment_settings)
        self.assertEqual(snapshot.fixed_reference_year, 2022)
        self.assertEqual(snapshot.demography_mode, self.source.demography_mode)
        self.assertEqual(modified.sigma, 0.0)

    # Comprueba los ocho años de vacunación efectiva y sus metadatos de aplicación.
    def test_exact_annual_vaccination_without_double_weighting(self):
        # Las tasas se copian del CSV; no se vuelven a multiplicar por el peso poblacional.
        for year, vaccination in self.source.vaccination.items():
            snapshot = ea_experiment_snapshot(year, self.base, source=self.source)
            p = snapshot.parameters
            with self.subTest(year=year):
                self.assertEqual(p.kF, vaccination.kF)
                self.assertEqual(p.kM, vaccination.kM)
                self.assertEqual(p.scenario.coverage_f, vaccination.coverage_f)
                self.assertEqual(p.scenario.effective_coverage_f, vaccination.effective_coverage_f)
                self.assertEqual(p.scenario.population_weight, vaccination.population_weight)
                self.assertEqual(p.scenario.reference_year, year)
                self.assertEqual(p.scenario.vaccination_formulation, "weighted_coverage")
                self.assertEqual(p.metadata["kF"].years, (year,))
        snapshot = ea_experiment_snapshot(2022, self.base, source=self.source)
        self.assertEqual(snapshot.parameters.scenario.coverage_f, 0.4801)
        self.assertNotEqual(snapshot.parameters.kF, self.base.kF)

    # Distingue el año evaluado de la referencia de las constantes archivadas.
    def test_snapshot_year_is_separate_from_parameter_reference(self):
        snapshot = ea_experiment_snapshot(2023, self.base, source=self.source)
        self.assertEqual(snapshot.evaluation_year, 2023)
        self.assertEqual(snapshot.parameters.metadata["dF"].years, (2022,))
        self.assertEqual(snapshot.parameters.metadata["beta_f"].years, (2023,))
        result = basic_reproduction_number(snapshot.parameters, beta_mode=snapshot.parameters.beta_mode)
        self.assertIsNone(result.reference_year)
        self.assertEqual(result.beta_mode, "ea_calibrated")

    # No inventa vacunación futura mientras permite aplicar las tasas eA a otra política explícita.
    def test_future_vaccination_requires_explicit_policy(self):
        with self.assertRaises(ValueError):
            ea_experiment_snapshot(2024, self.base, source=self.source)
        snapshot = tr0_ea_snapshot(2040, self.base, source=self.source)
        self.assertEqual(snapshot.evaluation_year, 2040)
        self.assertEqual(snapshot.parameters.kF, self.base.kF)
        self.assertEqual(snapshot.parameters.scenario, self.base.scenario)
        self.assertFalse(snapshot.uses_experiment_settings)
        self.assertEqual(snapshot.parameters.metadata["beta_f"].classification, "constant_continuation")
        self.assertIn("2022–2023", snapshot.parameters.metadata["beta_f"].notes)

    # Contrasta R0 y Rv con sustitución decimal independiente en 2022 y 2023.
    def test_r0_rv_for_2022_and_2023(self):
        results = {}
        # Congela cada instantánea por separado, sin integrar el sistema temporal.
        for year in (2022, 2023):
            snapshot = ea_experiment_snapshot(year, self.base, source=self.source)
            p = snapshot.parameters
            r0 = basic_reproduction_number(p, beta_mode=p.beta_mode)
            rv = vaccinated_reproduction_number(p, beta_mode=p.beta_mode)
            with localcontext() as context:
                context.prec = 70
                v = {name: Decimal.from_float(getattr(p, name)) for name in
                     ("beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "dF", "dM", "eV", "kF", "kM")}
                expected_r0 = (v["beta_f"] * v["beta_m"] /
                    ((v["prC"] + v["gamma_f"] + v["dF"]) * (v["gamma_m"] + v["dM"]))).sqrt()
                qf = (v["dF"] + (1 - v["eV"]) * v["kF"]) / (v["dF"] + v["kF"])
                qm = (v["dM"] + (1 - v["eV"]) * v["kM"]) / (v["dM"] + v["kM"])
                expected_rv = expected_r0 * (qf * qm).sqrt()
            assert_allclose(r0.value, float(expected_r0), rtol=2e-15, atol=0)
            assert_allclose(rv.value, float(expected_rv), rtol=2e-15, atol=0)
            with self.assertRaises(ValueError):
                basic_reproduction_number(p, beta_mode=BetaMode.TR0_CALCULATED)
            results[year] = (r0.value, rv.value)
        self.assertEqual(results[2022][0], results[2023][0])
        self.assertLess(results[2023][1], results[2022][1])

    # Comprueba que la carga y las evaluaciones conservan los archivos fuente byte por byte.
    def test_source_files_are_unchanged_and_mappings_are_read_only(self):
        source = load_ea_source()
        # Cada huella corresponde al contenido original leído para construir la fuente.
        for name, expected in source.file_hashes.items():
            self.assertEqual(hashlib.sha256((source.run_directory / name).read_bytes()).hexdigest(), expected)
        with self.assertRaises(TypeError):
            source.fixed_parameters["dF"] = 1.0
        with self.assertRaises(TypeError):
            source.vaccination[2024] = source.vaccination[2023]

    # Rechaza una discrepancia entre los bloques y las coordenadas ajustadas guardadas.
    def test_inconsistent_saved_parameters_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            # Copia solo los cinco archivos necesarios a un directorio temporal de prueba.
            for name in self.source.file_hashes:
                (target / name).write_bytes((self.source.run_directory / name).read_bytes())
            path = target / "parameters.csv"
            content = path.read_text(encoding="utf-8").replace("0.08782972616874932", "0.08782972616874933")
            content = content.replace("22.658720859381088", "20.0")
            path.write_text(content, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_ea_source(target)

    # Rechaza una versión anterior de eA aunque se conserve el nombre del experimento.
    def test_old_ea_methodology_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            # Trabaja sobre copias temporales; los resultados históricos permanecen intactos.
            for name in self.source.file_hashes:
                (target / name).write_bytes((self.source.run_directory / name).read_bytes())
            path = target / "experiment.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["methodology_version"] = "constraints_only_multistart_v2"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_ea_source(target)
