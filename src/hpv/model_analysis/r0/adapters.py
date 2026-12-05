"""Instantáneas escalares de eA; el año evaluado no es el año de todas sus fuentes."""

from copy import deepcopy
from dataclasses import dataclass, replace
from math import log1p

from hpv.data.schema import Metadata
from hpv.models.tr0.parameter_sources import EAParameterSource, load_ea_source
from hpv.models.tr0.parameters import Tr0Parameters


@dataclass(frozen=True)
class Tr0ParameterSnapshot:
    evaluation_year: int
    parameters: Tr0Parameters
    source: EAParameterSource
    uses_experiment_settings: bool = False
    fixed_reference_year: int | None = None
    demography_mode: str | None = None


# Construye una instantánea cambiando solo las tres tasas y su procedencia.
def tr0_ea_snapshot(year: int, base_parameters: Tr0Parameters, *,
                    source: EAParameterSource | None = None) -> Tr0ParameterSnapshot:
    """La vacunación y los demás parámetros mantienen la política del objeto recibido."""
    source = load_ea_source() if source is None else source
    parameters = source.parameters_at_year(year, base_parameters)
    return Tr0ParameterSnapshot(int(year), parameters, source)


# Recupera expresamente las constantes y la vacunación histórica del experimento eA.
def ea_experiment_snapshot(year: int, base_parameters: Tr0Parameters, *,
                           source: EAParameterSource | None = None) -> Tr0ParameterSnapshot:
    """Solo 2016–2023: no inventa una política de vacunación posterior al archivo.

    Las incidencias del contenedor base se conservan como información auxiliar;
    no se usan para obtener las tasas calibradas. Las constantes de eA tienen
    referencia base 2022, independiente del año de evaluación de la instantánea.
    """
    source = load_ea_source() if source is None else source
    parameters = source.parameters_at_year(year, base_parameters)
    # Exige una política explícita fuera de los años con vacunación archivada.
    if year not in source.vaccination:
        raise ValueError("eA no define vacunación para 2024–2040; use tr0_ea_snapshot con una política explícita.")
    vaccination = source.vaccination[year]
    metadata = deepcopy(parameters.metadata)
    # Recupera los valores fijos del archivo, no una nueva parametrización central.
    for name in source.fixed_parameters:
        original = metadata.get(name)
        units = original.units if original is not None else ("1" if name == "eV" else "year^-1")
        metadata[name] = Metadata(name, str(source.run_directory / "experiment.json"), units,
            (2022,), "fixed_experiment_parameter", "Constante archivada de eA; referencia base 2022, no recalculada para el año evaluado.",
            references=f"sha256={source.file_hashes['experiment.json']}")
    # Identifica el año de aplicación de las tasas vacunales sin volver a ponderarlas.
    for name in ("kF", "kM"):
        metadata[name] = Metadata(name, str(source.run_directory / "vaccination_history.csv"),
            "year^-1", (int(year),), "historical_vaccination",
            "Tasa efectiva archivada; weighted_coverage; sin ponderación adicional.",
            references=f"sha256={source.file_hashes['vaccination_history.csv']}")
    scenario = replace(parameters.scenario, case=1, reference_year=int(year),
        coverage_f=vaccination.coverage_f, coverage_m=0.0,
        kF=vaccination.kF, kM=vaccination.kM, target_years=1.0,
        vaccination_population="quinquenio_15_19", coverage_source="eA_saved_history",
        population_weight=vaccination.population_weight,
        effective_coverage_f=vaccination.effective_coverage_f,
        original_kF=-log1p(-vaccination.coverage_f),
        female_source=str(source.run_directory / "vaccination_history.csv"),
        vaccination_formulation="weighted_coverage")
    parameters = replace(parameters, **source.fixed_parameters,
        kF=vaccination.kF, scenario=scenario, metadata=metadata)
    return Tr0ParameterSnapshot(int(year), parameters, source, True, 2022, source.demography_mode)
