"""Demografia original de la parametrizacion revisada MATLAB, sin correcciones.

Fuente: 9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m
SBS: 10/09/2026; cabecera original: MATLAB R2024b.
Los comentarios completos y referencias se preservan en el snapshot de fuente
de tests/fixtures/demography. No se infiere bibliografia ausente.

Los conteos de entrada estan separados de las tasas calculadas. No todas las
entradas de 2016-2040 son observaciones: el original no desglosa la procedencia
anual de los datos futuros. No se interpolan ni proyectan de nuevo.

Hipotesis originales:
- Cohorte anual aproximada por grupo quinquenal / cohort_width.
- A_z: fraccion de poblacion/ano; O_z y mortalidades: ano^-1.
- Multiplicar por 100 000 es presentacion, no renormalizacion de tasas.
- mC y mCAs: cocientes de sumas de 2017-2023, no medias de tasas.
- muC = 4967/40434: muertes anuales / prevalencia de cinco anos.
  Nota original: "Revisar referencia y año de la misma". Datos GLOBOCAN.
- Vacunacion inicial: cohorte femenina de 15 anos de 2016 por cobertura
  completa de 2012 = 83 %, R521. No se aplica eficacia ni waning aqui.
- Se conservan las distintas edades/denominadores de la salida de cancer.

Los nombres de campos MATLAB se mantienen; vectores columna pasan a arrays
1-D en el mismo orden. No hay carga de archivos ni escritura al importar.
"""
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray

MATLAB_SOURCE = "9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m"
SCALE_100K = 1e5  # escala100milH: 100,000 habitantes.
SCALE_SIM = 1  # escalaSim: declarada en MATLAB; no cambia las formulas.
COVERAGE_2012 = 0.83  # Cobertura completa en 2012: 83 %. R521.

