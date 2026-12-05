
"""
    SBS - 22/10/2026 - 29/10/2026

    PARAMETRIZACIÃ“N DEL MODELO Tr8

    Adapta la parametrizaciÃ³n centralizada para el modelo Tr8,
    incorporando la vacunaciÃ³n de ambos sexos y la pÃ©rdida
    de protecciÃ³n, sin crear una base independiente.

    Componentes:
        Tr8Parameters: organiza los parÃ¡metros del modelo.
        Tr8ParameterSeries: almacena las series temporales.
        adapt_parameters(): adapta los datos centralizados.
        at_time(): selecciona los parÃ¡metros en un instante.
        OmegaSelection: define los criterios de selecciÃ³n de omega.
        select_omega(): obtiene la tasa anual de pÃ©rdida de protecciÃ³n.

    Consideraciones:
        Utiliza tasas centrales directas J_d, J_df y J_dm,
        con muC una sola vez y sin division por poblaciones.

        Omega requiere grupo, umbral, variante y procedencia
        explÃ­citos. Una misma omega y eficacia eV se aplican
        a ambos sexos, distinguiendo omega del coeficiente K.

        Las betas son explicitas o calculadas con referencia fija de 2016.
        Las tasas vacunales son explicitas o proceden del escenario compartido.

    Origen:
        MATLAB: 10 - Trs/main1_modelos_Tr.m y mod_Tr8HPV.m.

    IntegraciÃ³n:
        Proporciona los parÃ¡metros temporales y las tasas
        necesarias para las ecuaciones del modelo Tr8.
"""

from dataclasses import dataclass                 # Define los contenedores de parÃ¡metros y selecciÃ³n.
from copy import deepcopy                         # Copia los metadatos centrales sin compartir estructuras modificables.
import numpy as np                                # Gestiona series, validaciones y selecciÃ³n temporal.
from hpv.data import CalculatedDataset, Metadata  # Reutiliza los resultados centrales y su trazabilidad.
from hpv.utils.vaccination import (VaccinationSchedule, annual_vaccination_nodes,
    demographic_inputs_from_general, VACCINATION_FORMULATIONS)
from .initial_conditions import initial_conditions, MaleInitialPolicy
from hpv.parameters.waning import GROUPS          # Reutiliza los ocho grupos experimentales sin duplicarlos.

SOURCE = "Matlab/10 - Trs/mod_Tr8HPV.m"             # Procedencia de las ecuaciones; no carga este archivo.
MAIN_SOURCE = "Matlab/10 - Trs/main1_modelos_Tr.m"  # Procedencia del calendario y de las convenciones originales.

