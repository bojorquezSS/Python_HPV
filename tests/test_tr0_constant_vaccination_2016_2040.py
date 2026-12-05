"""Verifica coberturas constantes desde 2016 y comparabilidad con el experimento A."""

import csv
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
import pytest

from hpv.experiments.tr0 import constant_vaccination_2016_2040 as experiment
from hpv.experiments.tr0 import vaccination_2016_2040 as shared
from hpv.experiments.tr0 import vaccination_figures as figures
from hpv.parameters.demography import original_inputs


# Prepara parámetros y banco archivado una sola vez sin recalibraciones.
@pytest.fixture(scope="module")
def prepared():
    return experiment.prepare()


# Integra siete ramas desde las mismas condiciones iniciales con políticas distintas desde 2016.
@pytest.fixture(scope="module")
def result(prepared):
    setup, bank, _ = prepared
    return shared.simulate(setup, increments=bank, common_history_years=0)


# Contrasta los 25 años de cada política contra el par nominal autorizado.
@pytest.mark.parametrize("case", range(7))
def test_constant_coverages_since_2016(prepared, case):
    setup, _, _ = prepared
    rows = setup.schedules[f"E{case+1}"]
    assert [row["year"] for row in rows] == list(range(2016, 2041))
    assert all((row["coverage_f"], row["coverage_m"]) == shared.COVERAGES[case] for row in rows)


# Recalcula independientemente pesos por sexo y tasas con las series originales CONAPO.
def test_weighted_rates_and_zero_e1(prepared):
    setup, _, _ = prepared
    population = original_inputs().pob
    # Revisa ambos sexos y todos los años, sin aplicar de nuevo la ponderación.
    for rows in setup.schedules.values():
        for i, row in enumerate(rows):
            for sex, total in (("f", "Nf_datos"), ("m", "Nm_datos")):
                weight = population[f"P15_19_{sex}"][i] / population[total][i]
                effective = weight * row[f"coverage_{sex}"]
                assert row[f"weight_{sex}"] == weight
                assert row[f"effective_coverage_{sex}"] == effective
                assert_allclose(row[f"k{sex.upper()}"], -np.log1p(-effective), rtol=2e-13, atol=1e-16)
    assert all(row["kF"] == row["kM"] == 0 for row in setup.schedules["E1"])
    assert setup.schedules["E7"][0]["kF"] != setup.schedules["E7"][-1]["kF"]


# Comprueba identidad exacta de parámetros y condiciones iniciales con A.
def test_fixed_parameters_and_initial_conditions_match_A(prepared):
    setup, _, config = prepared
    assert {name: getattr(setup.parameters, name) for name in config["fixed_parameters"]} == config["fixed_parameters"]
    assert_array_equal(setup.initial.state, [.975682, 0, .024, 0, .000318, .95, 0, .05, 0])
    assert setup.initial.state[1] == setup.initial.state[6] == 0
    assert setup.parameters.beta_mode.value == "ea_calibrated"


# Verifica que A y B usan exactamente los mismos 4,000 incrementos archivados.
def test_exact_archived_noise_and_grid(prepared, result):
    _, bank, config = prepared
    assert_array_equal(result["bank"], bank)
    assert_array_equal(bank, np.random.default_rng(123).standard_normal((16, 250)) * np.sqrt(.1))
    assert result["bank_sha256"] == config["bank_sha256"]
    assert_array_equal(result["times"], np.arange(251) * .1)
    assert 2016 + result["times"][-1] == 2041
    assert not bank.flags.writeable


# Comprueba primera actualización de cada rama y divergencia desde el primer paso.
def test_initial_states_and_immediate_divergence(prepared, result):
    setup, bank, _ = prepared
    assert experiment.verify_result(setup, result, bank)["original_first_em_step_verified"]
    reference = result["states"]["E1"]
    # La igualdad entre escenarios se limita al nodo inicial, sin forzar una historia común.
    for name, states in result["states"].items():
        assert_array_equal(states[:, 0], reference[:, 0])
        if name != "E1":
            assert not np.array_equal(states[:, 1], reference[:, 1])
    with np.load(experiment.REFERENCE / "E1/E1_trajectories.npz") as archive:
        assert not np.array_equal(reference[:, 1:], archive["states"][:, 1:])