# Transcripcion literal de datos con sus comentarios originales.
# Incluye entradas futuras cuya procedencia individual no identifica el script.
_INPUT_COUNTS = {
    "P15_19_m": (
        5856871,  # 2016
        5847759,  # 2017
        5841073,  # 2018
        5830645,  # 2019
        5800500,  # 2020
        5763717,  # 2021
        5763955,  # 2022
        5768790,  # 2023
        5793558,  # 2024
        5800343,  # 2025
        5813325,  # 2026
        5776564,  # 2027
        5755849,  # 2028
        5692954,  # 2029
        5629599,  # 2030
        5572848,  # 2031
        5505660,  # 2032
        5428826,  # 2033
        5387709,  # 2034
        5336976,  # 2035
        5304703,  # 2036
        5271861,  # 2037
        5216848,  # 2038
        5185157,  # 2039
        5137797,  # 2040
    ),
    "Nm_datos": (
        32395433,  # 2016
        32661942,  # 2017
        32963013,  # 2018
        33292562,  # 2019
        33521831,  # 2020
        33697514,  # 2021
        33988771,  # 20222648
        34246138,  # 2023
        34560865,  # 2024
        34807155,  # 2025
        35096359,  # 2026
        35266309,  # 2027
        35564806,  # 2028
        35735993,  # 2029
        35894127,  # 2030
        36071541,  # 2031
        36178277,  # 2032
        36206491,  # 2033
        36338590,  # 2034
        36364730,  # 2035
        36427378,  # 2036
        36384058,  # 2037
        36269244,  # 2038
        36230398,  # 2039
        36160048,  # 2040
    ),
    "P15_19_f": (
        5666681,  # 2016
        5670370,  # 2017
        5665627,  # 2018
        5647119,  # 2019
        5618427,  # 2020
        5589928,  # 2021
        5571193,  # 2022
        5564568,  # 2023
        5564987,  # 2024
        5563771,  # 2025
        5552393,  # 2026
        5525315,  # 2027
        5483373,  # 2028
        5431776,  # 2029
        5374631,  # 2030
        5312014,  # 2031
        5246424,  # 2032
        5186298,  # 2033
        5133152,  # 2034
        5085738,  # 2035
        5049834,  # 2036
        5021076,  # 2037
        4987097,  # 2038
        4945825,  # 2039
        4898899,  # 2040
    ),
    "Nf_datos": (
        33866746,  # 2016
        34153811,  # 2017
        34429935,  # 2018
        34689270,  # 2019
        34920702,  # 2020
        35124131,  # 2021
        35326534,  # 2022
        35530472,  # 2023
        35720978,  # 2024
        35896579,  # 2025
        36056351,  # 2026
        36199898,  # 2027
        36327781,  # 2028
        36440649,  # 2029
        36535010,  # 2030
        36602958,  # 2031
        36641190,  # 2032
        36658003,  # 2033
        36657719,  # 2034
        36639103,  # 2035
        36604349,  # 2036
        36548740,  # 2037
        36468812,  # 2038
        36365690,  # 2039
        36236511,  # 2040
    ),
    "P45_49_m": (
        3455758,  # 2016
        3520792,  # 2017
        3578399,  # 2018
        3631232,  # 2019
        3654698,  # 2020
        3660792,  # 2021
        3660927,  # 2022
        3652673,  # 2023
        3650102,  # 2024
        3649406,  # 2025
        3663616,  # 2026
        3699570,  # 2027
        3772873,  # 2028
        3865470,  # 2029
        3971533,  # 2030
        4094965,  # 2031
        4215714,  # 2032
        4327959,  # 2033
        4444074,  # 2034
        4545625,  # 2035
        4653829,  # 2036
        4746558,  # 2037
        4825778,  # 2038
        4894107,  # 2039
        4943240,  # 2040
    ),
    "P45_49_f": (
        3757511,  # 2016
        3854661,  # 2017
        3951283,  # 2018
        4042905,  # 2019
        4120099,  # 2020
        4176773,  # 2021
        4219707,  # 2022
        4252152,  # 2023
        4275120,  # 2024
        4296374,  # 2025
        4324084,  # 2026
        4364120,  # 2027
        4417170,  # 2028
        4480686,  # 2029
        4550676,  # 2030
        4622365,  # 2031
        4692434,  # 2032
        4759970,  # 2033
        4825998,  # 2034
        4893901,  # 2035
        4966238,  # 2036
        5038932,  # 2037
        5104592,  # 2038
        5156962,  # 2039
        5190193,  # 2040
    ),
    "Def_m_15_49": (
        # === Defunciones masculinas de 15 a 49 años. === %
        111070,  # 2016
        126058,  # 2017
        130489,  # 2018
        132996,  # 2019
        188111,  # 2020
        197503,  # 2021
        135101,  # 2022
        136205,  # 2023
        137064,  # 2024
        137922,  # 2025
        138615,  # 2026
        139259,  # 2027
        139728,  # 2028
        140083,  # 2029
        140250,  # 2030
        140239,  # 2031
        140018,  # 2032
        139613,  # 2033
        139014,  # 2034
        138267,  # 2035
        137404,  # 2036
        136425,  # 2037
        135342,  # 2038
        134145,  # 2039
        132807,  # 2040
    ),
    "Def_f_15_49": (
        # === Defunciones femeninas de 15 a 49 años. === %
        43570,  # 2016
        45145,  # 2017
        46414,  # 2018
        47538,  # 2019
        67475,  # 2020
        72727,  # 2021
        45212,  # 2022
        44702,  # 2023
        44013,  # 2024
        43416,  # 2025
        42749,  # 2026
        42160,  # 2027
        41538,  # 2028
        40961,  # 2029
        40356,  # 2030
        39762,  # 2031
        39139,  # 2032
        38512,  # 2033
        37861,  # 2034
        37205,  # 2035
        36542,  # 2036
        35861,  # 2037
        35165,  # 2038
        34449,  # 2039
        33711,  # 2040
    ),
    "Nf_15mas": (
        # === Población femenina de 15 años o más. === %
        46370379,  # 2016
        47094119,  # 2017
        47825286,  # 2018
        48553789,  # 2019
        49200056,  # 2020
        49759495,  # 2021
        50399857,  # 2022
        51126951,  # 2023
        51846191,  # 2024
        52551277,  # 2025
        53235734,  # 2026
        53896016,  # 2027
        54533667,  # 2028
        55152279,  # 2029
        55751349,  # 2030
        56325579,  # 2031
        56874087,  # 2032
        57406534,  # 2033
        57927302,  # 2034
        58433929,  # 2035
        58926244,  # 2036
        59398595,  # 2037
        59847955,  # 2038
        60276631,  # 2039
        60683980,  # 2040
    ),
    "Def_f_15mas": (
        # === Defunciones femeninas de 15 años o más. === %
        293210,  # 2016
        298101,  # 2017
        305019,  # 2018
        316033,  # 2019
        478267,  # 2020
        500999,  # 2021
        326843,  # 2022
        334676,  # 2023
        341858,  # 2024
        349656,  # 2025
        357192,  # 2026
        365195,  # 2027
        373146,  # 2028
        381483,  # 2029
        389887,  # 2030
        398619,  # 2031
        407493,  # 2032
        416668,  # 2033
        426014,  # 2034
        435636,  # 2035
        445468,  # 2036
        455525,  # 2037
        465789,  # 2038
        476275,  # 2039
        486950,  # 2040
    ),
    "Def_CC_15_49": (
        # === Defunciones por CC en mujeres de 15-49 años === %
        1278,  # 2017
        1279,  # 2018
        1299,  # 2019
        1349,  # 2020
        1420,  # 2021
        1425,  # 2022
        1526,  # 2023
    ),
    "Def_CC_15mas": (
        # === Defunciones por CC en mujeres de 15 años o más. === %
        4061,  # 2017
        4137,  # 2018
        4022,  # 2019
        4211,  # 2020
        4275,  # 2021
        4241,  # 2022
        4500,  # 2023
    ),
}

