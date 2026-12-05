
"""
    SBS - 22/10/2026 - 29/10/2026

    PARAMETRIZACIÓN DEL MODELO Tr4

    Adapta la parametrización centralizada de 2016–2040
    para su utilización en el modelo epidemiológico Tr4,
    sin crear una base de parámetros independiente.

    Componentes:
        Tr4Parameters: organiza los parámetros del modelo.
        Tr4ParameterSeries: almacena las series temporales.
        adapt_parameters(): adapta los datos centralizados.
        at_time(): selecciona los parámetros en un instante.

    Consideraciones:
        Reutiliza las tasas anuales centrales J_d, J_df y J_dm,
        incluyendo la mortalidad específica por CC en J_d,
        sin división adicional por población.

        Distingue las incidencias de los coeficientes de
        transmisión. Las betas pueden calcularse con las CI fijas
        de 2016 o suministrarse con procedencia explícita.
        k_f requiere un valor y procedencia explícitos.

    Origen:
        MATLAB: 10 - Trs/main1_modelos_Tr.m y mod_Tr4HPV.m.

    Integración:
        Proporciona los parámetros temporales utilizados
        por las ecuaciones del modelo Tr4.
"""

from dataclasses import dataclass                  # Define los contenedores de parámetros y series.
from copy import deepcopy                          # Copia los metadatos centrales sin compartir estructuras modificables.
import numpy as np                                 # Gestiona series, validaciones e interpolación temporal.
from hpv.utils.vaccination import VaccinationSchedule
from .initial_conditions import initial_conditions
from hpv.data import CalculatedDataset, Metadata   # Reutiliza los resultados centrales y sus estructuras de trazabilidad.

SOURCE = "Matlab/10 - Trs/mod_Tr4HPV.m"            # Procedencia de las ecuaciones; no carga este archivo.
MAIN_SOURCE = "Matlab/10 - Trs/main1_modelos_Tr.m" # Procedencia del calendario y de las convenciones originales.
VACCINATION_POPULATIONS = ("quinquenio_15_19", "poblacion_total")


# Selecciona el peso anual desde las entradas demográficas del mismo escenario central.
def vaccination_population_weights(general, population="quinquenio_15_19"):
    if not isinstance(population,str) or population not in VACCINATION_POPULATIONS:
        raise ValueError("vaccination_population must be quinquenio_15_19 or poblacion_total.")
    years=np.asarray(general.projections.years)
    if not np.array_equal(years,np.arange(2016,2041)):
        raise ValueError("Vaccination population requires the 2016-2040 calendar.")
    if population=="poblacion_total":
        return np.ones(25)
    inputs=getattr(general,"inputs",None)
    if inputs is None:
        raise ValueError("Quinquennial vaccination requires the central demographic inputs.")
    if not np.array_equal(inputs.configurations["demography_years"],years):
        raise ValueError("Vaccination demographic years must align with the parameter calendar.")
    populations=inputs.original_data["demography"]
    young,total=(np.array(populations[key],dtype=float,copy=True) for key in ("P15_19_f","Nf_datos"))
    if any(x.shape!=(25,) or not np.all(np.isfinite(x)) or np.any(x<=0) for x in (young,total)) or np.any(young>total):
        raise ValueError("Positive finite aligned populations with P15_19_f <= Nf_datos required.")
    return young/total

# Impide reasignar atributos; los arreglos y diccionarios internos siguen siendo mutables.
@dataclass(frozen=True)
# Organiza los parámetros instantáneos requeridos por las ecuaciones de Tr4.
class Tr4Parameters:
    """
    Entradas instantáneas: tasas en años^-1; A_f/A_m en cantidades normalizadas por año.

    J_* conserva las tasas centrales en años^-1, sin división adicional por N.
    r_I corresponde a pf.rL de MATLAB y r_L a pf.rH; eV es adimensional.
    None indica un valor pendiente, no cero. Las entradas explícitas de prueba no constituyen calibración.
    """
    A_f: float
    A_m: float
    J_d: float
    J_df: float
    J_dm: float
    PL: float
    PH: float
    PrC: float
    gamma_f: float
    gamma_m: float
    r_I: float
    r_L: float
    eV: float
    beta_f: float | None = None  # Coeficiente pendiente; no se sustituye por incidencia normalizada.
    beta_m: float | None = None  # Coeficiente masculino pendiente; no utiliza el ajuste de Tr0.
    k_f: float | None = None     # Tasa de vacunación femenina pendiente, en años^-1.

