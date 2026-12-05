"""Progresión histórica de VPH de la carpeta 9, sin correcciones científicas.

Fuente: 9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m.
Snapshot íntegro y referencias: tests/fixtures/demography.
Se mantienen separadas observaciones, reconstrucción, tasas y condiciones
iniciales. Se reutilizan los casos HPV y la población SICAM de transmission;
no se sustituyen por las poblaciones del módulo demográfico.

Hipótesis original: cocientes de casos anuales como tasas efectivas de
progresión en año^-1. Los cocientes de conteos son adimensionales; su uso como
tasas anuales corresponde al supuesto de estimación adoptado. No se limita PL,
PH o PrC al intervalo [0,1], ni se ajusta la pandemia ni el subregistro.

Para 2016 no se dispone del conteo de CC: se reconstruye con incidencia 6.08
por 100 000 y round de MATLAB (empates alejándose de cero).
Las condiciones iniciales de LSIL/HSIL/CC se calculan mediante prevalencias
HPV16, no a partir de estos cocientes de incidencia.
No se implementan proyecciones, pérdida de inmunidad ni transformación Tr0.
No se leen .mat ni se escriben archivos durante el cálculo.
"""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .demography import DemographyParameters, calculate_demography
from .transmission import (
    TransmissionParameters, calculate_transmission, original_observations as transmission_observations,
)

MATLAB_SOURCE = "9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m"
SCALE_100K = 1e5  # escala100milH; sólo escala de presentación/conversión.

# Conteos originales. No se incorpora CC de 2016 entre los datos observados.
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

@dataclass
class ProgressionObservations:
    """Datos originales, con ejes explícitos.

    Población SICAM, HPV, LSIL, HSIL: ocho años, 2016-2023.
    CC observado: siete años, 2017-2023.
    tasa_CC_2016: incidencia conocida según el original, casos/100 000/año;
    el conteo correspondiente aún no está reconstruido.
    """
    years: NDArray[np.int64]
    cc_years: NDArray[np.int64]
    Pob_F: NDArray[np.int64]
    casos_HPV_f: NDArray[np.int64]
    casos_LSIL: NDArray[np.int64]
    casos_HSIL: NDArray[np.int64]
    casos_CC: NDArray[np.int64]
    tasa_CC_2016: float = 6.08

@dataclass
class CancerReconstruction:
    """Conteo reconstruido y serie completa, separados de observaciones."""
    tasa_CC_2016: float
    casos_CC_2016: float
    casos_CC_completo: NDArray[np.float64]

@dataclass
class ProgressionParameters:
    """PL/PH/PrC: ocho tasas históricas; rL/rH: tasas fijas de regresión.

    Se interpretan como año^-1 según MATLAB. tasa.CC conserva la incidencia
    poblacional por 100 000/año. No contiene las proyecciones 2024-2040.
    """
    years: NDArray[np.int64]
    reconstructed: CancerReconstruction
    pf: dict[str, float | NDArray[np.float64]]
    tasa: dict[str, NDArray[np.float64]]

@dataclass
class ProgressionInitialConditions:
    """Condiciones iniciales 2016, independientes de los cocientes anuales.

    pf y pm contienen fracciones de población, con nombres MATLAB.
    CI sigue el orden Compartimento y CI_100mil aplica round(CI*1e5, 2).
    """
    year: int
    pf: dict[str, float]
    pm: dict[str, float]
    Compartimento: tuple[str, ...]
    CI: NDArray[np.float64]
    CI_100mil: NDArray[np.float64]

def _matlab_round(values, decimals: int = 0):
    """Redondeo al más próximo, con empates alejándose de cero."""
    scale = 10.0 ** decimals
    scaled = np.asarray(values) * scale
    result = np.sign(scaled) * np.floor(np.abs(scaled) + 0.5) / scale
    return float(result) if result.ndim == 0 else result

def original_observations() -> ProgressionObservations:
    """Copias de observaciones; HPV y población comparten la fuente SICAM."""
    shared = transmission_observations()
    return ProgressionObservations(
        years=shared.years.copy(),
        cc_years=np.arange(2017, 2024, dtype=np.int64),
        Pob_F=shared.Pob_F.copy(),
        casos_HPV_f=shared.casos_HPV_f.copy(),
        **{name: np.array(values, dtype=np.int64)
           for name, values in _OBSERVED_COUNTS.items()},
    )