@dataclass
class DemographyInputs:
    """Conteos originales separados de las estimaciones.
    
    pob: personas o defunciones; years: 2016-2040; cc_years: 2017-2023.
    No se reclasifican las entradas futuras como observaciones.
    """
    years: NDArray[np.int64]
    cc_years: NDArray[np.int64]
    pob: dict[str, NDArray[np.int64]]
    muertes_CC_GLOBOCAN: int = 4967  # Muertes durante el ano.
    prevalencia5_CC: int = 40434  # Mujeres vivas diagnosticadas en 5 anos.

@dataclass
class DemographyParameters:
    """Parametros de simulacion sin redondeo, con nombres MATLAB.
    
    A_z: fraccion/ano. A_z_100mil: personas/ano por 100 000.
    O_z, mortalidades, df, dm, d: ano^-1.
    N0 y CI_V: poblacion normalizada, adimensional.
    """
    years: NDArray[np.int64]
    pf: dict[str, float | NDArray[np.float64]]
    pm: dict[str, float | NDArray[np.float64]]

def original_inputs() -> DemographyInputs:
    """Devuelve copias independientes; no requiere MATLAB en ejecucion."""
    return DemographyInputs(
        years=np.arange(2016, 2041, dtype=np.int64),
        cc_years=np.arange(2017, 2024, dtype=np.int64),
        pob={name: np.array(values, dtype=np.int64)
             for name, values in _INPUT_COUNTS.items()},
    )

