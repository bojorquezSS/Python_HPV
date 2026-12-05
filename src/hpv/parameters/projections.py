"""
    SBS - 21/10/2026-28/10/2026
     
    PROYECCIONES LOGÍSTICAS DE TRASMICIÓN Y PROGRECIOENES

    Reúne los parámetros históricos de transmisión y progresión del HPV correspondientes a 2016–2023 
    y calcula sus proyecciones para 2024–2040 mediante funciones logísticas.

    Para cada parámetro, utiliza el último valor histórico, un límite de saturación calculado a 
    partir del máximo histórico y valores establecidos para la velocidad de crecimiento y el año 
    central de la curva.

    Finalmente, une los valores históricos con los proyectados para obtener las series completas 
    de 2016–2040, que posteriormente utilizan los modelos epidemiológicos.

    Se proyectan cinco parámetros: 
     1) Incidencia femenina.
     2) Incidencia masculina.
     3) Progresión de HPV a LSIL.
     4) Progresión de  de LSIL a HSIL.
     5) Progresión de de HSIL a CC.

    Original: Parametrización Revisada/main_BD_ParamRev2016_2040.m
              bloque PROYECCIÓN 2024-2040.


    Referencias Datos Historicos: 
        - Nuevos casos en México (Insidencia) de HPV, LSIL, HSIL y CC
            - 2016: SICAM                  - R344 & R341
            - 2017-2023:  Articulo (SICAM) - R442
            - Tasa de casos CC en 2016     - R448

    NOTAS: 

    1) Comentarios completos y referencias: tests/fixtures/demography/main_BD_ParamRev2016_2040.m.txt.

    2) Los históricos 2016-2023 son parámetros calculados a partir de datos, no
    observaciones crudas. Se reciben de transmission/progression y se copian sin
    modificarlos. Parámetros logísticos y resultados futuros están separados.

    3) La ecuación es y0+(K-y0)/(1+exp(-r*(año-t0))), con y0 igual al valor de 2023.
    
    4) No se reancla ni se normaliza la logística para forzar continuidad en 2024.
    
    5) K es un límite de saturación de proyección, distinto de K de anticuerpos.
    
    6) No se realizan ajustes, interpolaciones, redondeos ni integración con EDO.

"""
from dataclasses import dataclass  # Permite definir contenedores separados para entradas y resultados
import numpy as np                 # Importar numpy
from numpy.typing import NDArray   # Permite utilizar areglos

# Resultados históricos y funciones usadas cuando no se suministran entradas.
from .transmission import TransmissionParameters, calculate_transmission
from .progression import ProgressionParameters, calculate_progression

# Archivo de procedencia; esta cadena no abre ni ejecuta MATLAB.
MATLAB_SOURCE = "9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m"

# Correspondencia de nombres; las incidencias no se convierten en beta (esto se hace en cada modelo).
MATLAB_SERIES_NAMES = {
    "incidence_f": "beta_f", "incidence_m": "beta_m",
    "PL": "PL", "PH": "PH", "PrC": "PrC",
}

SERIES_NAMES = ("incidence_f", "incidence_m", "PL", "PH", "PrC") # Identifica las cinco series requeridas en las operaciones posteriores.

# Límite superior (K): Nivel máximo o nivel de saturación permitido.
# Velocidad de crecimiento (r): Controla la velocidad con la que la curva logística se aproxima al nivel de saturación K.
#                               - Unidades: año^(-1)
#                               - Valores pequeños de r producen una transición más gradual, mientras que valores grandes producen una transición más rápida.
#                               - r controla la velocidad de cirecimeinto
#                                   Si r = 0.1; Entonces la curva crece lentamente.
#                                   Si r = 1;   Entonces la curva crece rapidamente.
#                               - Se supone una transición más rápida para las tasas efectivas de transmisión del HPV (Betas) y 
#                                 una transición más gradual para las tasas de progresión.
# Froma: "Parametro": (Saturación (K), Velocidad de crecimiento (r))
_ORIGINAL_SETTINGS = {
    # Límite de saturación (K): Se permite un crecimiento hasta 1.5 veces el máximo observado (50 % por encima del máximo).
    # Velocidad de crecimiento (r): Supuesta.
    "incidence_f": (1.5, 0.35),
    "incidence_m": (1.5, 0.35),
    # Límite de saturación (K): Se supone un crecimiento futuro más restringido que en la transmisión, debido a que el avance hacia 
    #                           estados sucesivos de la enfermedad representa una transición progresivamente más limitada.
    #                           Por ello, el nivel de saturación se fija en 1.2 veces el máximo observado (20 % por encima del máximo).
    # Velocidad de crecimiento (r): Supuesta.
    "PL": (1.2, 0.20),
    "PH": (1.2, 0.20),
    "PrC": (1.2, 0.15),
}

