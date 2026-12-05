"""
    SBS - 21/10/2026-27/10/2026

    Datos migrados de: 9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m
    Fecha de ediciòn del Script original en MATLAB: 10/09/2026

    Cconservar los conteos históricos, calcular la progresión efectiva y construir 
    CIs centrales de 2016.

    SUPUESTOS: 
    1 - PL, PH y PrC se calculan mediante cocientes de casos nuevos anuales
        de etapas consecutivas: HPV -> LSIL, LSIL -> HSIL y HSIL -> CC.
        Se adoptan como coeficientes efectivos de progresión poblacional
        promedio bajo un supuesto explícito de modelado. Los cocientes son
        matemáticamente adimensionales y se interpretan operacionalmente como
        tasas anuales (año⁻¹) para un intervalo de referencia de un año.
        No representan probabilidades individuales ni tasas estimadas mediante
        seguimiento longitudinal. Pueden superar 1 y no se restringen al
        intervalo [0,1]; no se ajusta la pandemia ni el subregistro.
    2 - Para 2016 no se dispone del conteo de CC: se reconstruye con incidencia 6.08
        por 100 000 y round de MATLAB (empates alejándose de cero).
    3 - Las CIs de LSIL/HSIL/CC se calculan mediante prevalencias
        HPV16, no a partir de estos cocientes de incidencia.
    
    4 - Las proyecciones 2024-2040 son escenarios construidos mediante los
        supuestos existentes de la parametrización, no observaciones futuras.

    Referencias Datos: 
        - Nuevos casos en México (Insidencia) de HPV, LSIL, HSIL y CC
            - 2016: SICAM                  - R344 & R341
            - 2017-2023:  Articulo (SICAM) - R442
        - Tasa de casos CC en 2016         - R448
        - Tasas de regresión               - R451 

"""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from hpv.utils.numerics import matlab_round as _matlab_round  # Compatibility alias → Reutiliza la operación compartida, conservando el nombre interno anterior.

from .transmission import (
    original_observations as transmission_observations,
)

MATLAB_SOURCE = "9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m"
SCALE_100K = 1e5  # Escala de presentación/conversión.

# Nuevos casos en México (Insidencia)
# 2016: SICAM R344 & R341
# 2017-2023:  Articulo sobre datos del SICAM R442
_OBSERVED_COUNTS = {
    "casos_LSIL": (
        10798,  # 2016
        35321,  # 2017
        32592,  # 2018
        34019,  # 2019
        15929,  # 2020
        26044,  # 2021
        32140,  # 2022
        33705,  # 2023
    ),
    "casos_HSIL": (
        4317,  # 2016
        4052,  # 2017
        3865,  # 2018
        4609,  # 2019
        2231,  # 2020
        3745,  # 2021
        5015,  # 2022
        5325,  # 2023
    ),
    "casos_CC": (
        # 2016 → no se dispone con el numero de casos
        2544,  # 2017
        3043,  # 2018
        3203,  # 2019
        2246,  # 2020
        2950,  # 2021
        3979,  # 2022
        4133,  # 2023
    ),
}

# Preparación contenedores de población, conteos y referencia 
# de incidencia de 2016 
@dataclass
class ProgressionObservations:
    """
    NOTAS

        Población SICAM: HPV, LSIL, HSIL: ocho años, 2016-2023.
        CC observado: siete años, 2017-2023.
        tasa_CC_2016: incidencia conocida R448, casos/100 000/año;

    """
    years: NDArray[np.int64]
    cc_years: NDArray[np.int64]
    Pob_F: NDArray[np.int64]
    casos_HPV_f: NDArray[np.int64]
    casos_LSIL: NDArray[np.int64]
    casos_HSIL: NDArray[np.int64]
    casos_CC: NDArray[np.int64]
    tasa_CC_2016: float = 6.08  # R448

# Conteo reconstruido y serie completa, separados de observaciones.
@dataclass
class CancerReconstruction:
    """"""
    tasa_CC_2016: float
    casos_CC_2016: float
    casos_CC_completo: NDArray[np.float64]

