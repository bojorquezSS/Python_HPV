"""
    SBS - 22/10/2026 - 28/10/2026

    INDICADORES Y DIAGNÓSTICOS DEL MODELO Tr0

    Calcula indicadores epidemiológicos y estadísticos a partir
    de las trayectorias obtenidas previamente del modelo Tr0.

    Procedimiento:
        Calcula métricas por compartimento, DFE, R0, muertes acumuladas, 
        incidencia de CC y estadísticas de simulaciones estocásticas.

    Consideraciones:
        Conserva las fórmulas originales de MATLAB, identificadas
        con el sufijo _matlab, sin introducir correcciones
        epidemiológicas ni ejecutar nuevas simulaciones.

    Origen:
        MATLAB: B2/F_Paso6_*.m, Validacion_Incidencia_Tr0.m,
        Analisis_Estocastico_Tr0.m y main_A2.m.

    Integración:
        Analiza trayectorias existentes sin integrar ecuaciones,
        leer archivos, generar gráficas ni producir ruido aleatorio.
"""

from dataclasses import dataclass, field  # Define contenedores de resultados y diccionarios independientes.
from typing import Sequence               # Describe una secuencia de resultados de simulación.
import numpy as np                        # Realiza las operaciones numéricas sin ejecutar simulaciones.
try:                                      # Utiliza NumPy >=2 y conserva compatibilidad con NumPy >=1.24.
    from numpy import trapezoid           # Integración numérica por la regla del trapecio.
except ImportError:
    from numpy import trapz as trapezoid  # Compatibilidad con versiones anteriores de NumPy.

from hpv.data.schema import Metadata                                # Conserva procedencia y unidades de los indicadores.
from hpv.utils.metrics import SeriesMetrics, series_metrics         # Reutiliza las métricas matemáticas comunes.
from .simulation import SimulationResult                            # Describe las trayectorias recibidas para su análisis.
from .parameters import Tr0Parameters                               # Describe los parámetros específicos de Tr0.
from .initial_conditions import COMPARTMENTS, Tr0InitialConditions  # Conserva el orden de estados y las condiciones iniciales de Tr0.

SOURCE = "Matlab/2 - A2_267-Mex/B2 - Parametrización revisada/"  # Carpeta MATLAB de procedencia; no se carga desde esta ruta.
NORMALIZED = "normalized persons (dimensionless)"                # Etiqueta de cantidades normalizadas, adimensionales.
SCALE_100K = 1e5                                                 # Escala de presentación.

# Construye la procedencia, las unidades y las notas de un indicador original.
def _metadata(name, file, units, notes=""):
    return Metadata(name, SOURCE+file, units, (), "original_model_indicator", notes)

# Valida y devuelve un vector temporal finito y estrictamente creciente.
def _times(values):
    t = np.asarray(values, dtype=float)
    # Admite el vector columna equivalente de MATLAB.
    if t.ndim == 2 and t.shape[1] == 1:
        t = t[:, 0]
    # Exige un vector temporal no vacío con valores finitos.
    if t.ndim != 1 or not t.size or not np.all(np.isfinite(t)):
        raise ValueError("A nonempty finite time vector is required.")
    # Rechaza tiempos repetidos o no crecientes.
    if np.any(np.diff(t) <= 0):
        raise ValueError("Times must be strictly increasing.")
    return t

# Comprueba los nueve compartimentos y su correspondencia con los tiempos.
def _trajectory(result: SimulationResult):
    t = _times(result.t)
    states = np.asarray(result.states, dtype=float)
    # Exige nueve estados finitos por instante, en el orden propio de Tr0.
    if states.shape != (len(t), 9) or not np.all(np.isfinite(states)):
        raise ValueError("Expected finite states with shape (time,9), in Tr0 order.")
    return t, states

# Genera un contenedor con atributos no reasignables; los arreglos internos siguen siendo mutables.
@dataclass(frozen=True)
# Almacena las poblaciones del DFE y su procedencia.
class DiseaseFreeEquilibrium:
    Sf: float
    Vf: float
    Sm: float
    Vm: float
    Nf: float
    Nm: float
    metadata: Metadata

    # Permite consultar el vector del equilibrio como un atributo calculado.
    @property
    # Construye el vector del DFE en el orden de Tr0.
    def state(self):
        """Los demás compartimentos son cero; conserva el orden de los nueve estados de Tr0."""
        return np.array([self.Sf, self.Vf, 0, 0, 0, self.Sm, self.Vm, 0, 0])

