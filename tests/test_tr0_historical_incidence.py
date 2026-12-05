"""Comprueba incidencias de flujos archivados sin ejecutar simulaciones."""

from copy import copy
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
import pytest

from hpv.calibrations.Tr0.annual_incidence import annual_incidence
from hpv.experiments.contrafactual import tr0_historical as original
from hpv.experiments.contrafactual import tr0_historical_incidence as analysis
from hpv.models.tr0.equations import drift


# Recupera una sola vez las trayectorias y los parámetros existentes, sin regenerarlos.
@pytest.fixture(scope="module")
def saved():
    with patch.object(original, "simulate_pair", side_effect=AssertionError("No simular")), \
         patch.object(original, "simulate_ensemble", side_effect=AssertionError("No integrar")):
        return analysis.load_saved_run()


# Calcula una sola vez los tres flujos anuales de las dos ramas archivadas.
@pytest.fixture(scope="module")
def integrals(saved):
    return {key: analysis.annual_entry_integrals(saved.times, x, saved.parameters)
            for key, x in saved.states.items()}


# Verifica malla, bloques, lectura inmutable y reproducción exacta de la prevalencia.
def test_archive_is_complete_and_prevalence_matches(saved):
    assert saved.times.shape == (801,)
    assert not saved.times.flags.writeable
    assert [int(row["block"]) for row in saved.annual_rows] == [1, 1, 1, 2, 3, 3, 4, 4]
    analysis.verify_prevalence(saved)
    # Mantiene la escala inicial y todas las trayectorias de cada escenario.
    for x in saved.states.values():
        assert x.shape == (16, 801, 9)
        assert not x.flags.writeable


# Contrasta los tres flujos contra las entradas de las ecuaciones actuales de Tr0.
@pytest.mark.parametrize("year_index", range(8))
def test_entry_flows_match_differential_equations(saved, year_index):
    p = copy(saved.parameters[year_index])
    p.bF, p.bM = .03, .03
    p.kF = float(saved.annual_rows[year_index]["historical_kF"])
    p.kM = 0.0
    initial = SimpleNamespace(N0F=1., N0M=1.)
    # Examina ambas ramas en un nodo interior de cada año y bloque.
    for x in saved.states.values():
        state = x[0, 100*year_index+50]
        dx = drift(state, p, initial, demography_mode="constant_population_differentiated")
        expected = [dx[2]+(p.prC+p.gamma_f+p.dF)*state[2],
                    dx[7]+(p.gamma_m+p.dM)*state[7], dx[4]+p.dc*state[4]]
        assert_allclose(analysis.entry_flows(state, p), expected, rtol=2e-14, atol=1e-18)


# Verifica los denominadores instantáneos y las infecciones residuales en vacunados.
def test_flow_denominators_are_sex_specific_and_not_fixed():
    x = np.array([.6, .2, .1, .3, .4, .5, .1, .2, .1])
    p = SimpleNamespace(beta_f=.3, beta_m=.7, prC=.04, eV=.8)
    expected = [.3*(.2/.9)*(.6+.2*.2), .7*(.1/1.6)*(.5+.2*.1), .04*.1]
    assert_allclose(analysis.entry_flows(x, p), expected)


# Contrasta una integración independiente por subintervalos con el operador reutilizado.
def test_all_annual_values_match_independent_trapezoids(saved, integrals):
    # Evalúa cada escenario antes de obtener medias para conservar la no linealidad.
    for key, x in saved.states.items():
        expected_female_cc = annual_incidence(saved.times, x, saved.parameters)
        assert_array_equal(integrals[key][..., [0, 2]], expected_female_cc)
        # Forma explícitamente cada trapecio, usando los parámetros del año a ambos extremos.
        for year_index, p in enumerate(saved.parameters):
            left, right = 100*year_index, 100*(year_index+1)
            section = x[:, left:right+1]
            nf = section[..., :5].sum(axis=-1)
            nm = section[..., 5:].sum(axis=-1)
            flows = np.stack((p.beta_f*(section[..., 7]/nm)*(section[..., 0]+(1-p.eV)*section[..., 1]),
                              p.beta_m*(section[..., 2]/nf)*(section[..., 5]+(1-p.eV)*section[..., 6]),
                              p.prC*section[..., 2]), axis=-1)
            dt = np.diff(saved.times[left:right+1])
            expected = (.5*(flows[:, :-1]+flows[:, 1:])*dt[None, :, None]).sum(axis=1)
            assert_allclose(integrals[key][:, year_index], expected, rtol=3e-15, atol=0)