# PL/PH/PrC: ocho tasas históricas; rL/rH: tasas fijas de regresión [año^-1].
@dataclass
class ProgressionParameters:
    years: NDArray[np.int64]
    reconstructed: CancerReconstruction
    pf: dict[str, float | NDArray[np.float64]]
    tasa: dict[str, NDArray[np.float64]]




def original_observations() -> ProgressionObservations:
    # Recupera la misma fuente de población y HPV utilizada por transmisión.
    shared = transmission_observations()

    # Construye entradas nuevas, conservando los ejes temporales diferentes.
    return ProgressionObservations(
        years=shared.years.copy(),
        cc_years=np.arange(2017, 2024, dtype=np.int64),
        Pob_F=shared.Pob_F.copy(),
        casos_HPV_f=shared.casos_HPV_f.copy(),
        **{name: np.array(values, dtype=np.int64)
           for name, values in _OBSERVED_COUNTS.items()},
    )

# Calcular tasas de progresión y establecer tasas fijas de regreción (R451):
#         PL          PH         PrC
#        --->        --->        --->  
# HPV_f        LSIL        HSIL       CC
#        <---        <--- 
#         rI          rL 
# → ¿Normalizar? - No. - Unidades: año^(-1).
def calculate_progression(
    observed: ProgressionObservations | None = None, *, rL=0.32, rH=0.22,
) -> ProgressionParameters:

    # Si no se proporcionan entradas, utiliza las originales.
    if observed is None:
        observed = original_observations()

    # Comprueba los periodos implementados y las longitudes de las series.
    if not np.array_equal(observed.years, np.arange(2016, 2024)):
        raise ValueError("El eje de progresión histórica debe ser 2016-2023.")
    if not np.array_equal(observed.cc_years, np.arange(2017, 2024)):
        raise ValueError("El eje de CC observado debe ser 2017-2023.")
    for name in ("Pob_F", "casos_HPV_f", "casos_LSIL", "casos_HSIL", "casos_CC"):
        length = 7 if name == "casos_CC" else 8
        if np.asarray(getattr(observed, name)).shape != (length,):
            raise ValueError(f"{name} debe tener {length} valores en una dimensión.")

    # Paso 1: HPV_f -> LSIL; cociente de casos nuevos del mismo año.
    PL = observed.casos_LSIL / observed.casos_HPV_f

    # Paso 2: LSIL -> HSIL.
    PH = observed.casos_HSIL / observed.casos_LSIL

    # Paso 3: CC 2016, incidencia conocida 6.08 por 100,000 mujeres/año.
    cc2016 = _matlab_round(observed.tasa_CC_2016 * observed.Pob_F[0] / SCALE_100K)

    # Paso 4: primero el conteo reconstruido; luego los observados 2017-2023.
    complete = np.concatenate(([cc2016], observed.casos_CC))

    # Paso 5: incidencia poblacional para presentación.
    tasa_cc = complete / observed.Pob_F * SCALE_100K

    # Paso 6: HSIL -> CC.
    PrC = complete / observed.casos_HSIL

    pf = {
        "PL": PL, "PH": PH, "PrC": PrC,
        "rL": rL,  
        "rH": rH,  
    }

    # Mantiene identificados el dato reconstruido, los parámetros y la incidencia poblacional.
    return ProgressionParameters(
        observed.years.copy(),
        CancerReconstruction(observed.tasa_CC_2016, cc2016, complete),
        pf, {"CC": tasa_cc},
    )


# Para A2 K&K Mx2022 
# Solo PrC, K&K no consideran etadios intermedios por tanto tampoco regresiones de las mismas.
def extract_a2_2022(result: ProgressionParameters) -> dict[str, dict[str, float]]:
    # Selecciona la primera coincidencia de 2022 y devuelve un escalar Python.
    index = int(np.flatnonzero(result.years == 2022)[0])
    return {"A2_2022_pf": {"PrC": float(result.pf["PrC"][index])}} 

# # END # #
# Compatibilidad de importación; la implementación reside únicamente en initial_conditions.
from .initial_conditions import InitialConditions as ProgressionInitialConditions, calculate_initial_conditions
