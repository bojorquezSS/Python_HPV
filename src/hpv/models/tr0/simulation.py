"""
    SBS - 22/10/2026 - 28/10/2026

    SIMULACIÓN NUMÉRICA DEL MODELO Tr0

    Integra las ecuaciones del modelo Tr0 mediante el método Euler-Maruyama con paso 
    temporal fijo, incorporando el componente estocástico del modelo.

    Componentes:
        SimulationResult: organiza las trayectorias simuladas.
        euler_maruyama_step(): calcula un paso de integración.
        simulate(): ejecuta una simulación del modelo.
        simulate_scenarios(): ejecuta los siete escenarios
        de manera independiente.

    Consideraciones:
        Permite proporcionar incrementos brownianos explícitos para reproducir simulaciones 
        y conserva las convenciones numéricas originales de MATLAB.

    Integración:
        Utiliza las ecuaciones, parámetros y CIs de Tr0 para generar trayectorias destinadas 
        al análisis y la visualización.
"""
from dataclasses import dataclass                                                       # Agrupa las trayectorias y su configuración.
import numpy as np                                                                      # Gestiona la malla temporal, los estados y los incrementos brownianos.
from hpv.data import CalculatedDataset                                                  # Recibe los resultados de la parametrización centralizada.
from .initial_conditions import COMPARTMENTS, Tr0InitialConditions, initial_conditions  # Conserva el orden y la construcción de los estados iniciales.
from .parameters import BetaMode, Tr0Parameters, parameters_2022                        # Selecciona la política beta y los parámetros de cada escenario.
from .equations import drift, diffusion, population_totals, _state                      # Reutiliza las ecuaciones y validaciones sin duplicar sus fórmulas.
from .equations import validate_demography_mode
from .equations import drift_ensemble


def simulate_ensemble(parameters, initial, states, *, step, brownian_increments,
                      demography_mode="original"):
    """Euler–Maruyama por filas, reutilizando exactamente la deriva de simulate.

    parameters puede contener tasas por fila para evaluar diferencias finitas
    en lote. Cada fila conserva su propio estado y ruido; no se renormaliza.
    Devuelve (trayectorias, tiempos, 9). El estado inicial se recibe explícito
    para continuar entre años sin reinicialización epidemiológica.
    """
    validate_demography_mode(demography_mode)
    x = np.asarray(states, dtype=float)
    dw = np.asarray(brownian_increments, dtype=float)
    if (x.ndim != 2 or x.shape[1] != 9 or dw.ndim != 2 or dw.shape[0] != len(x)
            or not np.isfinite(x).all() or not np.isfinite(dw).all()
            or not np.isfinite(step) or step <= 0):
        raise ValueError("Finite ensemble, matching Brownian bank and positive step required.")
    result = np.empty((len(x), dw.shape[1]+1, 9))
    result[:, 0] = x
    for n in range(dw.shape[1]):
        current = result[:, n]
        result[:, n+1] = current + step*drift_ensemble(
            current, parameters, initial, demography_mode=demography_mode)
        result[:, n+1, 4] += parameters.sigma*current[:, 4]*dw[:, n]
    if not np.isfinite(result).all():
        raise ValueError("Nonfinite ensemble; no trajectory correction is applied.")
    return result

# Genera el contenedor de resultados de una simulación.
@dataclass
# Almacena tiempos en años, estados normalizados, incrementos y parámetros utilizados.
class SimulationResult:
    t: np.ndarray
    states: np.ndarray
    brownian_increments: np.ndarray
    parameters: Tr0Parameters
    initial: Tr0InitialConditions
    demography_mode: str = "original"

    # Expone los nombres de los estados como un atributo de consulta.
    @property
    # Devuelve el orden de los nueve compartimentos de Tr0.
    def compartments(self):
        return COMPARTMENTS

    # Adapta la trayectoria a las estructuras M/nM originales sin compartir los arreglos exportados.
    def matlab_outputs(self):
        """Copias de M/nM; conserva la agrupación original de la suma en el punto final."""
        M = {name: self.states[:, i].copy() for i, name in enumerate(COMPARTMENTS)}
        Nf, Nm = [], []
        # Obtiene las poblaciones femenina y masculina en cada instante.
        for x in self.states:
            nf, nm = population_totals(x)
            Nf.append(nf)
            Nm.append(nm)
        Sf, Vf, If, Rf, Cf = self.states[-1, :5]
        Nf[-1] = If + (Sf + Vf + Rf + Cf)  # Conserva el orden de suma final de MATLAB, incluido CC.
        M["Nf"], M["Nm"] = np.asarray(Nf), np.asarray(Nm)
        return M, {"t": self.t.copy(), "n": len(self.t)-1}

