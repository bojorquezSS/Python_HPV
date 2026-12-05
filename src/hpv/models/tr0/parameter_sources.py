"""Fuente calibrada eA de Tr0; archivos de entrada abiertos únicamente para lectura.

Las tres tasas son constantes por bloque en 2016–2023 y conservan el último
bloque en 2024–2040. La aplicación de tasas no modifica los demás parámetros.
La vacunación archivada solo está definida para los años históricos.
"""

from copy import deepcopy
import csv
from dataclasses import dataclass, fields, replace
import hashlib
import io
import json
from math import isclose, isfinite, log1p
from numbers import Integral
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

from hpv.data.schema import Metadata
from .initial_conditions import Tr0InitialConditions
from .parameters import CalibratedBetaMode, Tr0Parameters

EA_RUN_DIRECTORY = Path(__file__).resolve().parents[4] / "results/Tr0/calibracion/Tr0_eA/run_20261113_163241"
EA_VERSION = "Tr0_four_temporal_blocks_12_coordinates_v1"
_FILES = ("experiment.json", "block_parameters.csv", "parameters.csv",
          "initial_conditions.json", "vaccination_history.csv")
_PERIODS = ((2016, 2018), (2019, 2019), (2020, 2021), (2022, 2023))
_FIXED = ("bF", "bM", "dF", "dM", "dc", "gamma_f", "gamma_m", "eV", "sigma", "kM")


# Comprueba el dominio anual permitido sin extrapolar fuera de 2016–2040.
def _year(year):
    # Excluye tiempos fraccionarios y booleanos del selector de años calendario.
    if isinstance(year, bool) or not isinstance(year, Integral) or not 2016 <= year <= 2040:
        raise ValueError("year debe ser un año entero entre 2016 y 2040.")
    return int(year)


# Lee un escalar del archivo sin redondear sus cifras ni cambiar su unidad.
def _number(value, name, *, positive=False):
    number = float(value)
    # Rechaza entradas no finitas o fuera del dominio declarado de la fuente.
    if not isfinite(number) or number < 0 or (positive and number == 0):
        raise ValueError(f"Valor inválido de eA: {name}.")
    return number


# Recupera filas CSV desde el contenido leído, sin volver a abrir ni escribir archivos.
def _rows(content):
    return list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))


@dataclass(frozen=True)
class EABlock:
    block: int
    start_year: int
    end_year: int
    beta_f: float
    beta_m: float
    prC: float


@dataclass(frozen=True)
class EAVaccination:
    year: int
    coverage_f: float
    population_weight: float
    effective_coverage_f: float
    kF: float
    kM: float


@dataclass(frozen=True)
class EAParameterSource:
    run_directory: Path
    blocks: tuple[EABlock, ...]
    fixed_parameters: Mapping[str, float]
    initial_conditions: Tr0InitialConditions
    vaccination: Mapping[int, EAVaccination]
    file_hashes: Mapping[str, str]
    demography_mode: str
    methodology_version: str
    name: str = "eA"

    # Selecciona un bloque histórico y conserva el último desde 2024.
    def block_at_year(self, year: int) -> EABlock:
        year = _year(year)
        historical_year = min(year, self.blocks[-1].end_year)  # 2024–2040 usa exactamente el bloque que contiene 2023.
        # Busca el intervalo cerrado del año histórico, sin interpolar entre bloques.
        for block in self.blocks:
            if block.start_year <= historical_year <= block.end_year:
                return block
        raise ValueError("El año no está cubierto por los bloques de eA.")

    # Devuelve las tres tasas calibradas sin recalcularlas desde multiplicadores o incidencias.
    def rates_at_year(self, year: int) -> dict[str, float]:
        block = self.block_at_year(year)
        return {"beta_f": block.beta_f, "beta_m": block.beta_m, "prC": block.prC}

    # Aplica únicamente las tres tasas y su procedencia a una parametrización escalar existente.
    def parameters_at_year(self, year: int, base_parameters: Tr0Parameters) -> Tr0Parameters:
        year = _year(year)
        # Conserva el contrato del modelo y evita adaptar silenciosamente otros contenedores.
        if not isinstance(base_parameters, Tr0Parameters):
            raise TypeError("base_parameters debe ser Tr0Parameters.")
        block = self.block_at_year(year)
        rates = self.rates_at_year(year)
        metadata = deepcopy(base_parameters.metadata)
        continuation = "Continuación constante del último bloque desde 2024." if year > 2023 else "Bloque histórico calibrado."
        classification = "constant_continuation" if year > 2023 else "calibrated"
        # Sustituye solo la procedencia de los coeficientes que efectivamente cambia.
        for name in rates:
            metadata[name] = Metadata(
                name, str(self.run_directory / "block_parameters.csv"), "year^-1", (year,),
                classification, f"Tr0_eA; {self.methodology_version}; bloque {block.block}, "
                f"{block.start_year}–{block.end_year}; aplicación en {year}. {continuation}",
                references=f"sha256={self.file_hashes['block_parameters.csv']}",
            )
        return replace(base_parameters, **rates, beta_mode=CalibratedBetaMode.EA, metadata=metadata)