# Impide reasignar atributos; los arreglos y diccionarios internos siguen siendo mutables.
@dataclass(frozen=True)
# Almacena series centrales independientes, incidencias separadas y metadatos.
class Tr4ParameterSeries:
    """Copia independiente con años alineados; selección lineal o por valor previo, con extrapolación."""
    years: np.ndarray
    values: dict
    incidence_f: np.ndarray
    incidence_m: np.ndarray
    metadata: dict
    # Las series directas y congeladas mantienen explícitamente la convención histórica.
    vaccination_population: str = "poblacion_total"

    # Selecciona parámetros para 2016+t con interpolación y extrapolación originales.
    def at_time(self, t: float) -> Tr4Parameters:
        """Equivalente a interp1(...,2016+t,'linear'/'previous','extrap') de MATLAB."""
        # Exige un tiempo transcurrido escalar y finito, expresado en años.
        if not np.isscalar(t) or not np.isfinite(t):
            raise ValueError("t must be a finite elapsed time in years.")
        year = 2016.0 + float(t)  # Convierte tiempo transcurrido en año del calendario.
        # Selecciona un parámetro pendiente, constante o interpolado.
        def select(name):
            value = self.values[name]
            # Conserva los valores pendientes como None, sin sustituirlos por cero.
            if value is None:
                return None
            # Devuelve directamente los parámetros constantes.
            if np.ndim(value) == 0:
                return float(value)
            # Selecciona el valor anual previo de vacunación, extendiendo los extremos fuera del calendario.
            if name == "k_f":
                index = np.clip(np.searchsorted(self.years, year, side="right")-1,
                                0, len(self.years)-1)
                return float(value[index])
            index = int(np.clip(np.searchsorted(self.years, year)-1, 0, len(self.years)-2))  # Usa el tramo extremo para extrapolar linealmente fuera del calendario.
            x0, x1 = self.years[index:index+2]
            y0, y1 = value[index:index+2]
            return float(y0+(year-x0)*(y1-y0)/(x1-x0))  # Conserva la interpolación o extrapolación lineal original.
        return Tr4Parameters(**{name: select(name) for name in self.values})

# Conserva los vectores de beta de HPV y la referencia fija de 2016.
@dataclass(frozen=True)
class Tr4BetaSeries:
    years: np.ndarray
    beta_f: np.ndarray
    beta_m: np.ndarray
    metadata: dict


# Calcula las betas anuales de HPV con las CI centrales de Tr4 de 2016.
def calculate_beta_for_tr4(general: CalculatedDataset) -> Tr4BetaSeries:
    """Transforma incidencias centrales con una referencia fija; no calibra trayectorias."""
    years = np.array(general.projections.years, dtype=float, copy=True)
    if not np.array_equal(years, np.arange(2016, 2041)):
        raise ValueError("Tr4 beta calendar requires 2016-2040.")
    reference = initial_conditions(general)
    state = reference.state
    if reference.year != 2016 or state.shape != (8,) or not np.all(np.isfinite(state)) or np.any(state < 0):
        raise ValueError("Tr4 beta requires finite nonnegative reference states from 2016.")
    sf, vf, infected, low, high, cancer, sm, im = state
    nf, nm = float(np.sum(state[:6])), float(np.sum(state[6:]))
    totals = np.array([nf, nm, reference.N0F, reference.N0M])
    if not np.all(np.isfinite(totals)) or np.any(totals <= 0):
        raise ValueError("Tr4 beta reference populations must be finite and positive.")
    if not np.allclose(totals, 1.0, rtol=0, atol=1e-12):
        raise ValueError("Tr4 beta reference populations must be normalized to one.")
    selected = [general.at_year(int(y)) for y in years]
    efficacy = np.array([y.pV["eV"] for y in selected], dtype=float)
    if not np.all(np.isfinite(efficacy)) or np.any((efficacy < 0) | (efficacy > 1)) or not np.all(efficacy == efficacy[0]):
        raise ValueError("Tr4 beta requires fixed finite efficacy between zero and one.")
    df = (sf + (1-efficacy[0])*vf)*(im/nm)
    dm = sm*((infected+low+high)/nf)
    if not np.all(np.isfinite([df, dm])) or df <= 0 or dm <= 0:
        raise ValueError("Tr4 beta reference denominators must be finite and strictly positive.")
    incidence_f = np.array([y.pf["incidence_f"] for y in selected], dtype=float)
    incidence_m = np.array([y.pm["incidence_m"] for y in selected], dtype=float)
    if any(x.shape != (25,) or not np.all(np.isfinite(x)) or np.any(x < 0)
           for x in (incidence_f, incidence_m)):
        raise ValueError("Tr4 incidences must be finite nonnegative 25-year vectors.")
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        beta_f, beta_m = incidence_f/df, incidence_m/dm
    if not np.all(np.isfinite(beta_f)) or not np.all(np.isfinite(beta_m)):
        raise ValueError("Tr4 calculated beta vectors must be finite.")
    metadata = {
        "mode": "tr4_calculated", "units": "year^-1",
        "source": "hpv.data.CalculatedDataset.at_year: pf.incidence_f, pm.incidence_m; Tr4 CI 2016",
        "reference_year": reference.year, "reference_state": tuple(map(float, state)),
        "reference_source": reference.source, "reference_units": reference.units,
        "reference_totals": (nf, nm), "eV": float(efficacy[0]),
        "denominator_f": float(df), "denominator_m": float(dm),
        "formula_f": "incidence_f / ((Sf0+(1-eV)*Vf0)*Im0/Nm0)",
        "formula_m": "incidence_m / (Sm0*(If0+L0+H0)/Nf0)",
        "historical_years": (2016, 2023), "projected_years": (2024, 2040),
        "status": "provisional epidemiological CI; not validated trajectory calibration",
    }
    return Tr4BetaSeries(years, beta_f, beta_m, metadata)


