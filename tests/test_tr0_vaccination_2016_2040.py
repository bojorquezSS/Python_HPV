"""Verifica el experimento constante 2016–2040 y la vacunación ponderada por sexo."""

import csv
import hashlib
import json
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
import pytest

from hpv.experiments.tr0 import vaccination_2016_2040 as experiment
from hpv.models.tr0 import parameters as parameter_module
from hpv.models.tr0.equations import drift, diffusion
from hpv.parameters.demography import original_inputs


# Recupera la configuración autorizada sin invocar políticas beta de la referencia anterior.
@pytest.fixture(scope="module")
def setup():
    with patch.object(parameter_module, "parameters_2022", side_effect=AssertionError("Política beta excluida")):
        return experiment.prepare()


# Ejecuta una sola vez las siete ramas completas con el banco compartido de 16 trayectorias.
@pytest.fixture(scope="module")
def result(setup):
    return experiment.simulate(setup)


# Comprueba la procedencia y los valores exactos de las tres tasas del último bloque.
def test_last_ea_rates_are_constant_and_explicit(setup):
    assert setup.parameters.beta_mode.value == "ea_calibrated"
    assert {name: getattr(setup.parameters, name) for name in experiment.EXPECTED_RATES} == {
        "beta_f": .12368387736771283, "beta_m": 31.908541382633743, "prC": .06892497055705349}
    assert all("2016–2040" in item.notes for item in setup.parameters.metadata.values())


# Conserva las constantes centrales de 2022 y el ruido original, sin transferir las CI ajustadas de eA.
def test_central_constants_and_initial_vector(setup):
    assert_array_equal(setup.initial.state, [.975682, 0, .024, 0, .000318, .95, 0, .05, 0])
    assert setup.initial.N0F == setup.initial.N0M == 1.
    expected = dict(gamma_f=.72, gamma_m=1.36, bF=.03154112430050455,
        bM=.03391681917536824, dF=.025130344549108972, dM=.025516850844651016,
        dc=.12924154928481277, eV=.93, sigma=.0003)
    assert {name: getattr(setup.parameters, name) for name in expected} == expected


# Comprueba las ocho coberturas históricas y la activación de cada política en 2024.
@pytest.mark.parametrize("case", range(7))
def test_historical_coverages_and_prospective_switch(setup, case):
    rows = setup.schedules[f"E{case+1}"]
    expected = [.9836, .9921, .9884, .97, .1122, .0045, .4801, .5775]
    assert [row["coverage_f"] for row in rows[:8]] == expected
    assert all(row["coverage_m"] == row["kM"] == 0 for row in rows[:8])
    assert all((row["coverage_f"], row["coverage_m"]) == experiment.COVERAGES[case] for row in rows[8:])
    assert rows[7]["year"] == 2023 and rows[8]["year"] == 2024


# Contrasta ambas ponderaciones con una fórmula independiente y los datos demográficos anuales.
def test_both_sex_coverage_to_rate_without_double_weight(setup):
    pop = original_inputs().pob
    # Verifica todos los escenarios, años y sexos, incluidos pesos que cambian con cobertura fija.
    for rows in setup.schedules.values():
        for index, row in enumerate(rows):
            for sex, total in (("f", "Nf_datos"), ("m", "Nm_datos")):
                weight = pop[f"P15_19_{sex}"][index]/pop[total][index]
                effective = weight*row[f"coverage_{sex}"]
                assert row[f"weight_{sex}"] == weight
                assert row[f"effective_coverage_{sex}"] == effective
                assert_allclose(row[f"k{sex.upper()}"], -np.log1p(-effective), rtol=2e-13, atol=1e-16)
    assert setup.schedules["E7"][8]["kM"] < .3
    assert setup.schedules["E7"][8]["kM"] != setup.schedules["E7"][-1]["kM"]