# t0 - Determina la posición temporal de la transición.
#    - Representa el año alrededor del cual ocurre la mayor velocidad de cambio de la componente logística.
#    - Corresponde al año en el que la componente logística alcanza la mitad del recorrido entre el valor inicial y el nivel de saturación K.
# Ejemplos:
# t0 = 2026 -> transición más temprana
# t0 = 2028 -> escenario utilizado
# t0 = 2032 -> transición más tardía
ORIGINAL_MIDPOINT_YEAR = 2028 # Punto medio de crecimiento
# Se selecciona t0 = 2028 como valor de prueba para que la transición hacia la saturación ocurra relativamente pronto dentro del periodo de proyección 2024-2040.
# Valores menores de t0 desplazan la transición hacia años anteriores, mientras que valores mayores la desplazan hacia años posteriores.

# Años y series de parámetros
@dataclass
class ParameterSeries:
    years: NDArray[np.int64]               # Eje temporal común de las series almacenadas en values.
    values: dict[str, NDArray[np.float64]]

# Parametros de la serie lógistica
@dataclass(frozen=True)
class LogisticParameters:
    baseline: float           # Último valor histórico, correspondiente a 2023 (año^-1).
    K: float                  # Asíntota de la proyección, calculada a partir del máximo histórico (año^-1).
    r: float                  # Controla la rapidez de transición, no es una tasa de progresión clínica (año^-1).
    t0: float                 # Año calendario del punto medio entre baseline y K.
    saturation_factor: float  # Factor usado para obtener K; se conserva para trazabilidad (Adimensional). 


#  Históricos, configuración, proyecciones y concatenación diferenciados.
@dataclass
class ProjectionResult:
    historical: ParameterSeries                 # Conserva por separado los históricos recibidos (2016-2023): Copias exactas de los parámetros recibidos. 
    parameters: dict[str, LogisticParameters]   # Configuración logística utilizada para cada serie.
    projected: ParameterSeries                  # Resultados futuros y su eje temporal (17 años 2024-2040).
    years: NDArray[np.int64]                    # Eje temporal de las series concatenadas (25 años 2016-2040).

    # Series femeninas y masculina completas, respectivamente.
    pf: dict[str, NDArray[np.float64]]
    pm: dict[str, NDArray[np.float64]]



# Verifica alineación/forma; no modifica los valores ni impone límites.
def _check_history(history: ParameterSeries) -> None:
    # Exige los ocho años históricos en su orden original.
    if not np.array_equal(history.years, np.arange(2016,2024)):
        raise ValueError("El histórico debe corresponder a 2016-2023.")

    # Rechaza series faltantes o adicionales.
    if set(history.values) != set(SERIES_NAMES):
        raise ValueError("El histórico debe contener incidence_f, incidence_m, PL, PH y PrC.")

    # Impide aceptar matrices o series con otra longitud.
    for name in SERIES_NAMES:
        if np.asarray(history.values[name]).shape != (8,):
            raise ValueError(f"{name} debe ser un vector de ocho valores.")

