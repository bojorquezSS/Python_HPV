
"""
    SBS - 22/10/2026 - 29/10/2026

    PARAMETRIZACIÃ“N DEL MODELO Tr4

    Adapta la parametrizaciÃ³n centralizada de 2016â€“2040
    para su utilizaciÃ³n en el modelo epidemiolÃ³gico Tr4,
    sin crear una base de parÃ¡metros independiente.

    Componentes:
        Tr4Parameters: organiza los parÃ¡metros del modelo.
        Tr4ParameterSeries: almacena las series temporales.
        adapt_parameters(): adapta los datos centralizados.
        at_time(): selecciona los parÃ¡metros en un instante.

    Consideraciones:
        Reutiliza las tasas anuales centrales J_d, J_df y J_dm,
        incluyendo la mortalidad especÃ­fica por CC en J_d,
        sin divisiÃ³n adicional por poblaciÃ³n.

        Distingue las incidencias de los coeficientes de
        transmisiÃ³n. Las betas pueden calcularse con las CI fijas
        de 2016 o suministrarse con procedencia explÃ­cita.
        k_f requiere un valor y procedencia explÃ­citos.

    Origen:
        MATLAB: 10 - Trs/main1_modelos_Tr.m y mod_Tr4HPV.m.

    IntegraciÃ³n:
        Proporciona los parÃ¡metros temporales utilizados
        por las ecuaciones del modelo Tr4.
"""

from dataclasses import dataclass                  # Define los contenedores de parÃ¡metros y series.
from copy import deepcopy                          # Copia los metadatos centrales sin compartir estructuras modificables.
import numpy as np                                 # Gestiona series, validaciones e interpolaciÃ³n temporal.
from hpv.utils.vaccination import VaccinationSchedule
from hpv.utils.vaccination import (VACCINATION_FORMULATIONS, annual_vaccination_nodes,
                                   vaccination_population_weights)
from .initial_conditions import initial_conditions
from hpv.data import CalculatedDataset, Metadata   # Reutiliza los resultados centrales y sus estructuras de trazabilidad.

SOURCE = "Matlab/10 - Trs/mod_Tr4HPV.m"            # Procedencia de las ecuaciones; no carga este archivo.
MAIN_SOURCE = "Matlab/10 - Trs/main1_modelos_Tr.m" # Procedencia del calendario y de las convenciones originales.
VACCINATION_POPULATIONS = ("quinquenio_15_19", "poblacion_total")


