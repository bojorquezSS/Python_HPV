"""
    SBS - 22/10/2026 - 28/10/2026

    PARAMETRIZACIÓN DEL MODELO Tr0

    Adapta los parámetros epidemiológicos de 2022 provenientes
    de la base centralizada para su utilización en Tr0.

    Funciones:
        parameters_2022(): obtiene los parámetros correspondientes a 2022.
        adjust_beta_for_tr0(): ajusta beta según la política seleccionada.
        as_model_parameters(): organiza los parámetros para el modelo.

    Consideraciones:
        Distingue las tasas de incidencia de los coeficientes beta
        y permite seleccionar explícitamente la política de beta
        y el escenario de vacunación.

    Integración:
        Proporciona los parámetros utilizados por las ecuaciones
        y simulaciones del modelo Tr0.
"""
from dataclasses import dataclass                                   # Organiza los parámetros específicos de Tr0.
from enum import Enum                                               # Define las dos políticas explícitas de selección de beta.
from hpv.data import CalculatedDataset, Metadata, ModelParameters   # Reutiliza la base central y sus estructuras de trazabilidad.
from .initial_conditions import Tr0InitialConditions                # Proporciona los estados iniciales usados en el ajuste de beta.
from .vaccination import VaccinationScenario, vaccination_scenario  # Selecciona coberturas y tasas del escenario original.

SOURCE = "Matlab/2 - A2_267-Mex/B2 - Parametrización revisada/"  # Procedencia de los procedimientos; no carga archivos MATLAB.

# Distingue la reproducción MATLAB de la transformación beta específica de Tr0.
class BetaMode(str, Enum):
    MATLAB_REPRODUCTION = "matlab_reproduction"
    TR0_CALCULATED = "tr0_calculated"


# Identifica calibraciones sin ampliar los modos de cálculo anteriores ni sus iteraciones.
class CalibratedBetaMode(str, Enum):
    EA = "ea_calibrated"


BetaPolicy = BetaMode | CalibratedBetaMode


# Reconoce la procedencia beta sin calcular ni transformar coeficientes.
def resolve_beta_mode(mode: BetaPolicy | str) -> BetaPolicy:
    # Las calibraciones se cargan desde su fuente; parameters_2022 conserva sus dos modos.
    if mode == CalibratedBetaMode.EA.value:
        return CalibratedBetaMode.EA
    return BetaMode(mode)

# Impide reasignar atributos; el diccionario interno de metadatos sigue siendo mutable.
@dataclass(frozen=True)
# Almacena los parámetros centrales adaptados y las opciones específicas de Tr0.
class Tr0Parameters:
    eV: float  # Eficacia vacunal adimensional; las tasas conservan la convención anual original.
    beta_f: float
    beta_m: float
    incidence_f: float  # Incidencia femenina normalizada, separada del coeficiente beta seleccionado.
    incidence_m: float  # Incidencia masculina normalizada, separada del coeficiente beta seleccionado.
    gamma_f: float
    gamma_m: float
    bF: float
    bM: float
    dF: float
    dM: float
    prC: float
    dc: float
    sigma: float
    kF: float
    kM: float
    beta_mode: BetaPolicy
    scenario: VaccinationScenario
    metadata: dict[str, Metadata]

    # Exporta los valores al contenedor común con una copia independiente de los metadatos.
    def as_model_parameters(self) -> ModelParameters:
        from copy import deepcopy  # Evita compartir los metadatos modificables con el contenedor exportado.
        names = ("eV", "beta_f", "beta_m", "incidence_f", "incidence_m", "gamma_f",
                 "gamma_m", "bF", "bM", "dF", "dM", "prC", "dc", "sigma", "kF", "kM")
        return ModelParameters("Tr0", {name: getattr(self, name) for name in names},
                               deepcopy(self.metadata))

# Reproduce la transformación de incidencias a beta mediante las condiciones iniciales de Tr0.
def adjust_beta_for_tr0(incidence_f: float, incidence_m: float, *,
                        initial: Tr0InitialConditions) -> tuple[float, float]:
    """main_A2.m: incidence/[S0*(I0_other/N0_other)], sin términos de vacunados."""
    # Exige poblaciones iniciales positivas para calcular las proporciones infecciosas.
    if initial.N0F <= 0 or initial.N0M <= 0:
        raise ValueError("Initial denominator populations must be positive.")
    denominator_f = initial.S0F * (initial.I0M / initial.N0M)  # Susceptibles femeninos por proporción masculina con HPV.
    denominator_m = initial.S0M * (initial.I0F / initial.N0F)  # Susceptibles masculinos por proporción femenina con HPV.
    # Rechaza denominadores nulos o negativos sin regularizar la fórmula original.
    if denominator_f <= 0 or denominator_m <= 0:
        raise ValueError("Beta transformation requires positive initial denominators.")
    return incidence_f / denominator_f, incidence_m / denominator_m