# Rechaza compartir años cuyas coberturas no son idénticas entre ramas.
def test_conflicting_common_history_rejected(prepared):
    setup, bank, _ = prepared
    with pytest.raises(ValueError, match="políticas difieren"):
        shared.simulate(setup, increments=bank)


# Comprueba finitud, no negatividad y balances demográficos con el ruido original.
def test_finite_nonnegative_and_population_balances(prepared, result):
    setup, bank, _ = prepared
    # No recorta ni renormaliza estados; incluye el efecto estocástico sobre el total femenino.
    for name, states in result["states"].items():
        assert np.isfinite(states).all() and states.min() >= 0
        entries = result["incidence"][name]
        assert entries.shape == (16, 25, 3) and np.isfinite(entries).all() and entries.min() >= 0
        assert_allclose(states[..., 5:].sum(axis=-1), 1, atol=1e-11, rtol=0)
        assert_allclose(np.diff(states[..., :5].sum(axis=-1), axis=1),
                        setup.parameters.sigma * states[:, :-1, 4] * bank, atol=1e-12, rtol=0)


# Contrasta las incidencias con una suma independiente de los diez trapecios de cada año.
def test_annual_entries_from_original_flows(prepared, result):
    setup, _, _ = prepared
    # Verifica todos los años y las tres entradas sin utilizar diferencias de estados.
    for name, states in result["states"].items():
        flows = shared.entry_flows(states, setup.parameters)
        intervals = .5 * (flows[:, :-1] + flows[:, 1:]) * np.diff(result["times"])[None, :, None]
        assert_allclose(result["incidence"][name], intervals.reshape(16, 25, 10, 3).sum(axis=2), rtol=3e-15, atol=1e-17)


# Repite con la semilla para verificar reproducción exacta del banco, estados e incidencias.
def test_exact_reproducibility(prepared, result):
    setup, _, _ = prepared
    repeated = shared.simulate(setup, common_history_years=0)
    # Incluye las siete ramas completas, sin promediar antes de comparar.
    for name in result["states"]:
        assert_array_equal(result["states"][name], repeated["states"][name])
        assert_array_equal(result["incidence"][name], repeated["incidence"][name])


# Comprueba la comparación B-A y el manejo explícito de referencias nulas.
def test_comparison_and_zero_denominators(tmp_path, result):
    rows = experiment.comparison_rows(experiment.REFERENCE, result)
    assert len(rows) == 42
    # Contrasta diferencias firmadas, magnitudes y porcentajes respecto a A.
    for row in rows:
        difference = row["B_value"] - row["A_value"]
        assert row["difference_B_minus_A"] == difference
        assert row["absolute_difference"] == abs(difference)
        assert_allclose(row["relative_difference_percent"], 100 * difference / row["A_value"])
    folder = tmp_path / "E1"
    folder.mkdir()
    np.savez(folder / "E1_trajectories.npz", times=result["times"],
             states=np.zeros((16, 251, 9)), annual_incidence=np.zeros((16, 25, 3)))
    zero = experiment.comparison_rows(tmp_path, {**result, "states": {"E1": result["states"]["E1"]}})
    assert all(row["relative_difference_percent"] is None and not row["relative_difference_defined"] for row in zero)


# Verifica los 25 cierres anuales de los nueve compartimentos y sus unidades.
def test_annual_compartment_sampling(result):
    rows = experiment.annual_compartments(result, "E7")
    assert len(rows) == 225
    assert rows[0]["year"] == 2016 and rows[0]["calendar_year"] == 2017
    assert rows[-1]["year"] == 2040 and rows[-1]["calendar_year"] == 2041
    assert rows[0]["instant"] == "end_of_year"
    assert rows[0]["mean_per100000"] == float((result["states"]["E7"][:, 10, 0] * 1e5).mean())