# Adapta las tasas centrales y selecciona betas explícitas o calculadas para HPV.
def adapt_parameters(general: CalculatedDataset, *, beta_f=None, beta_m=None,
                     beta_source: str | None = None, k_f=None,
                     vaccination_source: str | None = None,
                     beta_mode: str = "explicit",
                     vaccination_schedule: VaccinationSchedule | None = None,
                     vaccination_population: str = "quinquenio_15_19") -> Tr4ParameterSeries:
    """
    Copia central de 2016–2040; beta y k externos requieren procedencia explícita.

    Un escalar proporcionado es constante; un vector debe contener un valor por año central.
    explicit conserva las llamadas existentes; tr4_calculated usa las CI fijas de 2016.
    vaccination_schedule aporta solo k_f, sin combinarse con k_f o su fuente explicitos.
    No aplica el ajuste de Tr0 ni impone vacunación predeterminada.
    k_f/schedule.k_f son tasas originales sin ponderar; el selector se aplica una sola vez aquí.
    """
    if beta_mode not in ("explicit", "tr4_calculated"):
        raise ValueError("beta_mode must be explicit or tr4_calculated.")
    calculated = None
    if beta_mode == "tr4_calculated":
        if beta_f is not None or beta_m is not None or beta_source is not None:
            raise ValueError("Calculated beta cannot be combined with explicit beta or beta_source.")
        calculated = calculate_beta_for_tr4(general)
        beta_f, beta_m = calculated.beta_f, calculated.beta_m
        beta_source = calculated.metadata["source"]
    years = np.array(general.projections.years, dtype=float, copy=True)  # Copia el calendario central histórico y proyectado.
    # Exige el calendario original completo de 2016 a 2040.
    if not np.array_equal(years, np.arange(2016, 2041)):
        raise ValueError("Tr4 MATLAB calendar requires 2016-2040.")
    population_weights=vaccination_population_weights(general,vaccination_population)
    if vaccination_schedule is not None:
        if k_f is not None or vaccination_source is not None:
            raise ValueError("vaccination_schedule cannot be combined with k_f or vaccination_source.")
        if not isinstance(vaccination_schedule, VaccinationSchedule):
            raise ValueError("vaccination_schedule must be a VaccinationSchedule.")
        if not np.array_equal(np.asarray(vaccination_schedule.years), years):
            raise ValueError("Tr4 vaccination schedule must align exactly with 2016-2040.")
        rates = np.asarray(vaccination_schedule.k_f, dtype=float)
        if rates.shape != years.shape or not np.all(np.isfinite(rates)) or np.any(rates < 0):
            raise ValueError("Tr4 vaccination k_f must be a finite nonnegative 25-year vector.")
        k_f = rates
        vaccination_source = "hpv.utils.vaccination_schedule; " + vaccination_schedule.scenario
    selected = [general.at_year(int(y)) for y in years]  # Selecciona resultados existentes, sin recalcular los módulos centrales.
    # Extrae una serie anual de los resultados centrales seleccionados.
    def series(group, key):
        return np.array([getattr(y, group)[key] for y in selected], dtype=float)
    # Recupera el parámetro solo si permanece constante durante todo el calendario.
    def fixed(group, key):
        values = series(group, key)
        # Comprueba la constancia temporal exigida por la formulación original.
        if not np.all(values == values[0]):
            raise ValueError(f"{group}.{key} must be fixed as in MATLAB.")
        return float(values[0])
    # Valida y copia valores externos junto con su procedencia explícita.
    def supplied(value, source, name):
        # Conserva los valores pendientes como None, sin sustituirlos por cero.
        if value is None:
            return None
        # Exige procedencia explícita para los parámetros proporcionados.
        if not source or not source.strip():
            raise ValueError(f"{name} requires explicit provenance.")
        x = np.array(value, dtype=float, copy=True)
        # Admite solo escalares finitos o vectores finitos alineados con los 25 años.
        if x.shape not in ((), years.shape) or not np.all(np.isfinite(x)):
            raise ValueError(f"{name} must be finite scalar or aligned 25-year vector.")
        return float(x) if x.ndim == 0 else x
    values = {
        "A_f": series("pf", "Af"), "A_m": series("pm", "Am"),
        "J_d": series("pf", "d"),    # Tasa central de egreso de CC; incluye muC una sola vez.
        "J_df": series("pf", "df"),  # Tasa central de egreso femenino sin CC.
        "J_dm": series("pm", "dm"),  # Tasa central de egreso masculino.
        **{n: series("pf", n) for n in ("PL", "PH", "PrC")},
        "gamma_f": fixed("pf", "gammaf"), "gamma_m": fixed("pm", "gammam"),
        "r_I": fixed("pf", "rL"), "r_L": fixed("pf", "rH"),                 # Conserva la correspondencia de nombres de regresión de lesiones de MATLAB.
        "eV": fixed("pV", "eV"),
        "beta_f": supplied(beta_f, beta_source, "beta_f"),
        "beta_m": supplied(beta_m, beta_source, "beta_m"),
        "k_f": supplied(k_f, vaccination_source, "k_f"),
    }
    original_k_f=deepcopy(values["k_f"])
    if original_k_f is not None:
        if np.any(np.asarray(original_k_f)<0):
            raise ValueError("k_f must be nonnegative.")
        # La opción histórica evita incluso una multiplicación por uno.
        if vaccination_population=="quinquenio_15_19":
            values["k_f"]=original_k_f*population_weights
    metadata = {"central": deepcopy(general.metadata),
                "calendar": Metadata("pV.t_dem", MAIN_SOURCE, "calendar year",
                                     tuple(map(int, years)), "configuration"),
                "compositions": {"J_d": "pf.d", "J_df": "pf.df", "J_dm": "pm.dm"},
                "names": {"r_I": "pf.rL", "r_L": "pf.rH"},
                "units": {name: ("dimensionless" if name == "eV" else
                           "normalized persons/year" if name in ("A_f", "A_m")
                           else "year^-1") for name in values}}
    # Registra la procedencia y el estado de beta y de la tasa de vacunación.
    for name, source in (("beta_f", beta_source), ("beta_m", beta_source),
                         ("k_f", vaccination_source)):
        metadata[name] = Metadata(name, source or "pending; absent from central model calibration",
                                  "year^-1", tuple(map(int, years)), "model_specific",
                                  "pending" if values[name] is None else "explicitly supplied; not validated calibration")
    if vaccination_schedule is not None:
        metadata["vaccination_schedule"] = {
            "scenario": vaccination_schedule.scenario,
            "years": tuple(map(int, years)),
            "coverage_f": np.array(vaccination_schedule.coverage_f, dtype=float, copy=True),
            "selected_coverage_f": vaccination_schedule.selected_coverage[0],
            "target_years": vaccination_schedule.target_years,
            "source": deepcopy(vaccination_schedule.metadata),
            "used_rates": "k_f only; Tr4 has no male vaccination compartment",
            "temporal_selection": "previous; endpoint values outside calendar",
        }
        metadata["k_f"] = Metadata("k_f", vaccination_source, "year^-1",
                                   tuple(map(int, years)), "scenario",
                                   "Shared schedule female rates; previous annual selection.")
    metadata["beta_mode"] = beta_mode
    metadata["vaccination_population"]={
        "selection":vaccination_population,"years":tuple(map(int,years)),
        "weights":population_weights.copy(),"original_k_f":original_k_f,
        "effective_k_f":deepcopy(values["k_f"]),"applied_once_in":"adapt_parameters",
        "formula":"k_f * P15_19_f / Nf_datos" if vaccination_population=="quinquenio_15_19" else "k_f (unchanged)",
        "population_source":"general.inputs.original_data.demography; CONAPO R443/R444",
        "SICAM_denominator_used":False,"efficacy_factor_applied":False,
        "limitation":"Aggregate susceptible age-composition approximation; not exclusive age tracking."}
    if calculated is not None:
        metadata["beta_calculation"] = deepcopy(calculated.metadata)
        for name in ("beta_f", "beta_m"):
            metadata[name] = Metadata(name, beta_source, "year^-1", tuple(map(int, years)),
                                      "model_specific", calculated.metadata["status"])
    return Tr4ParameterSeries(years, values, series("pf", "incidence_f"),
                              series("pm", "incidence_m"), metadata,vaccination_population)

# # END # #