# Verifica el horizonte, el paso original y el banco nuevo en lugar de reutilizar ruido histórico.
def test_grid_and_common_brownian_bank(result):
    assert_array_equal(result["times"], np.arange(251)*.1)
    assert result["times"][-1] == 25.
    assert result["bank"].shape == (16, 250)
    expected = np.random.default_rng(123).standard_normal((16, 250))*np.sqrt(.1)
    assert_array_equal(result["bank"], expected)
    assert not result["bank"].flags.writeable


# Comprueba igualdad exacta hasta la frontera de 2024 y divergencia posterior de los estados.
def test_exact_history_and_branch_continuity(setup, result):
    reference = result["states"]["E1"]
    # Cada rama conserva las CI centrales y los 81 nodos comunes, incluido enero de 2024.
    for name, x in result["states"].items():
        assert x.shape == (16, 251, 9)
        assert_array_equal(x[:, 0], np.repeat(setup.initial.state[None], 16, axis=0))
        assert_array_equal(x[:, :81], reference[:, :81])
        assert_array_equal(result["incidence"][name][:, :8], result["incidence"]["E1"][:, :8])
        if name != "E1":
            assert not np.array_equal(x[:, 81:], reference[:, 81:])


# Contrasta el primer paso con la deriva y difusión originales del modelo.
def test_original_euler_maruyama_step(setup, result):
    from dataclasses import replace
    rates = setup.schedules["E1"][0]
    p = replace(setup.parameters, kF=rates["kF"], kM=rates["kM"])
    x = setup.initial.state
    expected = x + .1*drift(x, p, setup.initial, demography_mode=experiment.MODE) + diffusion(x, p)*result["bank"][0, 0]
    assert_allclose(result["states"]["E1"][0, 1], expected, rtol=0, atol=1e-16)


# Comprueba finitud, no negatividad y los balances poblacionales de cada escenario.
def test_finite_nonnegative_states_and_original_population_balance(setup, result):
    # Incluye el efecto del ruido en Nf; no impone una renormalización artificial.
    for name, x in result["states"].items():
        assert np.isfinite(x).all() and np.min(x) >= 0
        assert np.isfinite(result["incidence"][name]).all() and np.min(result["incidence"][name]) >= 0
        nf, nm = x[..., :5].sum(axis=2), x[..., 5:].sum(axis=2)
        assert_allclose(nm, 1., rtol=0, atol=1e-11)
        assert_allclose(np.diff(nf, axis=1), setup.parameters.sigma*x[:, :-1, 4]*result["bank"], rtol=0, atol=1e-12)


# Repite con la semilla y con incrementos explícitos para verificar reproducción exacta e inmutabilidad.
def test_exact_reproducibility_and_unchanged_explicit_noise(setup, result):
    before = hashlib.sha256(result["bank"].tobytes()).digest()
    replay = experiment.simulate(setup)
    explicit = experiment.simulate(setup, increments=result["bank"])
    # Compara trayectorias completas e incidencias calculadas antes de promediar.
    for name in setup.schedules:
        assert_array_equal(result["states"][name], replay["states"][name])
        assert_array_equal(result["states"][name], explicit["states"][name])
        assert_array_equal(result["incidence"][name], replay["incidence"][name])
    assert hashlib.sha256(result["bank"].tobytes()).digest() == before


# Verifica una integral lineal analítica y la ausencia de duplicación de fronteras anuales.
def test_annual_trapezoids_and_independent_interval_sum(setup, result):
    t = result["times"]
    x = np.broadcast_to(setup.initial.state, (2, len(t), 9)).copy()
    x[..., 2] = .01+.002*t
    values = experiment.annual_entries(t, x, setup.parameters)
    expected = setup.parameters.prC*(.01+.002*(np.arange(25)+.5))
    assert_allclose(values[..., 2], np.broadcast_to(expected, (2, 25)), rtol=3e-15)
    # Suma independientemente los diez trapecios de cada año sobre las trayectorias reales.
    for name, states in result["states"].items():
        flows = experiment.entry_flows(states, setup.parameters)
        intervals = .5*(flows[:, :-1]+flows[:, 1:])*np.diff(t)[None, :, None]
        expected = intervals.reshape(16, 25, 10, 3).sum(axis=2)
        assert_allclose(result["incidence"][name], expected, rtol=3e-15, atol=1e-17)