# Calcula el DFE con las expresiones originales de MATLAB.
def disease_free_equilibrium_matlab(p: Tr0Parameters,
                                    initial: Tr0InitialConditions) -> DiseaseFreeEquilibrium:
    """
    Expresiones del DFE de F_Paso6_calcular_R0.m para un escenario.

    Conserva inf/nan de IEEE ante denominadores singulares, sin regularizarlos.
    """
    with np.errstate(divide="ignore", invalid="ignore"):
        Sf = np.divide(p.bF*initial.N0F, p.kF+p.dF)
        Vf = np.divide(p.kF, p.dF)*Sf
        Sm = np.divide(p.bM*initial.N0M, p.kM+p.dM)
        Vm = np.divide(p.kM, p.dM)*Sm
        Nf, Nm = Sf+Vf, Sm+Vm
    return DiseaseFreeEquilibrium(
        *map(float, (Sf,Vf,Sm,Vm,Nf,Nm)),
        _metadata("Sf,Vf,Sm,Vm,Nf,Nm", "F_Paso6_calcular_R0.m", NORMALIZED,
                  "Original DFE formulas; not estimated from trajectory endpoints."),
    )

# Calcula R0 conservando el denominador masculino original sin gamma_m.
def reproduction_number_matlab(p: Tr0Parameters, initial: Tr0InitialConditions):
    """
    R0 original: denominador masculino Nm*dM, no Nm*(gamma_m+dM).

    Se conserva la ausencia de gamma_m. Los radicandos negativos siguen el comportamiento
    complejo de sqrt en MATLAB, sin truncarlos. No implementa una versión corregida de R0.
    """
    dfe = disease_free_equilibrium_matlab(p, initial)
    with np.errstate(divide="ignore", invalid="ignore"):
        first = np.divide(p.beta_f*(dfe.Sf+(1-p.eV)*dfe.Vf), dfe.Nm*p.dM)
        second = np.divide(p.beta_m*(dfe.Sm+(1-p.eV)*dfe.Vm),
                           dfe.Nf*(p.prC+p.gamma_f+p.dF))
        return np.lib.scimath.sqrt(first*second).item()

# Calcula las métricas generales de los nueve compartimentos ya simulados.
def compartment_metrics(result: SimulationResult) -> dict[str, SeriesMetrics]:
    """Nueve compartimentos: cambios con signo en cantidades normalizadas y cocientes adimensionales."""
    _, states = _trajectory(result)
    return {name: series_metrics(states[:,i], value_unit=NORMALIZED)
            for i,name in enumerate(COMPARTMENTS)}

# Integra el indicador original basado en If y en el factor dc-dF.
def death_indicator_matlab(times, infected, dc: float, dF: float):
    """
    Reproduce trapz(t,(dc-dF)*If), incluido el truncamiento original a la longitud común.

    If es un vector o una matriz tiempo por escenario. Devuelve cantidades
    normalizadas, sin escala de 100 000. Los valores negativos no se truncan.
    Conserva el indicador histórico denominado muertes sin redefinir su interpretación.
    """
    t = _times(times)
    values = np.asarray(infected, dtype=float)
    # Valida If como vector o matriz de escenarios con valores finitos.
    if values.ndim not in (1,2) or not values.size or not np.all(np.isfinite(values)):
        raise ValueError("If must be a nonempty finite time vector or time-by-scenario matrix.")
    n = min(len(t), values.shape[0])  # Conserva el truncamiento original a la longitud común.
    result = trapezoid((dc-dF)*values[:n], t[:n], axis=0)  # Integra sobre años; el resultado representa cantidades normalizadas.
    return float(result) if np.ndim(result) == 0 else result.copy()

# Obtiene el indicador original de muertes a partir de una trayectoria existente.
def accumulated_deaths_matlab(result: SimulationResult) -> float:
    """Indicador original basado en If sobre una simulación existente, sin volver a ejecutarla."""
    t, states = _trajectory(result)
    return death_indicator_matlab(t, states[:,2], result.parameters.dc, result.parameters.dF)