def calculate_progression(
    observed: ProgressionObservations | None = None, *, rL=0.32, rH=0.22,
) -> ProgressionParameters:
    """Reproduce PL, PH, reconstrucción de CC, incidencia y PrC originales.

    No redondea las tasas ni introduce filtros o límites epidemiológicos.
    Las comprobaciones de eje/forma evitan cambiar accidentalmente los años
    y el broadcasting, sin alterar los valores suministrados.
    """
    if observed is None:
        observed = original_observations()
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

    # Tasas anuales de regresión de lesiones por HPV 2016 -> R451.
    pf = {
        "PL": PL, "PH": PH, "PrC": PrC,
        "rL": rL,  # Regresión de LSIL a I [año^-1]. No normalizar.
        "rH": rH,  # Regresión de HSIL a LSIL [año^-1]. No normalizar.
    }
    return ProgressionParameters(
        observed.years.copy(),
        CancerReconstruction(observed.tasa_CC_2016, cc2016, complete),
        pf, {"CC": tasa_cc},
    )

def calculate_initial_conditions(
    demography: DemographyParameters | None = None,
    transmission: TransmissionParameters | None = None, *,
    hpv16_L=0.119, prevalence_L=0.05280, hpv16_H=0.312,
    prevalence_H=0.00230, hpv16_C=0.530, prevalence_C_100k=60,
) -> ProgressionInitialConditions:
    """Construye las CI de 2016 con las prevalencias originales HPV16.

    N0 y vacunación proceden de demography; infección de transmission.
    No usa PL/PH/PrC ni crea dependencias con el modelo Tr0.
    Las restas de susceptibles siguen el orden de operaciones MATLAB.
    """
    if demography is None:
        demography = calculate_demography()
    if transmission is None:
        transmission = calculate_transmission()

    # Prevalencias originales, no incidencias ni probabilidades de progresión.
    pf = {
        "CI_If": float(transmission.pf["CI_If"]),  # R521.
        # HPV16 en LSIL: 11.9 % (10.2-13.7), R521; LSIL general 5.28 %, R522.
        "CI_L": hpv16_L * prevalence_L,
        # HPV16 en HSIL: 31.2 % (25.7-37.2), R521; HSIL general 0.23 %, R522.
        "CI_H": hpv16_H * prevalence_H,
        # HPV16 en CC: 53 % (51-55), R521; CC 60/100,000, R520.
        "CI_C": (hpv16_C * prevalence_C_100k) / SCALE_100K,
        # Cohorte 15 años de 2016 × cobertura completa 2012: 83 %, R521.
        "CI_Vf": float(demography.pf["CI_Vf"]),
    }
    pm = {
        "CI_Im": float(transmission.pm["CI_Im"]),  # 5 %; R523 - Mundial.
        "CI_Vm": float(demography.pm["CI_Vm"]),
    }
    pf["CI_Sf"] = (
        demography.pf["N0F"] - pf["CI_Vf"] - pf["CI_If"]
        - pf["CI_L"] - pf["CI_H"] - pf["CI_C"]
    )
    pm["CI_Sm"] = demography.pm["N0M"] - pm["CI_Vm"] - pm["CI_Im"]
    female = np.array([
        pf["CI_Sf"], pf["CI_Vf"], pf["CI_If"], pf["CI_L"], pf["CI_H"], pf["CI_C"],
    ])
    male = np.array([pm["CI_Sm"], pm["CI_Vm"], pm["CI_Im"]])
    # Verificaciones originales de suma, tolerancia 1e-6; no añadir recortes.
    tol = 1e-6
    assert abs(np.sum(female) - demography.pf["N0F"]) < tol, (
        "Las condiciones iniciales femeninas no suman N0F."
    )
    assert abs(np.sum(male) - demography.pm["N0M"]) < tol, (
        "Las condiciones iniciales masculinas no suman N0M."
    )
    compartments = ("Sf", "Vf", "If", "L", "H", "C", "Sm", "Vm", "Im")
    ci = np.concatenate((female, male))
    return ProgressionInitialConditions(
        2016, pf, pm, compartments, ci, _matlab_round(ci * SCALE_100K, 2),
    )

def extract_a2_2022(result: ProgressionParameters) -> dict[str, dict[str, float]]:
    """Único campo de progresión exportado por MATLAB a A2: PrC de 2022.

    PL, PH y rL/rH no se añaden a la extracción A2 porque el original no lo hace.
    """
    index = int(np.flatnonzero(result.years == 2022)[0])
    return {"A2_2022_pf": {"PrC": float(result.pf["PrC"][index])}}