# Ejecuta una actualización Euler–Maruyama usando el mismo estado para deriva y difusión.
def euler_maruyama_step(state, parameters, initial, step, brownian_increment, *,
                        demography_mode="original"):
    """Deriva y difusión se evalúan en x_n; el ruido se añade después de la suma determinista."""
    x = _state(state)
    # Exige un paso temporal positivo y un incremento browniano finito.
    if not np.isfinite(step) or step <= 0 or not np.isfinite(brownian_increment):
        raise ValueError("Positive finite step and finite Brownian increment required.")
    return x + step*drift(x, parameters, initial, demography_mode=demography_mode) + diffusion(x, parameters)*brownian_increment  # Sin corregir estados ni compensar el ruido.

# Integra un escenario con paso fijo, desde el año transcurrido cero hasta la duración indicada.
def simulate(parameters: Tr0Parameters, initial: Tr0InitialConditions, *,
             step: float = 0.1, duration: float = 25.0,
             brownian_increments=None, rng: np.random.Generator | None = None,
             method="euler_maruyama", rtol=1e-8, atol=1e-10,
             demography_mode="original") -> SimulationResult:
    """
    Por defecto: 250 actualizaciones y 251 muestras entre 0 y 25 años, con entradas fijas de 2022.

    Los dW suministrados ya incluyen sqrt(step); se copian y no vuelven a escalarse.
    En otro caso se genera randn()*sqrt(step), incluso con sigma=0, porque MATLAB
    también consume ruido en ese caso. Las semillas NumPy/MATLAB no son intercambiables.
    differentiated conserva población en la deriva; no compensa sigma*Cf*dW.
    """
    validate_demography_mode(demography_mode)
    if method not in ("euler_maruyama", "lsoda", "rk4"):
        raise ValueError("method must be euler_maruyama, lsoda or rk4.")
    if method != "euler_maruyama" and parameters.sigma != 0:
        raise ValueError("Deterministic Tr0 requires sigma=0.")
    # Valida el paso y la duración, ambos expresados en años.
    if not np.isfinite(step) or step <= 0 or not np.isfinite(duration) or duration <= 0:
        raise ValueError("step and duration must be positive and finite.")
    count = int(round(duration / step))  # Número de actualizaciones; la muestra inicial se almacena por separado.
    # Exige que la duración sea un múltiplo entero del paso dentro de la tolerancia numérica.
    if count < 1 or not np.isclose(count*step, duration, rtol=1e-12, atol=1e-14):
        raise ValueError("duration must be a positive integer multiple of step.")
    # Reutiliza incrementos explícitos para permitir comparaciones reproducibles.
    if brownian_increments is not None:
        # Evita combinar incrementos proporcionados con un generador aleatorio.
        if rng is not None:
            raise ValueError("Supply Brownian increments or rng, not both.")
        increments = np.array(brownian_increments, dtype=float, copy=True)
        # Exige un incremento escalar finito por actualización.
        if increments.shape != (count,) or not np.all(np.isfinite(increments)):
            raise ValueError(f"Exactly {count} finite scalar Brownian increments are required.")
    # Genera ruido únicamente si no se proporcionan incrementos explícitos.
    else:
        generator = np.random.default_rng() if rng is None else rng
        increments = generator.standard_normal(count)*np.sqrt(step)  # dW tiene unidades de raíz de año y varianza igual al paso.
    if method != "euler_maruyama":
        result=simulate_deterministic(parameters,initial,step=step,duration=duration,
                                      method=method,rtol=rtol,atol=atol,demography_mode=demography_mode)
        result.brownian_increments=increments
        return result
    states = np.empty((count+1, 9))  # Filas temporales y columnas en el orden de Tr0.
    states[0] = initial.state  # Usa las condiciones iniciales específicas del modelo, sin renormalizarlas.
    # Avanza cada paso con las ecuaciones originales y el incremento correspondiente.
    for n in range(count):
        states[n+1] = euler_maruyama_step(states[n], parameters, initial, step, increments[n],
                                        demography_mode=demography_mode)
    _state(states[-1])  # Comprueba finitud y dimensiones del estado final; no impone positividad.
    return SimulationResult(np.arange(count+1)*step, states, increments, parameters, initial, demography_mode)