# Genera un contenedor con atributos no reasignables; los arreglos internos siguen siendo mutables.
@dataclass(frozen=True)
# Organiza el flujo de CC, las integrales anuales y sus unidades.
class CancerIncidence:
    t: np.ndarray
    flow: np.ndarray
    flow_100k: np.ndarray
    years: np.ndarray
    annual_cases_100k: np.ndarray
    metadata: dict[str, Metadata] = field(default_factory=dict)

# Integra el flujo prC*If en intervalos anuales y lo presenta por 100 000 mujeres iniciales.
def cancer_incidence_matlab(result: SimulationResult) -> CancerIncidence:
    """
    IncCC=prC*If original e integración anual por trapecios con extremos interpolados linealmente.

    El script original simulaba sigma=0; esta función no establece sigma ni vuelve a simular.
    Analiza la trayectoria recibida, que también puede ser estocástica.
    Los años indican inicios de intervalos transcurridos: 0,...,floor(t[-1])-1. Omite
    el último año parcial. Fuera del soporte conserva NaN, como interp1 por defecto,
    en lugar de la extrapolación constante predeterminada de np.interp.
    """
    t, states = _trajectory(result)
    # Conserva intervalos anuales definidos desde el tiempo transcurrido cero.
    if t[0] < 0:
        raise ValueError("Original annual intervals require nonnegative elapsed time.")
    flow = result.parameters.prC*states[:,2]            # Flujo de entrada a CC: tasa anual por población femenina infectada normalizada.
    years = np.arange(int(np.floor(t[-1])), dtype=int)  # Selecciona los inicios de los años completos desde cero.
    annual = np.zeros(len(years))
    # Integra cada año completo, omitiendo el último intervalo parcial.
    for j, ta in enumerate(years):
        tb = ta+1
        tt = np.concatenate(([ta],t[(t>ta)&(t<tb)],[tb]))  # Incluye ambos extremos del intervalo anual.
        It = np.interp(tt,t,flow,left=np.nan,right=np.nan) # Interpola linealmente sin extrapolar fuera de los datos.
        annual[j] = trapezoid(It,tt)*SCALE_100K            # Convierte la integral anual a casos por 100 000 mujeres iniciales.
    return CancerIncidence(
        t.copy(), flow.copy(), flow*SCALE_100K, years, annual,
        {
            "t": _metadata("t", "Validacion_Incidencia_Tr0.m", "year"),
            "flow": _metadata("IncCC", "Validacion_Incidencia_Tr0.m", "normalized persons/year", "prC*If"),
            "flow_100k": _metadata("IncCC_100mil", "Validacion_Incidencia_Tr0.m", "cases/100000 initial women/year"),
            "years": _metadata("anios", "Validacion_Incidencia_Tr0.m", "elapsed year; interval start"),
            "annual_cases_100k": _metadata("CasosCC", "Validacion_Incidencia_Tr0.m", "cases/100000 initial women", "Integral on [j,j+1]; not instantaneous prevalence."),
        },
    )

# Genera un contenedor con atributos no reasignables; los arreglos internos siguen siendo mutables.
@dataclass(frozen=True)
# Organiza las estadísticas descriptivas del conjunto de trayectorias de Cf.
class StochasticStatistics:
    t: np.ndarray
    mean: np.ndarray
    p025: np.ndarray
    p975: np.ndarray
    negative_trajectories: np.ndarray
    negative_count: int
    negative_percent: float
    minimum: float
    trajectory_count: int
    metadata: dict[str, Metadata]