# Impide reasignar atributos; los arreglos y diccionarios internos siguen siendo mutables.
@dataclass(frozen=True)
# Organiza los parÃ¡metros instantÃ¡neos de Tr8, con vacunaciÃ³n de ambos sexos y una omega compartida.
class Tr8Parameters:
    """
    Entradas instantÃ¡neas: tasas en aÃ±os^-1; A_f/A_m en cantidades normalizadas por aÃ±o.

    J_* conserva las tasas centrales anuales sin division adicional por N.
    r_I corresponde a pf.rL de MATLAB y r_L a pf.rH; eV es adimensional.
    None indica un valor pendiente, no cero. 
    Las entradas explÃ­citas de prueba no constituyen calibraciÃ³n.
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
    eV: float                    # Eficacia vacunal adimensional compartida por ambos sexos en MATLAB.
    beta_f: float | None = None  # Coeficiente pendiente; no se sustituye por incidencia femenina normalizada.
    beta_m: float | None = None  # Coeficiente pendiente; no utiliza el ajuste de Tr0.
    k_f: float | None = None     # Tasa de vacunaciÃ³n femenina explÃ­cita, en aÃ±os^-1.
    omega: float | None = None   # Tasa anual de pÃ©rdida de protecciÃ³n comÃºn a ambos sexos, distinta de K mensual.
    k_m: float | None = None     # Tasa de vacunaciÃ³n masculina explÃ­cita e independiente de k_f, en aÃ±os^-1.

# Impide reasignar atributos; los arreglos y diccionarios internos siguen siendo mutables.
@dataclass(frozen=True)
# Conserva series centrales independientes, incidencias separadas y la selecciÃ³n de omega.
class Tr8ParameterSeries:
    """Copia independiente con aÃ±os alineados; selecciÃ³n lineal o por valor previo, con extrapolaciÃ³n."""
    years: np.ndarray
    values: dict
    incidence_f: np.ndarray
    incidence_m: np.ndarray
    metadata: dict
    omega_selection: 'OmegaSelection | None' = None

    # Selecciona los parÃ¡metros para el tiempo solicitado mediante la interpolaciÃ³n ya definida.
    def at_time(self, t: float) -> Tr8Parameters:
        """Equivalente a interp1(...,2016+t,'linear'/'previous','extrap') de MATLAB."""
        # Exige tiempo transcurrido escalar y finito, expresado en aÃ±os desde 2016.
        if not np.isscalar(t) or not np.isfinite(t):
            raise ValueError("t must be a finite elapsed time in years.")
        year = 2016.0 + float(t)  # Convierte tiempo transcurrido en aÃ±o del calendario.
        # Obtiene un escalar o interpola una serie segÃºn el tipo de parÃ¡metro.
        def select(name):
            value = self.values[name]
            # Conserva los parÃ¡metros pendientes como None, sin sustituirlos por cero.
            if value is None:
                return None
            # Devuelve directamente el parÃ¡metro constante.
            if np.ndim(value) == 0:
                return float(value)
            # Selecciona el valor anual previo de cada tasa vacunal y extiende los extremos fuera del calendario.
            if name in ("k_f", "k_m"):
                index = np.clip(np.searchsorted(self.years, year, side="right")-1,
                                0, len(self.years)-1)
                return float(value[index])
            index = int(np.clip(np.searchsorted(self.years, year)-1, 0, len(self.years)-2))  # Usa el tramo extremo para extrapolar linealmente fuera del calendario.
            x0, x1 = self.years[index:index+2]
            y0, y1 = value[index:index+2]
            return float(y0+(year-x0)*(y1-y0)/(x1-x0))  # Conserva la interpolaciÃ³n o extrapolaciÃ³n lineal original.
        return Tr8Parameters(**{name: select(name) for name in self.values})

# Conserva los vectores de beta de HPV y la referencia fija de 2016.
@dataclass(frozen=True)
class Tr8BetaSeries:
    years: np.ndarray
    beta_f: np.ndarray
    beta_m: np.ndarray
    metadata: dict


# Calcula las betas anuales de HPV con las CI centrales de Tr8 de 2016.
def calculate_beta_for_tr8(general: CalculatedDataset, *,
                           male_policy: MaleInitialPolicy | str = MaleInitialPolicy.MATLAB_ORIGINAL) -> Tr8BetaSeries:
    """Transforma incidencias centrales con una referencia fija; no calibra trayectorias."""
    years = np.array(general.projections.years, dtype=float, copy=True)
    if not np.array_equal(years, np.arange(2016, 2041)):
        raise ValueError("Tr8 beta calendar requires 2016-2040.")
    reference = initial_conditions(general, male_policy=male_policy)
    state = reference.state
    if reference.year != 2016 or state.shape != (9,) or not np.all(np.isfinite(state)) or np.any(state < 0):
        raise ValueError("Tr8 beta requires finite nonnegative reference states from 2016.")
    sf, vf, infected, low, high, cancer, sm, vm, im = state
    nf, nm = float(np.sum(state[:6])), float(np.sum(state[6:]))
    totals = np.array([nf, nm, reference.N0F, reference.N0M])
    if not np.all(np.isfinite(totals)) or np.any(totals <= 0):
        raise ValueError("Tr8 beta reference populations must be finite and positive.")
    if not np.allclose(totals, 1.0, rtol=0, atol=1e-12):
        raise ValueError("Tr8 beta reference populations must be normalized to one.")
    selected = [general.at_year(int(y)) for y in years]
    efficacy = np.array([y.pV["eV"] for y in selected], dtype=float)
    if not np.all(np.isfinite(efficacy)) or np.any((efficacy < 0) | (efficacy > 1)) or not np.all(efficacy == efficacy[0]):
        raise ValueError("Tr8 beta requires fixed finite efficacy between zero and one.")
    df = (sf + (1-efficacy[0])*vf)*(im/nm)
    dm = (sm+(1-efficacy[0])*vm)*((infected+low+high)/nf)
    if not np.all(np.isfinite([df, dm])) or df <= 0 or dm <= 0:
        raise ValueError("Tr8 beta reference denominators must be finite and strictly positive.")
    incidence_f = np.array([y.pf["incidence_f"] for y in selected], dtype=float)
    incidence_m = np.array([y.pm["incidence_m"] for y in selected], dtype=float)
    if any(x.shape != (25,) or not np.all(np.isfinite(x)) or np.any(x < 0)
           for x in (incidence_f, incidence_m)):
        raise ValueError("Tr8 incidences must be finite nonnegative 25-year vectors.")
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        beta_f, beta_m = incidence_f/df, incidence_m/dm
    if not np.all(np.isfinite(beta_f)) or not np.all(np.isfinite(beta_m)):
        raise ValueError("Tr8 calculated beta vectors must be finite.")
    metadata = {
        "mode": "tr8_calculated", "units": "year^-1",
        "source": "hpv.data.CalculatedDataset.at_year: pf.incidence_f, pm.incidence_m; Tr8 CI 2016",
        "reference_year": reference.year, "reference_state": tuple(map(float, state)),
        "reference_source": reference.source, "reference_units": reference.units,
        "reference_totals": (nf, nm), "eV": float(efficacy[0]),
        "denominator_f": float(df), "denominator_m": float(dm),
        "formula_f": "incidence_f / ((Sf0+(1-eV)*Vf0)*Im0/Nm0)",
        "formula_m": "incidence_m / ((Sm0+(1-eV)*Vm0)*(If0+L0+H0)/Nf0)",
        "reference_male_policy": reference.male_policy.value,
        "historical_years": (2016, 2023), "projected_years": (2024, 2040),
        "status": "provisional epidemiological CI; not validated trajectory calibration",
    }
    return Tr8BetaSeries(years, beta_f, beta_m, metadata)


# Adapta las tasas centrales y selecciona betas explÃ­citas o calculadas para HPV.
def adapt_parameters(general: CalculatedDataset, *, beta_f=None, beta_m=None,
                     beta_source: str | None = None, k_f=None, k_m=None,
                     vaccination_source: str | None = None,
                     beta_mode: str = "explicit",
                     vaccination_schedule: VaccinationSchedule | None = None,
                     vaccination_formulation="weighted_coverage", vaccination_population=None,
                     quinquennia=("15_19",), coverage_by_group=None,
                     omega_selection: 'OmegaSelection | None' = None,
                     reference_male_policy: MaleInitialPolicy | str = MaleInitialPolicy.MATLAB_ORIGINAL) -> Tr8ParameterSeries:
    """
    Copia central de 2016â€“2040; beta y k externos requieren procedencia explÃ­cita.

    Un escalar proporcionado es constante; un vector debe contener un valor por aÃ±o central.
    explicit conserva las llamadas existentes; tr8_calculated usa las CI fijas de 2016.
    vaccination_schedule aporta k_f y k_m; no se combina con tasas o fuente explicitas.
    No aplica ajustes de otros modelos ni impone vacunaciÃ³n predeterminada.
    omega_selection conserva la seleccion central explicita; None indica pendiente.
    """
    if beta_mode not in ("explicit", "tr8_calculated"):
        raise ValueError("beta_mode must be explicit or tr8_calculated.")
    if vaccination_formulation not in VACCINATION_FORMULATIONS:
        raise ValueError("Invalid vaccination_formulation")
    # Explicit legacy replay uses the original unweighted schedule of Tr6/Tr8.
    population = vaccination_population or ("poblacion_total" if vaccination_formulation == "weighted_rate" else "quinquenio_15_19")
    calculated = None
    if beta_mode == "tr8_calculated":
        if beta_f is not None or beta_m is not None or beta_source is not None:
            raise ValueError("Calculated beta cannot be combined with explicit beta or beta_source.")
        calculated = calculate_beta_for_tr8(general, male_policy=reference_male_policy)
        beta_f, beta_m = calculated.beta_f, calculated.beta_m
        beta_source = calculated.metadata["source"]
    years = np.array(general.projections.years, dtype=float, copy=True)  # Copia el calendario central histÃ³rico y proyectado.
    # Exige el calendario original completo de 2016 a 2040.
    if not np.array_equal(years, np.arange(2016, 2041)):
        raise ValueError("Tr8 MATLAB calendar requires 2016-2040.")
    if vaccination_schedule is not None:
        if k_f is not None or k_m is not None or vaccination_source is not None:
            raise ValueError("vaccination_schedule cannot be combined with k_f, k_m or vaccination_source.")
        if not isinstance(vaccination_schedule, VaccinationSchedule):
            raise ValueError("vaccination_schedule must be a VaccinationSchedule.")
        if not np.array_equal(np.asarray(vaccination_schedule.years), years):
            raise ValueError("Tr8 vaccination schedule must align exactly with 2016-2040.")
        rates = np.asarray(vaccination_schedule.k_f, dtype=float)
        if rates.shape != years.shape or not np.all(np.isfinite(rates)) or np.any(rates < 0):
            raise ValueError("Tr8 vaccination k_f must be a finite nonnegative 25-year vector.")
        male_rates = np.asarray(vaccination_schedule.k_m, dtype=float)
        if male_rates.shape != years.shape or not np.all(np.isfinite(male_rates)) or np.any(male_rates < 0):
            raise ValueError("Tr8 vaccination k_m must be a finite nonnegative 25-year vector.")
        k_f, k_m = rates, male_rates
        nodes = annual_vaccination_nodes(years.astype(int), schedule=vaccination_schedule,
            demographic_inputs=demographic_inputs_from_general(general),
            vaccination_population=population, vaccination_formulation=vaccination_formulation,
            quinquennia=quinquennia, coverage_by_group=coverage_by_group)
        k_f = nodes["k_f"]
        k_m = nodes["k_m"]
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
    omega, omega_metadata = select_omega(general, omega_selection)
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
        "k_m": supplied(k_m, vaccination_source, "k_m"),
        "omega": omega,
    }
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
                         ("k_f", vaccination_source), ("k_m", vaccination_source)):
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
            "used_rates": "k_f and k_m",
            "coverage_m": np.array(vaccination_schedule.coverage_m, dtype=float, copy=True),
            "selected_coverage_m": vaccination_schedule.selected_coverage[1],
            "temporal_selection": "previous; endpoint values outside calendar",
        }
        for name in ("k_f", "k_m"):
            metadata[name] = Metadata(name, vaccination_source, "year^-1",
                                      tuple(map(int, years)), "scenario",
                                      "Shared schedule rates; previous annual selection.")
    metadata["vaccination_formulation"] = vaccination_formulation
    metadata["vaccination_population"] = population
    metadata["quinquennia"] = tuple(quinquennia)
    metadata["beta_mode"] = beta_mode
    if calculated is not None:
        metadata["beta_calculation"] = deepcopy(calculated.metadata)
        for name in ("beta_f", "beta_m"):
            metadata[name] = Metadata(name, beta_source, "year^-1", tuple(map(int, years)),
                                      "model_specific", calculated.metadata["status"])
    metadata["omega"] = omega_metadata
    return Tr8ParameterSeries(years, values, series("pf", "incidence_f"),
                              series("pm", "incidence_m"), metadata, omega_selection)


# Impide reasignar atributos; los arreglos y diccionarios internos siguen siendo mutables.
@dataclass(frozen=True)
# Define explÃ­citamente grupo experimental, umbral relativo, variante y rama de procedencia de omega.
class OmegaSelection:
    """
    SelecciÃ³n central explÃ­cita, sin inferir grupo, umbral, perturbaciÃ³n ni rama.

    group: A16/A18/B16/B18/C16/C18/D16/D18.
    alpha: uno de los umbrales centrales actuales, originalmente 0.01 o 0.05.
    variant: low, central, high; perturbaciones originales Â±10 %, no lÃ­mites de confianza ajustados.
    source: group o matlab_matrix; ambas ramas usan el genotipo seleccionado.
    """
    group: str
    alpha: float
    variant: str
    source: str


# Selecciona omega anual por grupo o matriz corregida, sin recalcular K ni cambiar ecuaciones.
def select_omega(general: CalculatedDataset,
                 selection: OmegaSelection | None) -> tuple[float | None, Metadata]:
    """
    Lee resultados centrales actuales, sin repetir ajustes, recalcular omega ni cargar archivos .mat.

    Devuelve una tasa anual y su procedencia. Los valores por grupo y las matrices
    con estructura MATLAB son ramas de selecciÃ³n explÃ­citas y separadas.
    """
    source = "Matlab/4 - Perdida de inmunidad/Decaimiento_D_Anticuerpos.m"
    # Deja omega pendiente cuando no se proporciona una selecciÃ³n explÃ­cita.
    if selection is None:
        return None, Metadata("pf.omega", source, "year^-1", (), "model_specific",
                              "pending: explicit group, alpha, variant and source required")
    # Exige el contenedor de selecciÃ³n propio del adaptador.
    if not isinstance(selection, OmegaSelection):
        raise ValueError("omega_selection must be OmegaSelection or None.")
    # Comprueba que el grupo experimental exista en la parametrizaciÃ³n de anticuerpos.
    if selection.group not in GROUPS:
        raise ValueError("Unknown omega group.")
    # Admite Ãºnicamente las variantes baja, central y alta.
    if selection.variant not in ("low", "central", "high"):
        raise ValueError("Omega variant must be low, central or high.")
    # Selecciona resultados directos por grupo o la matriz anual corregida.
    if selection.source not in ("group", "matlab_matrix"):
        raise ValueError("Omega source must be group or matlab_matrix.")
    # Exige un umbral relativo escalar y finito, excluyendo booleanos.
    if (isinstance(selection.alpha, (bool, np.bool_))
            or not np.isscalar(selection.alpha) or not np.isfinite(selection.alpha)):
        raise ValueError("Omega alpha must be a finite relative threshold.")
    waning = general.waning  # Resultados centrales de pÃ©rdida de protecciÃ³n derivados de los datos de anticuerpos.
    hits = np.flatnonzero(waning.alpha == selection.alpha)  # Busca el umbral solicitado sin aproximarlo a otro valor.
    # Exige coincidencia exacta con un Ãºnico umbral central.
    if len(hits) != 1:
        raise ValueError("Omega alpha must match one current central threshold.")
    index = int(hits[0])
    # Selecciona resultados directos por grupo o la matriz anual corregida.
    if selection.source == "group":
        attr = {"low": "omega_low_annual", "central": "omega_annual",
                "high": "omega_high_annual"}[selection.variant]
        path = f"waning.{attr}.{selection.group}"
        value = getattr(waning, attr)[selection.group][index]
        note = "Direct group result, distinct from MATLAB matrix assembly."
    # Obtiene la celda anual correspondiente a poblaciÃ³n, genotipo, umbral y variante.
    else:
        matrix = ("Omega_Mujeres_HPV" if selection.group[0] in ("A", "B")
                  else "Omega_Ninnas_HPV") + selection.group[1:]
        second_group = selection.group[0] in ("B", "D")
        row = (len(waning.alpha) if second_group else 0) + index  # A/C ocupan el primer bloque de filas; B/D, el segundo.
        column = {"low": 0, "central": 1, "high": 2}[selection.variant]  # Columnas -10 %, central y +10 %; no son intervalos de confianza.
        path = f"waning.matrices_annual.{matrix}[{row},{column}]"
        value = waning.matrices_annual[matrix][row, column]
        # Las celdas B18/D18 ya corresponden a HPV18; no cambia la selecciÃ³n ni la unidad anual.
        note = ("Celda de la matriz corregida: genotipo consistente con el grupo seleccionado. "
                "Los Ã­ndices de esta ruta comienzan en cero.")
    # Comprueba que la omega seleccionada sea un escalar finito.
    if not np.isscalar(value) or not np.isfinite(value):
        raise ValueError("Selected central omega must be a finite scalar.")
    return float(value), Metadata(
        "pf.omega", source, "year^-1", (), "model_specific",
        f"{path}; requested group={selection.group}, alpha={selection.alpha}, "
        f"variant={selection.variant}, source={selection.source}. {note} "
        "Annual result already converted by central waning; do not multiply by 12 again.")

# # END # #