# Selecciona los parámetros centrales de 2022 y añade la política beta, sigma y las tasas de vacunación.
def parameters_2022(general: CalculatedDataset, initial: Tr0InitialConditions, *,
                    beta_mode: BetaMode | str = BetaMode.MATLAB_REPRODUCTION,
                    case: int = 0, target_years: float = 1.0,
                    sigma: float = 0.3 / 1e3,
                    vaccination_population: str = "quinquenio_15_19",
                    coverage_source: str = "scenario",
                    vaccination_formulation: str = "weighted_coverage") -> Tr0Parameters:
    """
    No modifica las series de incidencia ni aplica automáticamente el ajuste de beta.

    Las tasas conservan la convención original de años^-1. La fuente denomina sigma
    factor estocástico anual, pero no especifica rigurosamente sus unidades brownianas.
    Los parámetros de 2022 permanecen constantes durante la simulación completa de 25 años.
    """
    import numpy as np  # Comprueba que sigma sea finito.
    mode = BetaMode(beta_mode)
    # Rechaza valores no finitos del factor estocástico.
    if not np.isfinite(sigma):
        raise ValueError("sigma must be finite.")
    year = general.at_year(2022)  # Selecciona valores existentes; no recalcula ni duplica la parametrización.
    # Relaciona los nombres de Tr0 con los campos centrales; prC describe la progresión a CC.
    mapping = {"eV": ("pV", "eV"), "gamma_f": ("pf", "gammaf"),
               "gamma_m": ("pm", "gammam"), "bF": ("pf", "Af"),
               "bM": ("pm", "Am"), "dF": ("pf", "df"), "dM": ("pm", "dm"),
               "prC": ("pf", "PrC"), "dc": ("pf", "d"),
               "incidence_f": ("pf", "incidence_f"), "incidence_m": ("pm", "incidence_m")}
    values = {name: float(getattr(year, group)[key]) for name, (group, key) in mapping.items()}
    metadata = {name: year.metadata[f"{group}.{key}"] for name, (group, key) in mapping.items()}
    bf, bm = values["incidence_f"], values["incidence_m"]  # Reproduce el uso original de incidencias como beta solo bajo esta política.
    # Aplica la transformación únicamente cuando se solicita la variante calculada de Tr0.
    if mode is BetaMode.TR0_CALCULATED:
        bf, bm = adjust_beta_for_tr0(bf, bm, initial=initial)
    scenario = vaccination_scenario(case, target_years, general=general,
                                    vaccination_population=vaccination_population,
                                    coverage_source=coverage_source,
                                    vaccination_formulation=vaccination_formulation)
    # Registra por sexo la procedencia y la política empleada para beta.
    for sex in ("f", "m"):
        metadata["beta_" + sex] = Metadata(
            "param.beta_" + sex, SOURCE + "main_A2.m", "year^-1", (2022,),
            "model_specific",
            "Incidence used as beta for MATLAB reproduction." if mode is BetaMode.MATLAB_REPRODUCTION
            else "incidence / (S0 * I0_other/N0_other); initial conditions supplied explicitly.")
    metadata["sigma"] = Metadata("param.sigma", SOURCE + "BD_Mx2022_Rev.m",
                                 "original stochastic factor; Brownian units unspecified", (2022,), "model_specific")
    # Documenta la fórmula común de conversión de coberturas a tasas anuales.
    for name in ("kF", "kM"):
        metadata[name] = Metadata("param." + name, SOURCE + "F_Cobertura_a_Tasa.m",
                                  "year^-1", (2022,), "model_specific", "-log(1-coverage)/T")
    metadata["kF"] = Metadata(
        "param.kF", scenario.female_source + "; CONAPO R443/R444; hpv.utils.vaccination",
        "year^-1", (2022,), "model_specific",
        f"{scenario.coverage_source}; {scenario.vaccination_population}; {vaccination_formulation}; "+
        ("kF=(-log(1-coverage_f)/T)*w; effective_coverage_f=1-(1-coverage_f)**w; "
         if vaccination_formulation == "weighted_rate" else
         "effective_coverage_f=coverage_f*w; kF=-log(1-effective_coverage_f)/T; no subsequent weight; ")+
        f"w={scenario.population_weight}; no efficacy or SICAM population factor; frozen at 2022")
    return Tr0Parameters(**values, beta_f=bf, beta_m=bm, sigma=float(sigma),
                         kF=scenario.kF, kM=scenario.kM, beta_mode=mode,
                         scenario=scenario, metadata=metadata)

# # END # #


def annual_vaccination_parameters(general, years, *, schedule=None,
                                  vaccination_formulation="weighted_coverage",
                                  quinquennia=("15_19",), coverage_by_group=None):
    """Annual vaccination forcing for Tr0 temporal experiments."""
    from hpv.utils.vaccination import annual_vaccination_nodes, demographic_inputs_from_general
    return annual_vaccination_nodes(years, schedule=schedule,
        demographic_inputs=demographic_inputs_from_general(general),
        vaccination_formulation=vaccination_formulation,
        quinquennia=quinquennia, coverage_by_group=coverage_by_group)