def calculate_demography(data: DemographyInputs | None = None, *, coverage: float = COVERAGE_2012,
                         cohort_width: float = 5, initial_male_vaccinated: float = 0) -> DemographyParameters:
    """Reproduce operaciones MATLAB en el orden original, sin ajustes.

    Si se aportan entradas deben respetar los ejes originales. Las validaciones
    de forma no cambian valores ni imponen restricciones epidemiologicas.
    """
    if data is None:
        data = original_inputs()
    if not np.array_equal(data.years, np.arange(2016, 2041)):
        raise ValueError("El eje poblacional debe ser 2016-2040.")
    if not np.array_equal(data.cc_years, np.arange(2017, 2024)):
        raise ValueError("El eje CC debe ser 2017-2023.")
    for name in _INPUT_COUNTS:
        expected = 7 if name.startswith("Def_CC_") else 25
        if np.asarray(data.pob[name]).shape != (expected,):
            raise ValueError(f"{name} debe tener {expected} elementos en una dimension.")
    pob = data.pob
    pf = {"N0F_100mil": SCALE_100K, "N0F": SCALE_100K / SCALE_100K}
    pm = {"N0M_100mil": SCALE_100K, "N0M": SCALE_100K / SCALE_100K}

    # Ingreso (15 anos). Normalizado: fraccion de poblacion/ano.
    pm["Am"] = (pob["P15_19_m"] / cohort_width) / pob["Nm_datos"]
    pm["Am_100mil"] = pm["Am"] * SCALE_100K
    pf["Af"] = (pob["P15_19_f"] / cohort_width) / pob["Nf_datos"]
    pf["Af_100mil"] = pf["Af"] * SCALE_100K

    # Egreso al cumplir 50 anos [ano^-1]. No se normaliza otra vez.
    pm["Om"] = (pob["P45_49_m"] / cohort_width) / pob["Nm_datos"]
    pf["Of"] = (pob["P45_49_f"] / cohort_width) / pob["Nf_datos"]
    pm["mm"] = pob["Def_m_15_49"] / pob["Nm_datos"]
    pf["mf"] = pob["Def_f_15_49"] / pob["Nf_datos"]
    pf["mfAs"] = pob["Def_f_15mas"] / pob["Nf_15mas"]

    # MATLAB 2:8 -> Python 1:8, periodo exacto 2017-2023.
    pf["mC"] = np.sum(pob["Def_CC_15_49"]) / np.sum(pob["Nf_datos"][1:8])
    pf["mCAs"] = np.sum(pob["Def_CC_15mas"]) / np.sum(pob["Nf_15mas"][1:8])
    # Aproximacion original GLOBOCAN. Revisar referencia y ano.
    pf["muC"] = data.muertes_CC_GLOBOCAN / data.prevalencia5_CC

    # Tasas totales de salida; conservar muC y las edades originales.
    pm["dm"] = pm["Om"] + pm["mm"]
    pf["df"] = pf["Of"] + pf["mf"] - pf["mC"]
    pf["d"] = (pf["mfAs"] - pf["mCAs"]) + pf["muC"]

    # Cohorte femenina de 15 anos en 2016, vacunada en 2012: 83 %. R521.
    f15 = pob["P15_19_f"][0] / cohort_width
    pf["CI_Vf"] = (f15 / pob["Nf_datos"][0]) * coverage
    pm["CI_Vm"] = initial_male_vaccinated  # Programa masculino no introducido en 2012<2016.
    return DemographyParameters(data.years.copy(), pf, pm)

def extract_a2_2022(result: DemographyParameters) -> dict[str, dict[str, float]]:
    """Solo campos demograficos A2 de 2022; conserva N0f, N0m y dC.

    Gamma, beta y PrC quedan para sus respectivos modulos.
    """
    index = int(np.flatnonzero(result.years == 2022)[0])
    pf, pm = result.pf, result.pm
    female = {"N0f": float(pf["N0F"])}
    female.update({key: float(pf[key]) for key in ("mC", "mCAs", "muC")})
    female.update({key: float(pf[key][index]) for key in ("Af", "Of", "mf", "mfAs", "df")})
    female["dC"] = float(pf["d"][index])
    male = {"N0m": float(pm["N0M"])}
    male.update({key: float(pm[key][index]) for key in ("Am", "Om", "mm", "dm")})
    return {"A2_2022_pf": female, "A2_2022_pm": male}

def presentation_values(result: DemographyParameters) -> dict[str, float | NDArray[np.float64]]:
    """Valores demograficos activos de Disp, separados de la simulacion.

    Redondeo al mas proximo con empates alejandose de cero, como MATLAB.
    No se modifican los arrays originales.
    """
    pf, pm = result.pf, result.pm
    def round2(value):
        scaled = np.asarray(value) * 100
        rounded = np.sign(scaled) * np.floor(np.abs(scaled) + 0.5) / 100
        return float(rounded) if rounded.ndim == 0 else rounded
    return {
        "mm_100mil": round2(pm["mm"] * SCALE_100K),
        "mf_100mil": round2(pf["mf"] * SCALE_100K),
        "mfAs_100mil": round2(pf["mfAs"] * SCALE_100K),
        "mC_100mil": round2(pf["mC"] * SCALE_100K),
        "mCAs_100mil": round2(pf["mCAs"] * SCALE_100K),
        "muC_porcentaje": round2(pf["muC"] * 100),
        "dm_tesis": round2(pm["dm"] * 100),
        "df_tesis": round2(pf["df"] * 100),
        "d_tesis": round2(pf["d"] * 100),
    }