# Rechaza mallas incompletas en vez de interpolar o inventar fronteras de integración.
def test_missing_annual_boundary_rejected(setup, result):
    keep = np.arange(251) != 80
    with pytest.raises(ValueError, match="frontera"):
        experiment.annual_entries(result["times"][keep], result["states"]["E1"][:, keep], setup.parameters)


# Inspecciona una exportación real de seis paneles, incluyendo el formato vectorial.
def test_figure_format_and_english_labels(tmp_path, result):
    from matplotlib.figure import Figure
    from PIL import Image
    captured = []
    save = Figure.savefig

    # Conserva el comportamiento del exportador mientras captura los objetos gráficos.
    def record(figure, *args, **kwargs):
        captured.append(figure)
        return save(figure, *args, **kwargs)

    with patch.object(Figure, "savefig", record):
        png, pdf = experiment.write_figure(tmp_path, "E2", result)
    figure = captured[0]
    assert len(figure.axes) == 6 and figure._suptitle is None
    assert [text.get_text() for text in figure.texts] == ["Prevalence", "Incidence"]
    assert [axis.get_title() for axis in figure.axes] == [
        "A) Female HPV infection", "B) Male HPV infection", "C) CC",
        "D) Female HPV infection", "E) Male HPV infection", "F) CC"]
    assert "men" in figure.axes[1].get_ylabel().lower()
    assert "men" in figure.axes[4].get_ylabel().lower()
    assert png.name.startswith("E2_") and pdf.name.startswith("E2_")
    with Image.open(png) as image:
        assert image.size == (4500, 2700)
        assert_allclose(image.info["dpi"], [300, 300], atol=.01)
    assert b"/Subtype /Image" not in pdf.read_bytes()


# Verifica la organización E1–E7 y las tablas exportadas sin repetir simulaciones ni siete figuras en la prueba.
def test_export_organization_and_parameter_provenance(tmp_path, setup, result):
    output = tmp_path / "vacunacion_2016_2040"
    with patch.object(experiment, "prepare", return_value=setup), \
         patch.object(experiment, "simulate", return_value=result), \
         patch.object(experiment, "write_figure", return_value=()):
        destination, summary = experiment.execute(output)
    assert destination == output
    assert len(summary) == 21
    assert sorted(p.name for p in output.iterdir() if p.is_dir()) == [f"E{i}" for i in range(1, 8)]
    config = json.loads((output / "configuration.json").read_text(encoding="utf-8"))
    assert config["parameter_policy"] == "ea_2022_2023_rates_constant_over_2016_2040"
    assert "No es una reproducción" in config["methodology_note"]
    assert config["end_exclusive"] == "2041-01-01"
    # Revisa que cada CSV conserve los datos normalizados y que el banco sea único y común.
    for name in setup.schedules:
        with (output / name / f"{name}_annual_incidence.csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) == 75
        assert all("mean_normalized" in row and "mean_per100000" in row for row in rows)
        assert (output / name / f"{name}_trajectories.npz").exists()
    assert json.loads((output / "verification.json").read_text())["originals_unchanged"]


# Impide sobrescribir resultados previos antes de preparar parámetros o ejecutar integraciones.
def test_existing_output_is_never_overwritten(tmp_path):
    with patch.object(experiment, "prepare", side_effect=AssertionError("No preparar")):
        with pytest.raises(FileExistsError):
            experiment.execute(tmp_path)


# Comprueba la conservación de eA y del contrafactual tras todos los ensayos del experimento nuevo.
def test_original_results_unchanged(setup, result):
    from pathlib import Path
    # Contrasta cada archivo protegido con la huella tomada antes de las simulaciones.
    for folder, expected in setup.protected.items():
        assert experiment.source_hashes(Path(folder)) == expected
