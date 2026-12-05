"""
    SBS - 21/10/2026-28/10/2026

    INCIDENCIAS HISTÓRICAS DE LA PARAMETRIZACIÓN REVISADA
     
    Calcula las incidencias históricas normalizadas de HPV en mujeres y hombres 
    para el periodo para 2016–2023, utilizando los casos registrados (SICAM).
    
    La incidencia femenina se calcula a partir de los casos reportados, mientras que 
    los casos masculinos se estiman suponiendo que representan 1.35 veces los casos 
    femeninos. Con estos valores se obtienen las incidencias por cada 100,000 habitantes y 
    sus equivalentes normalizados.

    También reúne los parámetros de recuperación femenina y masculina, así como la eficacia 
    de la vacuna, conservando sus valores originales.

    Finalmente, permite extraer los parámetros correspondientes a 2022 para su utilización 
    en los modelos epidemiológicos.

    Original: 9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m.

    Referencias Datos: 
    - Nuevos casos de mujeres (f) en México (Insidencia) de HPV, LSIL, HSIL y CC
        - 2016: SICAM                  - R344 & R341
        - 2017-2023:  Articulo (SICAM) - R442
    - Los casos de HPV en hombre (m) :
      → 1.2–1.5 hombres se infectan por cada mujer infectada - R447, R484 y R485

    NOTAS: 
    1) Comentarios y referencias completos: snapshot en tests/fixtures/demography.
    2) No estima coeficientes de transmisión beta dado que se calculara en cada modelo. 
    3) Tampoco construye CIs ni proyecciones.

    4) Los casos masculinos NO son observaciones: se estiman mediante mean([1.2 1.5]) [R447, R484 y R485].

"""
from dataclasses import dataclass  # Permite definir contenedores separados para entradas y resultados
import numpy as np                 # Importar numpy
from numpy.typing import NDArray   # Permite utilizar areglos


MATLAB_SOURCE = "9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m"  # Identifica la fuente; esta cadena no abre ni ejecuta el archivo MATLAB.
MATLAB_INCIDENCE_NAMES = {"incidence_f": "beta_f", "incidence_m": "beta_m"} # Traduce nombres para compatibilidad; no transforma incidencias en coeficientes beta.

SCALE_100K = 1e5  # Escala: 100,000 habitantes.

# Datos SICAM originales. Casos nuevos observados en mujeres:
#     -    2016   - R344 y R341; 
#     - 2017-2023 - R442.
_OBSERVED_COUNTS = {
    # Personas: denominador de la incidencia femenina de cada año.
    "Pob_F": (
        22604760,  # 2016
        22906326,  # 2017
        23203138,  # 2018
        23485575,  # 2019
        23738279,  # 2020
        23957350,  # 2021
        24168619,  # 2022
        24380849,  # 2023
    ),

    # Personas: denominador de la incidencia masculina estimada de cada año.
    "Pob_M": (
        20821319,  # 2016
        21118686,  # 2017
        21439364,  # 2018
        21772805,  # 2019
        22027835,  # 2020
        22239878,  # 2021
        22514043,  # 2022
        22773100,  # 2023
    ),

    # Casos nuevos femeninos e HPV registrados durante cada año.
    "casos_HPV_f": (
        27319,  # 2016
        22360,  # 2017
        18316,  # 2018
        22393,  # 2019
        6686,  # 2020
        10349,  # 2021
        14118,  # 2022
        15900,  # 2023
    ),
}

# Entradas observadas (2016-2023) separadas de las estimaciones masculinas.
@dataclass
class TransmissionObservations:
    years: NDArray[np.int64]       # Ocho años (2016-2023)
    Pob_F: NDArray[np.int64]       # Personas de referencia SICAM
    Pob_M: NDArray[np.int64]       # Personas de referencia SICAM
    casos_HPV_f: NDArray[np.int64] # Casos nuevos anuales.

# Supuesto masculino y conteos estimados, no observaciones.
@dataclass
class TransmissionEstimates:
    factor_HPV_m: float               # Multiplicador adimensional aplicado a los casos femeninos.
    casos_HPV_m: NDArray[np.float64]  # Conteos anuales estimados; pueden contener valores no enteros.

# Parámetros fijos y resultados históricos, sin proyecciones 
# Unidades: [año^-1], excepto tasa.HPV_f/m: casos/100,000/año.
@dataclass
class TransmissionParameters:
    years: NDArray[np.int64]

    estimated: TransmissionEstimates           # Conserva por separado la estimación masculina y su supuesto.
    tasa: dict[str, NDArray[np.float64]]       # Incidencias expresadas por 100,000 para interpretación y presentación.
    pf: dict[str, float | NDArray[np.float64]] # Recuperación femenina e incidencia femenina normalizada.
    pm: dict[str, float | NDArray[np.float64]] # Recuperaciones masculinas e incidencia masculina normalizada.
    pV: dict[str, float]                       # Eficacia vacunal, sin convertirla a porcentaje.