# Reúne copias de los cinco históricos sin modificar los módulos previos.
def historical_parameters(
    transmission: TransmissionParameters | None = None,
    progression: ProgressionParameters | None = None,
) -> ParameterSeries:
    # Solo utiliza cálculos predeterminados cuando no se reciben resultados.
    if transmission is None:
        transmission = calculate_transmission()
    if progression is None:
        progression = calculate_progression()

    # Comprueba que ambos módulos describan el mismo periodo histórico.
    if not np.array_equal(transmission.years, np.arange(2016,2024)):
        raise ValueError("Transmisión debe usar el eje 2016-2023.")
    if not np.array_equal(progression.years, np.arange(2016,2024)):
        raise ValueError("Progresión debe usar el eje 2016-2023.")

    # Copia incidencias normalizadas y cocientes de progresión ya calculados.
    values = {
        "incidence_f": np.array(transmission.pf["incidence_f"],copy=True),
        "incidence_m": np.array(transmission.pm["incidence_m"],copy=True),
        **{name:np.array(progression.pf[name],copy=True) for name in ("PL","PH","PrC")},
    }

    # Copia también los años y valida la estructura reunida.
    result = ParameterSeries(transmission.years.copy(),values)
    _check_history(result)

    return result

# Último valor de 2023, límites factor*max(histórico), r y t0 originales.
def original_logistic_parameters(
    history: ParameterSeries | None = None, *, settings=None, midpoint_years=None,
) -> dict[str, LogisticParameters]:
    # Recupera históricos predeterminados únicamente si no se suministran.
    if history is None:
        history = historical_parameters()
    _check_history(history)

    # Construye una configuración independiente para cada serie.
    return {
        name:LogisticParameters(
            
            baseline=float(history.values[name][-1]),                                       # El índice -1 selecciona 2023, dado el eje previamente validado.
            K=float(factor*np.max(history.values[name])),                                   # El límite depende del máximo de los ocho valores históricos.
            r=r,                                                                            # Conserva la velocidad suministrada para esta serie.
            t0=ORIGINAL_MIDPOINT_YEAR if midpoint_years is None else midpoint_years[name],  # Utiliza 2028 o el punto medio explícito del escenario.
            saturation_factor=factor,                                                       # Registra el factor, aunque la evaluación posterior utiliza K.
        )
        for name,(factor,r) in (_ORIGINAL_SETTINGS if settings is None else settings).items()
    }

# Curva logistica:
#                   K - y0
# y(t) = y0 + ------------------
#              1+ exp[-r(t-t0)]
def logistic_projection(years, parameters: LogisticParameters) -> NDArray[np.float64]:
    years = np.asarray(years) # Permite evaluar todos los años recibidos mediante operaciones vectorizadas.

    # Interpola logísticamente entre la asíntota inferior baseline y la superior K.
    return parameters.baseline + (parameters.K-parameters.baseline) / (
        1 + np.exp(-parameters.r*(years-parameters.t0))
    )

#  Proyecta 2024-2040 y concatena ocho históricos y 17 futuros(Proyectados)
def calculate_projections(
    history: ParameterSeries | None = None,
    parameters: dict[str, LogisticParameters] | None = None,
) -> ProjectionResult:
    # Si faltan históricos, los obtiene mediante los módulos anteriores.
    if history is None:
        history = historical_parameters()
    _check_history(history)

    # Construye configuraciones originales solo cuando no se reciben otras.
    if parameters is None:
        parameters = original_logistic_parameters(history)

    # Exige una configuración para cada una de las cinco series.
    if set(parameters) != set(SERIES_NAMES):
        raise ValueError("Se requieren parámetros logísticos para las cinco series.")

    # Conserva copias de los históricos sin reemplazarlos por la curva logística.
    historical = ParameterSeries(
        history.years.copy(),
        {name:np.array(history.values[name],copy=True) for name in SERIES_NAMES},
    )

    # Años futuros: 2024 incluido y 2041 excluido.
    years_future = np.arange(2024,2041,dtype=np.int64)

    # Evalúa una curva por serie para los 17 años futuros.
    future = {
        name:logistic_projection(years_future,parameters[name]) for name in SERIES_NAMES
    }

    # Une los históricos intactos con sus respectivas proyecciones.
    complete = {
        name:np.concatenate((historical.values[name],future[name])) for name in SERIES_NAMES
    }

    # Concatenación literal: beta.f' + proyec.incidence_f, etc. Arrays Python 1-D.
    # Separa resultados femeninos y masculinos y conserva la configuración utilizada.
    return ProjectionResult(
        historical,parameters.copy(),ParameterSeries(years_future,future),
        np.arange(2016,2041,dtype=np.int64),
        {name:complete[name] for name in ("incidence_f","PL","PH","PrC")},
        {"incidence_m":complete["incidence_m"]},
    )

# # END # #