# Carga y contrasta los cinco archivos de la referencia eA sin ejecutar la calibración.
def load_ea_source(run_directory: str | Path = EA_RUN_DIRECTORY) -> EAParameterSource:
    directory = Path(run_directory).resolve()
    # Lee una única copia de cada archivo y conserva su huella de procedencia.
    content = {name: (directory / name).read_bytes() for name in _FILES}
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in content.items()}
    experiment = json.loads(content["experiment.json"].decode("utf-8-sig"))
    # Excluye versiones anteriores de eA con objetivos o periodos distintos.
    if experiment["experiment"] != "Tr0_eA" or experiment["methodology_version"] != EA_VERSION:
        raise ValueError("Se requiere la referencia eA de cuatro bloques seleccionada.")
    if experiment["start"][:10] != "2016-01-01" or experiment["end"][:10] != "2024-01-01":
        raise ValueError("El periodo archivado de eA no es 2016–2023.")
    if experiment["demography_mode"] != "constant_population_differentiated" or experiment["config"]["vaccination_formulation"] != "weighted_coverage":
        raise ValueError("Las políticas archivadas de eA no corresponden a la referencia seleccionada.")
    blocks = []
    # Recupera los valores directos de los cuatro bloques, no sus inicializaciones.
    for row in _rows(content["block_parameters.csv"]):
        blocks.append(EABlock(int(row["block"]), int(row["start_year"]), int(row["end_year_inclusive"]),
            *(_number(row[name], name, positive=True) for name in ("beta_f", "beta_m", "prC"))))
    # Comprueba cobertura y orden exactos para impedir saltos o solapamientos.
    if tuple((b.start_year, b.end_year) for b in blocks) != _PERIODS or tuple(b.block for b in blocks) != (1, 2, 3, 4):
        raise ValueError("Los bloques de eA no cubren los periodos históricos esperados.")
    archived_periods = tuple((b["start_year"], b["end_year_exclusive"] - 1) for b in experiment["structure"]["blocks"])
    if archived_periods != _PERIODS:
        raise ValueError("El calendario CSV no coincide con experiment.json.")
    adjusted = {}
    # Lee exclusivamente la columna ajustada, preservando la distinción con el punto inicial.
    for row in _rows(content["parameters.csv"]):
        if row["parameter"] in adjusted:
            raise ValueError("Hay parámetros duplicados en parameters.csv.")
        adjusted[row["parameter"]] = _number(row["adjusted"], row["parameter"], positive=True)
    expected_names = {"If0", "Im0", "Cf0", "beta_f1", "beta_m1", "a2", "a3", "a4", "prC1", "b2", "b3", "b4"}
    if set(adjusted) != expected_names:
        raise ValueError("No se encontraron las doce coordenadas ajustadas de eA.")
    # Contrasta las dos representaciones archivadas sin reemplazar los valores del CSV de bloques.
    for block in blocks:
        a = 1.0 if block.block == 1 else adjusted[f"a{block.block}"]
        b = 1.0 if block.block == 1 else adjusted[f"b{block.block}"]
        expected = (adjusted["beta_f1"] * a, adjusted["beta_m1"] * a, adjusted["prC1"] * b)
        if not all(isclose(actual, target, rel_tol=2e-14, abs_tol=0) for actual, target in zip((block.beta_f, block.beta_m, block.prC), expected)):
            raise ValueError("Las tasas de los bloques no coinciden con los parámetros ajustados.")
    fixed = {name: _number(experiment["fixed_parameters"][name], name) for name in _FIXED}
    if fixed["dF"] <= 0 or fixed["dM"] <= 0 or fixed["dc"] <= 0 or fixed["eV"] > 1 or fixed["kM"] != 0:
        raise ValueError("Los parámetros fijos de eA están fuera del dominio esperado.")
    initial_data = json.loads(content["initial_conditions.json"].decode("utf-8-sig"))
    initial = Tr0InitialConditions(**{field.name: _number(initial_data[field.name], field.name)
                                    for field in fields(Tr0InitialConditions)})
    # Conserva las CI ajustadas y comprueba los balances sin renormalizarlas.
    if any(getattr(initial, name) != adjusted[key] for name, key in (("I0F", "If0"), ("I0M", "Im0"), ("C0F", "Cf0"))):
        raise ValueError("Las CI no coinciden con parameters.csv.")
    if not isclose(sum(initial.state[:5]), initial.N0F, abs_tol=1e-12) or not isclose(sum(initial.state[5:]), initial.N0M, abs_tol=1e-12):
        raise ValueError("Las CI archivadas no conservan sus totales poblacionales.")
    vaccination = {}
    # Lee las tasas efectivas anuales; la cobertura se utiliza solo para verificar su interpretación.
    for row in _rows(content["vaccination_history.csv"]):
        year = int(row["year"])
        if year in vaccination:
            raise ValueError("Hay años de vacunación duplicados.")
        item = EAVaccination(year, *(_number(row[name], name) for name in
            ("coverage_f", "population_weight", "effective_coverage_f", "kF", "kM")))
        if not 0 <= item.coverage_f < 1 or not 0 <= item.population_weight <= 1 or not 0 <= item.effective_coverage_f < 1:
            raise ValueError("Las coberturas archivadas no son proporciones admisibles.")
        if not isclose(item.effective_coverage_f, item.coverage_f * item.population_weight, rel_tol=1e-14, abs_tol=1e-15):
            raise ValueError("La cobertura efectiva no corresponde a weighted_coverage.")
        if not isclose(item.kF, -log1p(-item.effective_coverage_f), rel_tol=1e-13, abs_tol=1e-15) or item.kM != fixed["kM"]:
            raise ValueError("Las tasas archivadas no corresponden a la cobertura anual de eA.")
        vaccination[year] = item
    if tuple(sorted(vaccination)) != tuple(range(2016, 2024)):
        raise ValueError("La vacunación histórica debe cubrir exactamente 2016–2023.")
    return EAParameterSource(directory, tuple(blocks), MappingProxyType(fixed), initial,
        MappingProxyType(vaccination), MappingProxyType(hashes), experiment["demography_mode"], EA_VERSION)