# Recupera copias independientes de las poblaciones y los casos femeninos originales.
# Copias independientes de las tres series originales SICAM.
def original_observations() -> TransmissionObservations:
    return TransmissionObservations(
        
        years=np.arange(2016, 2024, dtype=np.int64), # Ocho años históricos.

        # Construye un arreglo nuevo para cada serie suministrada.
        **{name: np.array(values, dtype=np.int64)
           for name, values in _OBSERVED_COUNTS.items()},
    )

# Calcula incidencias históricas y reúne las constantes de recuperación y eficacia.
#  - Reproduce la estimación 2016-2023 sin ajustar datos ni hipótesis.
#  - Las verificaciones de forma y eje evitan broadcasting involuntario.
#  - No se imponen límites epidemiológicos ni se suaviza el descenso de 2020.
def calculate_transmission(
    observed: TransmissionObservations | None = None, *,
    male_factors=(1.2, 1.5), gammaf=0.72, gammam=1.36, gammamR=1.63,
    gammamL=1.17, eV=0.93,
) -> TransmissionParameters:
    # Utiliza las entradas recibidas; recupera las originales solo si se omiten.
    if observed is None:
        observed = original_observations()

    # Exige el periodo histórico completo y su orden original.
    if not np.array_equal(observed.years, np.arange(2016, 2024)):
        raise ValueError("El eje de transmisión histórica debe ser 2016-2023.")

    # Comprueba que cada entrada sea un vector de ocho valores.
    for name in _OBSERVED_COUNTS:
        if np.asarray(getattr(observed, name)).shape != (8,):
            raise ValueError(f"{name} debe tener ocho valores en una dimensión.")

    # Paso 1: casos nuevos de HPV femenino por cada 100,000 mujeres y año.
    tasa_f = observed.casos_HPV_f / observed.Pob_F * SCALE_100K

    # Paso 2: se estima que los casos masculinos son 1.35 veces los femeninos.
    # El valor 1.35 corresponde a los factores predeterminados; puede variar por escenario.
    factor = float(np.mean(male_factors))
    cases_m = observed.casos_HPV_f * factor
    tasa_m = cases_m / observed.Pob_M * SCALE_100K

    # Paso 3: incidencia normalizada, denominada beta en MATLAB.
    # ¿Normalizar? No.
    incidence_f = tasa_f / SCALE_100K
    incidence_m = tasa_m / SCALE_100K

    # Recuperación de infección por HPV, 2016 [año^-1].
    # Estas constantes se reciben como entradas; no se estiman desde los casos.
    pf = {
        "gammaf": gammaf,
        "incidence_f": incidence_f,
    }
    pm = {
        "gammam": gammam,           # Valor nominal.
        "gammamR": gammamR,         # Aclaramiento Rápido.
        "gammamL": gammamL,         # Aclaramiento Lento.
        "incidence_m": incidence_m,
    }
    pV = {"eV": eV}  # Eficacia de la vacuna 2vHPV, adimensional.

    # Devuelve los resultados sin redondear y copia el eje temporal recibido.
    return TransmissionParameters(
        observed.years.copy(), TransmissionEstimates(factor, cases_m),
        {"HPV_f": tasa_f, "HPV_m": tasa_m}, pf, pm, pV,
    )

# Para A2 K&K Mx 2022: Selecciona las incidencias de 2022 y las constantes de recuperación.
def extract_a2_2022(result: TransmissionParameters) -> dict[str, dict[str, float]]:
    index = int(np.flatnonzero(result.years == 2022)[0]) # Localiza la primera posición correspondiente a 2022.

    # Convierte los valores seleccionados a escalares, sin redondearlos.
    return {
        "A2_2022_pf": {
            "gammaf": float(result.pf["gammaf"]),
            "incidence_f": float(result.pf["incidence_f"][index]),
        },
        "A2_2022_pm": {
            "gammam": float(result.pm["gammam"]),
            "gammamR": float(result.pm["gammamR"]),
            "gammamL": float(result.pm["gammamL"]),
            "incidence_m": float(result.pm["incidence_m"][index]),
        },
    }


# Reproduce los nombres de salida MATLAB sin recalibrar ni modificar las incidencias.
# Adaptador explícito a nombres MATLAB; no estima beta ni cambia valores.
def extract_a2_2022_matlab(result: TransmissionParameters) -> dict[str, dict[str, float]]:
    canonical = extract_a2_2022(result)

    # Renombra solo las claves reconocidas y conserva los mismos valores.
    return {
        group: {MATLAB_INCIDENCE_NAMES.get(name, name): value for name, value in values.items()}
        for group, values in canonical.items()
    }

# # END # #