# Selecciona el peso anual desde las entradas demogrÃ¡ficas del mismo escenario central.
# Impide reasignar atributos; los arreglos y diccionarios internos siguen siendo mutables.
@dataclass(frozen=True)
# Organiza los parÃ¡metros instantÃ¡neos requeridos por las ecuaciones de Tr4.
class Tr4Parameters:
    """
    Entradas instantÃ¡neas: tasas en aÃ±os^-1; A_f/A_m en cantidades normalizadas por aÃ±o.

    J_* conserva las tasas centrales en aÃ±os^-1, sin divisiÃ³n adicional por N.
    r_I corresponde a pf.rL de MATLAB y r_L a pf.rH; eV es adimensional.
    None indica un valor pendiente, no cero. Las entradas explÃ­citas de prueba no constituyen calibraciÃ³n.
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
    k_f: float | None = None     # Tasa de vacunaciÃ³n femenina pendiente, en aÃ±os^-1.

# Impide reasignar atributos; los arreglos y diccionarios internos siguen siendo mutables.
@dataclass(frozen=True)
# Almacena series centrales independientes, incidencias separadas y metadatos.
class Tr4ParameterSeries:
    """Copia independiente con aÃ±os alineados; selecciÃ³n lineal o por valor previo, con extrapolaciÃ³n."""
    years: np.ndarray
    values: dict
    incidence_f: np.ndarray
    incidence_m: np.ndarray
    metadata: dict
    # Las series directas y congeladas mantienen explÃ­citamente la convenciÃ³n histÃ³rica.
    vaccination_population: str = "poblacion_total"
    vaccination_formulation: str = "weighted_rate"

    # Selecciona parÃ¡metros para 2016+t con interpolaciÃ³n y extrapolaciÃ³n originales.
    def at_time(self, t: float) -> Tr4Parameters:
        """Equivalente a interp1(...,2016+t,'linear'/'previous','extrap') de MATLAB."""
        # Exige un tiempo transcurrido escalar y finito, expresado en aÃ±os.
        if not np.isscalar(t) or not np.isfinite(t):
            raise ValueError("t must be a finite elapsed time in years.")
        year = 2016.0 + float(t)  # Convierte tiempo transcurrido en aÃ±o del calendario.
        # Selecciona un parÃ¡metro pendiente, constante o interpolado.
        def select(name):
            value = self.values[name]
            # Conserva los valores pendientes como None, sin sustituirlos por cero.
            if value is None:
                return None
            # Devuelve directamente los parÃ¡metros constantes.
            if np.ndim(value) == 0:
                return float(value)
            # Selecciona el valor anual previo de vacunaciÃ³n, extendiendo los extremos fuera del calendario.
            if name == "k_f":
                index = np.clip(np.searchsorted(self.years, year, side="right")-1,
                                0, len(self.years)-1)
                return float(value[index])
            index = int(np.clip(np.searchsorted(self.years, year)-1, 0, len(self.years)-2))  # Usa el tramo extremo para extrapolar linealmente fuera del calendario.
            x0, x1 = self.years[index:index+2]
            y0, y1 = value[index:index+2]
            return float(y0+(year-x0)*(y1-y0)/(x1-x0))  # Conserva la interpolaciÃ³n o extrapolaciÃ³n lineal original.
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


# Adapta las tasas centrales y selecciona betas explÃ­citas o calculadas para HPV.
def adapt_parameters(general: CalculatedDataset, *, beta_f=None, beta_m=None,
                     beta_source: str | None = None, k_f=None,
                     vaccination_source: str | None = None,
                     beta_mode: str = "explicit",
                     vaccination_schedule: VaccinationSchedule | None = None,
                     vaccination_population: str = "quinquenio_15_19",
                     vaccination_formulation: str = "weighted_coverage",
                     quinquennia=("15_19",), coverage_by_group=None) -> Tr4ParameterSeries:
    """
    Copia central de 2016â€“2040; beta y k externos requieren procedencia explÃ­cita.

    Un escalar proporcionado es constante; un vector debe contener un valor por aÃ±o central.
    explicit conserva las llamadas existentes; tr4_calculated usa las CI fijas de 2016.
    vaccination_schedule aporta solo k_f, sin combinarse con k_f o su fuente explicitos.
    No aplica el ajuste de Tr0 ni impone vacunaciÃ³n predeterminada.
    k_f/schedule.k_f son tasas originales sin ponderar; el selector se aplica una sola vez aquÃ­.
    weighted_coverage requiere el calendario con coberturas originales y convierte
    coverage_f*population_weight a tasa, sin volver a multiplicar por el peso.
    """
    if beta_mode not in ("explicit", "tr4_calculated"):
        raise ValueError("beta_mode must be explicit or tr4_calculated.")
    if vaccination_formulation not in VACCINATION_FORMULATIONS:
        raise ValueError("Invalid vaccination_formulation.")
    if (vaccination_formulation == "weighted_coverage" and vaccination_schedule is None
            and k_f is not None and np.any(np.asarray(k_f) != 0)):
        raise ValueError("weighted_coverage requires vaccination_schedule with original coverages.")
    calculated = None
    if beta_mode == "tr4_calculated":
        if beta_f is not None or beta_m is not None or beta_source is not None:
            raise ValueError("Calculated beta cannot be combined with explicit beta or beta_source.")
        calculated = calculate_beta_for_tr4(general)
        beta_f, beta_m = calculated.beta_f, calculated.beta_m
        beta_source = calculated.metadata["source"]
    years = np.array(general.projections.years, dtype=float, copy=True)  # Copia el calendario central histÃ³rico y proyectado.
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
    selected = [general.at_year(int(y)) for y in years]  # Selecciona resultados existentes, sin recalcular los mÃ³dulos centrales.
    # Extrae una serie anual de los resultados centrales seleccionados.
    def series(group, key):
        return np.array([getattr(y, group)[key] for y in selected], dtype=float)
    # Recupera el parÃ¡metro solo si permanece constante durante todo el calendario.
    def fixed(group, key):
        values = series(group, key)
        # Comprueba la constancia temporal exigida por la formulaciÃ³n original.
        if not np.all(values == values[0]):
            raise ValueError(f"{group}.{key} must be fixed as in MATLAB.")
        return float(values[0])
    # Valida y copia valores externos junto con su procedencia explÃ­cita.
    def supplied(value, source, name):
        # Conserva los valores pendientes como None, sin sustituirlos por cero.
        if value is None:
            return None
        # Exige procedencia explÃ­cita para los parÃ¡metros proporcionados.
        if not source or not source.strip():
            raise ValueError(f"{name} requires explicit provenance.")
        x = np.array(value, dtype=float, copy=True)
        # Admite solo escalares finitos o vectores finitos alineados con los 25 aÃ±os.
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
        "r_I": fixed("pf", "rL"), "r_L": fixed("pf", "rH"),                 # Conserva la correspondencia de nombres de regresiÃ³n de lesiones de MATLAB.
        "eV": fixed("pV", "eV"),
        "beta_f": supplied(beta_f, beta_source, "beta_f"),
        "beta_m": supplied(beta_m, beta_source, "beta_m"),
        "k_f": supplied(k_f, vaccination_source, "k_f"),
    }
    original_k_f=deepcopy(values["k_f"])
    if original_k_f is not None:
        if np.any(np.asarray(original_k_f)<0):
            raise ValueError("k_f must be nonnegative.")
        # La opciÃ³n histÃ³rica evita incluso una multiplicaciÃ³n por uno.
        if vaccination_schedule is not None:
            from types import SimpleNamespace
            source_inputs = getattr(general, "inputs", None)
            demo = None if source_inputs is None else SimpleNamespace(
                years=source_inputs.configurations["demography_years"],
                pob=source_inputs.original_data["demography"])
            nodes = annual_vaccination_nodes(years.astype(int), schedule=vaccination_schedule,
                demographic_inputs=demo, vaccination_population=vaccination_population,
                vaccination_formulation=vaccination_formulation,
                quinquennia=quinquennia, coverage_by_group=coverage_by_group)
            values["k_f"] = nodes["k_f"]
        elif vaccination_population=="quinquenio_15_19":
            values["k_f"]=original_k_f*population_weights
    metadata = {"central": deepcopy(general.metadata),
                "calendar": Metadata("pV.t_dem", MAIN_SOURCE, "calendar year",
                                     tuple(map(int, years)), "configuration"),
                "compositions": {"J_d": "pf.d", "J_df": "pf.df", "J_dm": "pm.dm"},
                "names": {"r_I": "pf.rL", "r_L": "pf.rH"},
                "units": {name: ("dimensionless" if name == "eV" else
                           "normalized persons/year" if name in ("A_f", "A_m")
                           else "year^-1") for name in values}}
    # Registra la procedencia y el estado de beta y de la tasa de vacunaciÃ³n.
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
    metadata["quinquennia"] = tuple(quinquennia)
    metadata["vaccination_formulation"] = vaccination_formulation
    if vaccination_formulation == "weighted_coverage" and vaccination_schedule is not None:
        metadata["vaccination_population"]["formula"] = (
            "-ln(1-coverage_f*P15_19_f/Nf_datos)/T; no subsequent weight"
            if vaccination_population == "quinquenio_15_19" else "-ln(1-coverage_f)/T; total population")
        if tuple(quinquennia) != ("15_19",) or coverage_by_group is not None:
            metadata["vaccination_population"]["formula"] = "-ln(1-sum_j(w_j*c_j))/T; no subsequent weight"
        metadata["vaccination_population"]["effective_coverage_f"] = nodes["effective_coverage_f"].copy()
        metadata["vaccination_population"]["target_years"] = vaccination_schedule.target_years
    if calculated is not None:
        metadata["beta_calculation"] = deepcopy(calculated.metadata)
        for name in ("beta_f", "beta_m"):
            metadata[name] = Metadata(name, beta_source, "year^-1", tuple(map(int, years)),
                                      "model_specific", calculated.metadata["status"])
    return Tr4ParameterSeries(years, values, series("pf", "incidence_f"),
                              series("pm", "incidence_m"), metadata,vaccination_population,vaccination_formulation)

# # END # #