# Demuestra que una frontera compartida no añade tiempo ni mezcla tasas de otro bloque.
def test_year_boundaries_do_not_duplicate_intervals_or_mix_parameters():
    t = np.arange(801)*.01
    x = np.broadcast_to([.6, .1, .1, .1, .1, .6, .1, .1, .2], (2, len(t), 9)).copy()
    parameters = tuple(SimpleNamespace(beta_f=.1*(i+1), beta_m=.2*(i+1),
                                      prC=.01*(i+1), eV=.9) for i in range(8))
    result = analysis.annual_entry_integrals(t, x, parameters)
    expected = np.array([analysis.entry_flows(x[0, 0], p) for p in parameters])
    assert_allclose(result, np.broadcast_to(expected, result.shape), rtol=2e-15)
    assert_allclose(result.sum(axis=1), np.broadcast_to(expected.sum(axis=0), (2, 3)), rtol=2e-15)


# Valida trapecios con un flujo lineal cuyo valor integral se conoce analíticamente.
def test_linear_cancer_flow_has_exact_annual_integrals():
    t = np.arange(33)/4
    x = np.broadcast_to([.6, .1, .1, .1, .1, .6, .1, .1, .2], (1, len(t), 9)).copy()
    x[:, :, 2] = .01+.002*t
    p = SimpleNamespace(beta_f=.1, beta_m=.2, prC=.04, eV=.9)
    result = analysis.annual_entry_integrals(t, x, (p,)*8)
    assert_allclose(result[0, :, 2], p.prC*(.01+.002*(np.arange(8)+.5)), rtol=1e-14)


# Comprueba que promediar estados antes de evaluar el flujo daría otro resultado.
def test_nonlinear_flows_are_integrated_before_ensemble_mean():
    t = np.arange(9, dtype=float)
    x = np.broadcast_to([.6, .1, .1, .1, .1, .6, .1, .1, .2], (2, len(t), 9)).copy()
    x[0, :, 0], x[1, :, 0] = .8, .2
    x[0, :, 7], x[1, :, 7] = .2, .05
    p = SimpleNamespace(beta_f=.1, beta_m=.2, prC=.04, eV=.9)
    per_path = analysis.annual_entry_integrals(t, x, (p,)*8).mean(axis=0)
    mean_first = analysis.annual_entry_integrals(t, x.mean(axis=0, keepdims=True), (p,)*8)[0]
    assert not np.allclose(per_path[:, 0], mean_first[:, 0], rtol=1e-3, atol=0)


# Rechaza estados no admisibles sin recortarlos ni modificar las entradas.
@pytest.mark.parametrize("invalid", (np.nan, np.inf, -.01))
def test_invalid_states_are_rejected(invalid):
    x = np.ones(9)
    x[4] = invalid
    with pytest.raises(ValueError):
        analysis.entry_flows(x, SimpleNamespace(beta_f=.1, beta_m=.2, prC=.04, eV=.9))


# Impide integrar un año incompleto sin su frontera explícita.
def test_missing_annual_boundary_is_rejected(saved):
    keep = np.arange(len(saved.times)) != 300
    with pytest.raises(ValueError, match="fronteras"):
        analysis.annual_entry_integrals(saved.times[keep], saved.states["historical"][:, keep], saved.parameters)