# Ejecuta por separado los siete escenarios de vacunación con parámetros centrales adaptados a Tr0.
def simulate_scenarios(general: CalculatedDataset, *,
                       beta_mode=BetaMode.MATLAB_REPRODUCTION, sigma=0.3/1e3,
                       target_years=1.0, step=0.1, duration=25.0,
                       brownian_increments=None, rng=None,
                       vaccination_population="quinquenio_15_19",
                       coverage_source="scenario", demography_mode="original",
                       vaccination_formulation="weighted_coverage") -> dict[int, SimulationResult]:
    """
    Siete llamadas separadas, frente al manejo incompleto de múltiples columnas de modTr0.

    Si se proporciona brownian_increments, debe ser un diccionario con claves 0..6.
    Las llamadas no comparten arreglos de estados; un rng puede generar trayectorias sucesivas.
    """
    validate_demography_mode(demography_mode)
    # Valida la selección explícita de ruido para todos los escenarios.
    if brownian_increments is not None:
        # Requiere incrementos para los siete casos y excluye el generador alternativo.
        if rng is not None or set(brownian_increments) != set(range(7)):
            raise ValueError("Provide dW for exactly cases 0..6, without rng.")
    initial = initial_conditions(general)
    results = {}
    # Adapta los parámetros y simula cada cobertura sin reutilizar estados de otros escenarios.
    for case in range(7):
        p = parameters_2022(general, initial, beta_mode=beta_mode, case=case,
                            target_years=target_years, sigma=sigma,
                            vaccination_population=vaccination_population, coverage_source=coverage_source,
                            vaccination_formulation=vaccination_formulation)
        increments = None if brownian_increments is None else brownian_increments[case]
        results[case] = simulate(p, initial, step=step, duration=duration,
                                 brownian_increments=increments, rng=rng,demography_mode=demography_mode)
    return results

# # END # #

# Integra la deriva de Tr0 solo cuando el usuario ha definido un modelo sin ruido.
def simulate_deterministic(parameters: Tr0Parameters, initial: Tr0InitialConditions, *,
                           step=0.1, duration=25., method="lsoda", rtol=1e-8,
                           atol=1e-10, t_eval=None, demography_mode="original"):
    from hpv.utils.integration import integrate_ode
    validate_demography_mode(demography_mode)
    if parameters.sigma != 0:
        raise ValueError("Deterministic Tr0 requires sigma=0; use simulate for stochastic dynamics.")
    if not np.isfinite(step) or step<=0 or not np.isfinite(duration) or duration<=0:
        raise ValueError("step and duration must be positive and finite.")
    count=int(round(duration/step))
    if count<1 or not np.isclose(count*step,duration,rtol=1e-12,atol=1e-14):
        raise ValueError("duration must be a positive integer multiple of step.")
    t=np.linspace(0,duration,count+1) if t_eval is None else np.asarray(t_eval,dtype=float)
    if t.ndim!=1 or len(t)<2 or t[0]!=0 or t[-1]!=duration:
        raise ValueError("t_eval must include 0 and duration in increasing order.")

    # Evalua la deriva original con los parametros constantes de 2022.
    def model_rhs(time,state):
        return drift(state,parameters,initial,demography_mode=demography_mode)

    states=integrate_ode(model_rhs,initial.state,t,method=method,rtol=rtol,atol=atol)
    return SimulationResult(t,states,np.zeros(len(t)-1),parameters,initial,demography_mode)