# Calcula media, percentiles y presencia de valores negativos entre trayectorias de Cf.
def stochastic_statistics_matlab(cf_samples, times) -> StochasticStatistics:
    """
    CfSim tiene forma (tiempo,trayectoria); reproduce la media y los percentiles del script original.

    pos=1+(N-1)*p; i=floor(pos); a=pos-i; (1-a)*sorted[i]+a*sorted[i+1]
    se evalúa en el orden de operaciones MATLAB, adaptando índices desde uno a índices desde cero.
    Exige al menos dos trayectorias: el índice original i+1 no es válido para N=1.
    Los percentiles describen las trayectorias; no son límites de confianza de la media.
    """
    t = _times(times)
    samples = np.asarray(cf_samples,dtype=float)
    # Exige al menos dos trayectorias finitas alineadas con el eje temporal.
    if (samples.ndim != 2 or samples.shape[0] != len(t)
            or samples.shape[1] < 2 or not np.all(np.isfinite(samples))):
        raise ValueError("CfSim must have shape (time,N) with N>=2 and finite values.")
    count = samples.shape[1]
    ordered = np.sort(samples,axis=1)  # Ordena las trayectorias en cada instante para calcular percentiles.
    percentiles = []
    # Interpola los percentiles descriptivos 2.5 y 97.5 con el orden de operaciones original.
    for probability in (0.025,0.975):
        position = 1+(count-1)*probability  # Posición fraccionaria con la numeración original desde uno.
        i = int(np.floor(position))
        a = position-i
        percentiles.append((1-a)*ordered[:,i-1]+a*ordered[:,i])  # Adapta a índices desde cero sin cambiar la interpolación.
    negative = np.any(samples<0,axis=0)  # Marca cada trayectoria que presenta algún Cf negativo.
    metadata = {
        name: _metadata(matlab, "Analisis_Estocastico_Tr0.m", unit, note)
        for name,matlab,unit,note in (
            ("t","t","year",""),
            ("mean","CfMedia",NORMALIZED,"Mean across trajectories, axis 1 in NumPy."),
            ("p025","CfP025",NORMALIZED,"2.5th descriptive percentile; original interpolation."),
            ("p975","CfP975",NORMALIZED,"97.5th descriptive percentile; original interpolation."),
            ("negative_trajectories","negativos","boolean","Any Cf<0 along a trajectory."),
            ("negative_count","sum(negativos)","trajectories",""),
            ("negative_percent","100*mean(negativos)","percent",""),
            ("minimum","min(CfSim(:))",NORMALIZED,""),
            ("trajectory_count","N","trajectories",""),
        )
    }
    return StochasticStatistics(t.copy(),np.mean(samples,axis=1),*percentiles,
                                negative.copy(),int(np.sum(negative)),
                                float(100*np.mean(negative)),float(np.min(samples)),
                                count,metadata)

# Agrupa trayectorias compatibles para obtener las estadísticas de Cf sin simular.
def ensemble_statistics_matlab(results: Sequence[SimulationResult]) -> StochasticStatistics:
    """Resume trayectorias existentes de una configuración, sin simular ni generar ruido."""
    results = tuple(results)
    # Exige al menos dos trayectorias previamente calculadas.
    if len(results) < 2:
        raise ValueError("At least two existing trajectories are required.")
    t, first_states = _trajectory(results[0])
    samples = [first_states[:,4]]  # La quinta columna corresponde al compartimento Cf.
    # Comprueba cada trayectoria adicional antes de agrupar Cf.
    for result in results[1:]:
        other_t, states = _trajectory(result)
        # Impide mezclar tiempos, parámetros o condiciones iniciales diferentes.
        if (not np.array_equal(t,other_t) or result.parameters != results[0].parameters
                or result.initial != results[0].initial):
            raise ValueError("Ensemble paths must share times, parameters and initial conditions.")
        samples.append(states[:,4])
    return stochastic_statistics_matlab(np.column_stack(samples),t)

# Genera un contenedor con atributos no reasignables; los arreglos internos siguen siendo mutables.
@dataclass(frozen=True)
# Agrupa los indicadores originales calculados para una trayectoria de Tr0.
class Tr0Diagnostics:
    beta_mode: str
    metrics: dict[str, SeriesMetrics]
    disease_free: DiseaseFreeEquilibrium
    R0: object
    accumulated_deaths: float
    cancer_incidence: CancerIncidence
    metadata: dict[str, Metadata]

# Reúne los diagnósticos originales de MATLAB para una trayectoria suministrada.
def diagnose_matlab(result: SimulationResult) -> Tr0Diagnostics:
    """Reúne indicadores originales de una trayectoria recibida, sin versiones corregidas."""
    return Tr0Diagnostics(
        result.parameters.beta_mode.value,compartment_metrics(result),
        disease_free_equilibrium_matlab(result.parameters,result.initial),
        reproduction_number_matlab(result.parameters,result.initial),
        accumulated_deaths_matlab(result),cancer_incidence_matlab(result),
        {
            "R0": _metadata("R0","F_Paso6_calcular_R0.m","1","Original denominator dM; gamma_m omitted."),
            "accumulated_deaths": _metadata("deltaD","F_Paso6_muertes_acumuladas.m",NORMALIZED,
                                           "trapz(t,(dc-dF)*If); no corrected mortality meaning."),
        },
    )

# # END # #