# Verifica unidades, parámetros, calendarios y cantidades finitas no negativas en el CSV.
def test_csv_rows_use_exact_parameters_and_correct_initial_population(saved, integrals):
    rows = analysis.incidence_rows(saved, integrals)
    assert len(rows) == 8*3*2
    # Contrasta cada fila con las tasas archivadas sin volver a ponderarlas.
    for row in rows:
        index = row["year"]-2016
        flow_index = analysis.ENTRY_NAMES.index(row["entry_flow"])
        key = "historical" if row["scenario"] == "Historical vaccination" else "no_vaccination"
        assert row["reference_population"] == ("initial men" if flow_index == 1 else "initial women")
        assert row["kF"] == float(saved.annual_rows[index][f"{key}_kF"])
        assert row["kM"] == 0.
        assert row["beta_f"] == saved.parameters[index].beta_f
        assert row["mean_per100000"] == float((integrals[key][:, index, flow_index]*1e5).mean())
        assert np.isfinite([row["mean_per100000"], row["min_per100000"], row["max_per100000"]]).all()
        assert 0 <= row["min_per100000"] <= row["mean_per100000"] <= row["max_per100000"]


# Verifica exportaciones reales, formato gráfico y prohibición de sobrescribir el CSV.
def test_outputs_and_figure_presentation(tmp_path, saved, integrals):
    from PIL import Image
    from matplotlib.figure import Figure

    captured = []
    original_savefig = Figure.savefig

    # Inspecciona los seis paneles durante la exportación sin alterar el dibujo.
    def capture(figure, *args, **kwargs):
        captured.append(figure)
        return original_savefig(figure, *args, **kwargs)

    csv_path = tmp_path / analysis.CSV_NAME
    original.write_csv(csv_path, analysis.incidence_rows(saved, integrals))
    with pytest.raises(FileExistsError):
        original.write_csv(csv_path, analysis.incidence_rows(saved, integrals))
    with patch.object(Figure, "savefig", capture):
        png, pdf = analysis.write_figure(tmp_path, saved, integrals)
    figure = captured[0]
    assert len(figure.axes) == 6
    assert [axis.get_title() for axis in figure.axes] == [
        "A) Female HPV infection", "B) Male HPV infection", "C) CC",
        "D) Female HPV infection", "E) Male HPV infection", "F) CC"]
    assert [text.get_text() for text in figure.texts] == ["Prevalence", "Incidence"]
    assert [text.get_text() for text in figure.legends[0].texts] == ["Historical vaccination", "No vaccination"]
    assert figure._suptitle is None
    # Comprueba que solo la incidencia presenta marcadores en ocho años discretos.
    for index, axis in enumerate(figure.axes):
        assert len(axis.lines) == 2
        assert [line.get_color() for line in axis.lines] == ["#0072B2", "#D62728"]
        assert ("initial men" if index % 3 == 1 else "initial women") in axis.get_ylabel()
        assert len(axis.lines[0].get_xdata()) == (801 if index < 3 else 8)
    with Image.open(png) as image:
        assert image.size == (4500, 2700)
        assert_allclose(image.info["dpi"], (300, 300), atol=.01)
    assert pdf.read_bytes().startswith(b"%PDF")
    assert b"/Subtype /Image" not in pdf.read_bytes()
    analysis.assert_originals_unchanged(saved)


# Rechaza carpetas existentes y evita cualquier llamada al integrador al ejecutar el análisis.
def test_execute_refuses_overwrite_without_simulating(tmp_path, saved):
    current = replace(saved, directory=tmp_path, hashes={})
    (tmp_path / "existing").mkdir()
    with patch.object(analysis, "load_saved_run", return_value=current), \
         patch.object(original, "simulate_pair", side_effect=AssertionError("No simular")), \
         patch.object(original, "simulate_ensemble", side_effect=AssertionError("No integrar")):
        with pytest.raises(FileExistsError):
            analysis.execute(output_name="existing")


# Comprueba nuevamente las huellas de trayectorias, ruido, parámetros y figuras previas.
def test_original_files_remain_unchanged(saved, integrals):
    analysis.assert_originals_unchanged(saved)