# Inspecciona una figura principal real: solo estados, dos paneles, leyendas y curvas correctas.
def test_main_figure_and_reusable_plotter(tmp_path, prepared, result):
    from dataclasses import asdict
    from matplotlib.figure import Figure
    from PIL import Image
    setup, _, _ = prepared
    np.savez(tmp_path / "E7_trajectories.npz", times=result["times"],
             states=result["states"]["E7"], compartments=np.array(shared.COMPARTMENTS))
    captured = []
    save = Figure.savefig

    # Captura los paneles al exportarlos, conservando el guardado real.
    def record(figure, *args, **kwargs):
        if not captured:
            captured.append([(axis.get_title(), axis.get_xlabel(), axis.get_ylabel(),
                              [(line.get_label(), line.get_ydata().copy()) for line in axis.lines])
                             for axis in figure.axes])
            assert figure._suptitle is None and not figure.texts
        return save(figure, *args, **kwargs)

    with patch.object(Figure, "savefig", record):
        png, pdf = figures.write_all_compartments(tmp_path, "E7", asdict(setup.initial))
    assert [row[0] for row in captured[0]] == ["A) Women", "B) Men"]
    assert all(row[1:3] == ("Year", "Population per 100,000") for row in captured[0])
    lines = [line for row in captured[0] for line in row[3]]
    assert [line[0] for line in lines] == list(shared.COMPARTMENTS)
    # Las nueve curvas deben ser exactamente las medias de las trayectorias archivadas.
    for index, (_, values) in enumerate(lines):
        assert_array_equal(values, result["states"]["E7"].mean(axis=0)[:, index] * 1e5)
    with Image.open(png) as image:
        assert_allclose(image.info["dpi"], (300, 300), atol=.01)
    assert b"/Subtype /Image" not in pdf.read_bytes()


# Revisa todas las tablas y metadatos sin repetir simulaciones ni las catorce figuras.
def test_new_export_and_original_preservation(tmp_path, prepared, result):
    destination = tmp_path / "B"
    with patch.object(experiment, "prepare", return_value=prepared), \
         patch.object(shared, "simulate", return_value=result), \
         patch.object(shared, "write_figure", return_value=()), \
         patch.object(experiment, "write_all_compartments", return_value=()):
        _, summary, comparison = experiment.execute(destination)
    assert len(summary) == 21 and len(comparison) == 42
    config = json.loads((destination / "configuration.json").read_text(encoding="utf-8"))
    assert config["coverage_policy"] == "fixed_from_2016"
    assert config["historical_vaccination"] == "Not used in any year or scenario"
    assert config["prospective_coverages_start"] == 2016
    verification = json.loads((destination / "verification.json").read_text(encoding="utf-8"))
    assert verification["original_A_files_unchanged"] and verification["reproducible_exactly"]
    # Las siete carpetas contienen CSV separados y ocupaciones anuales de todos los compartimentos.
    for case in range(1, 8):
        folder = destination / f"E{case}"
        with (folder / f"E{case}_annual_compartments.csv").open(encoding="utf-8", newline="") as stream:
            assert len(list(csv.DictReader(stream))) == 225
        assert (folder / f"E{case}_vaccination.csv").exists()
        assert (folder / f"E{case}_annual_incidence.csv").exists()


# Evita sobrescribir el experimento A o cualquier destino existente antes de integrar.
def test_existing_destination_is_rejected(tmp_path):
    with patch.object(experiment, "prepare", side_effect=AssertionError("No preparar")):
        with pytest.raises(FileExistsError):
            experiment.execute(tmp_path)


# Impide crear archivos nuevos dentro del experimento A aunque no se sobrescriba un archivo individual.
def test_nested_destination_inside_A_is_rejected():
    with patch.object(experiment, "prepare", side_effect=AssertionError("No preparar")):
        with pytest.raises(ValueError, match="fuera"):
            experiment.execute(experiment.REFERENCE / "forbidden_new_experiment")


# Comprueba que la generalización conserva exactamente las trayectorias archivadas del experimento A.
def test_legacy_default_reproduces_archived_A():
    legacy = shared.simulate(shared.prepare())
    # Compara estados, ruido implícito y flujos anuales sin modificar archivos originales.
    for scenario in legacy["states"]:
        with np.load(experiment.REFERENCE / scenario / f"{scenario}_trajectories.npz") as archive:
            assert_array_equal(legacy["states"][scenario], archive["states"])
            assert_array_equal(legacy["incidence"][scenario], archive["annual_incidence"])


# Comprueba todas las huellas originales después de los ensayos.
def test_all_previous_results_unchanged(prepared, result):
    setup, _, _ = prepared
    # Incluye eA, el contrafactual y los 62 archivos del experimento A.
    for folder, expected in setup.protected.items():
        assert shared.source_hashes(Path(folder)) == expected
