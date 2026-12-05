"""
    SBS - 27/10/2026-28/10/2026
    CIs centrales revisadas de 2016.

    → ¿Normalizar? - Si.
    → Simulación: ci
    → Presentación: _matlab_round(ci * SCALE_100K, 2)

    - Referencias
        - f - Vf - Cohorte 15 años de 2016 * cobertura completa 2012: 83%, R521.
            - If - Mujeres infectadas: [2.4% (IC 95%: 2.1–2.8)]-  R521.
            - L  - HPV16 en LSIL: 11.9% (10.2-13.7), R521; LSIL general 5.28%, R522.
            - H  - HPV16 en HSIL: 31.2% (25.7-37.2), R521; HSIL general 0.23%, R522.
            - C  - HPV16 en CC: 53% (51-55), R521; CC 60/100,000, R520.
            
    - m - Im - Hombres infectados: [5.0% (IC 95%: 4.0–7.0)] - R523 (Mundial)
        - Vm - Vacunación masculina no introducida hasta 2025 - (BUSCAR REFERENCIA)

    NOTA: N_z es la población total, por tanto, los susceptibles (S_z) son:
          S_z = N_z-(V_z+I_z+Demas compartimentos)

"""

from dataclasses import dataclass                            # Permite definir contenedores separados para entradas y resultados
import numpy as np                                           # Importar numpy
from numpy.typing import NDArray                             # Permite utilizar areglos
from hpv.utils.numerics import matlab_round as _matlab_round # Reutiliza la regla de redondeo compatible con el procedimiento MATLAB.

# Reutiliza resultados demográficos e infección, sin transcribir sus entradas aquí.
# Tras el traslado, la infección es entrada explícita y demografía aporta escalas y conteos.
from .demography import (
    DemographyInputs, DemographyParameters, calculate_demography, original_inputs,
    COHORT_WIDTH, SCALE_100K,
)

# SUPUESTO: Para 2016 las niñas vacunadas a los 11 años tendran 15 
#           por lo que este valor puede utilizarse como CI de Vf en 2016.
COVERAGE_2012 = 0.83  # Cobertura completa en 2012: 83% - R521.

# Almacena las CIs calculadas (2016).
@dataclass
class InitialConditions:
    year: int
    pf: dict[str, float]
    pm: dict[str, float]
    Compartimento: tuple[str, ...]
    CI: NDArray[np.float64]
    CI_100mil: NDArray[np.float64]     # Escala redondeada para presentar los estados, no para sustituir el vector normalizado.

# Construye las CI de 2016 con las prevalencias originales HPV16.
def calculate_initial_conditions(
    demography: DemographyParameters | None = None,
    *, demographic_inputs: DemographyInputs | None = None,
    cohort_width: float = COHORT_WIDTH, coverage: float = COVERAGE_2012,
    initial_male_vaccinated: float = 0, 
    # Infeccion activa, acotado a HPV 16 → Prevalencia:
    CI_If: float = 0.024, # Mujeres infectadas: [2.4 % (IC 95 %: 2.1–2.8)] - R521
    CI_Im: float = 0.05,  # Mujeres infectadas: [2.4 % (IC 95 %: 2.1–2.8)] - R523 (Mundial)
    # Lesiones cervicales positivas a HPV 16:
    hpv16_L=0.119,        # HPV 16 en LSIL: 11.9 % (IC 95 %: 10.2–13.7) - R521
    prevalence_L=0.05280, # LSIL general: 5.28% - R522 
    hpv16_H=0.312,        # HPV 16 en HSIL: 31.2 % (IC 95 %: 25.7–37.2) - R521
    prevalence_H=0.00230, # HSIL general: 0.23% - R522 
    # CC positivo a HPV 16:
    hpv16_C=0.530,        # PV 16 en CC: 53% (IC 95 %: 51.0–55.0) - R521
    prevalence_C_100k=60, # HSIL general: 0.23% - R522
) -> InitialConditions:
    # N0_z procede de demography.
    
    # Utiliza los resultados recibidos; solo calcula referencias originales si se omiten.
    if demographic_inputs is None:
        if demography is not None:
            raise ValueError("Supply demographic_inputs with current scenario counts when passing demography.")
        demographic_inputs = original_inputs()
    if demography is None:
        demography = calculate_demography(demographic_inputs, cohort_width=cohort_width)
    pob = demographic_inputs.pob
    # Las prevalencias de infección se reciben directamente; no proceden del bloque de incidencias.

    # Cohorte femenina de 15 años en 2016, vacunada en 2012: 83% - R521.
    f15 = pob["P15_19_f"][0] / cohort_width
    vaccinated_f = (f15 / pob["Nf_datos"][0]) * coverage
    vaccinated_m = initial_male_vaccinated  # Vacunación masculina no introducida hasta 2025.

    # Prevalencias originales, no incidencias ni probabilidades de progresión.
    # Infección activa, acotado a HPV 16: 2.4 % (IC 95 % 2.1-2.8). R521.
    # 5.0 % (IC 95 % 4.0-7.0). R523 - Mundial.
    pf = {
        "CI_If": float(CI_If),                              # Mujeres infectadas: [2.4 % (IC 95 %: 2.1–2.8)] - R521.
        "CI_L": hpv16_L * prevalence_L,                     # HPV16 en LSIL: 11.9 % (10.2-13.7), R521; LSIL general 5.28 %, R522.
        "CI_H": hpv16_H * prevalence_H,                     # HPV16 en HSIL: 31.2 % (25.7-37.2), R521; HSIL general 0.23 %, R522.
        "CI_C": (hpv16_C * prevalence_C_100k) / SCALE_100K, # HPV16 en CC: 53 % (51-55), R521; CC 60/100,000, R520.
        "CI_Vf": float(vaccinated_f),                       # Cohorte 15 años de 2016 × cobertura completa 2012: 83 %, R521.
    }
    pm = {
        "CI_Im": float(CI_Im),                              # Hombres infectados: [5.0 % (IC 95 %: 4.0–7.0)] - R523 (Mundial)
        "CI_Vm": float(vaccinated_m),                       # Vacunación masculina no introducida hasta 2025.
    }

    # Susceptibles como residuo de la población nominal.
    pf["CI_Sf"] = demography.pf["N0F"] - pf["CI_Vf"] - pf["CI_If"] - pf["CI_L"] - pf["CI_H"] - pf["CI_C"]
    pm["CI_Sm"] = demography.pm["N0M"] - pm["CI_Vm"] - pm["CI_Im"]

    # Fija el orden de los estados femeninos y masculinos.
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

    # Construye el vector central; cada modelo adapta después sus propios compartimentos.
    compartments = ("Sf", "Vf", "If", "L", "H", "C", "Sm", "Vm", "Im")
    ci = np.concatenate((female, male))
    # → ¿Normalizar? - Si.
    # → Simulación: ci
    # → Presentación: _matlab_round(ci * SCALE_100K, 2)


    # Conserva el vector normalizado y genera aparte su presentación redondeada.
    return InitialConditions(
        2016, pf, pm, compartments, ci, _matlab_round(ci * SCALE_100K, 2),
    )

# Alias de importación histórica; no crea otra clase ni duplica cálculos.
ProgressionInitialConditions = InitialConditions

# # END # #