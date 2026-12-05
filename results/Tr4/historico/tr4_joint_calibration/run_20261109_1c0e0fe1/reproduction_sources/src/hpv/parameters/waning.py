"""
    SBS - 21/10/2026-28/10/2026

    DECAIMIENTO DE ANTICUERPOS HPV (K) Y PÉRDIDA EFECTIVA DE PROTECCIÓN (w)

    Estimar el decaimiento de anticuerpos y la tasa efectiva de pérdida de
    protección (omega) para ocho grupos de estudio: A, B, C y D para HPV16 & 18.

    Procedimiento:
    1. Recuperar las mediciones experimentales GTM, sus intervalos de
       confianza y los calendarios de medición de cada grupo.
    2. Ajustar un modelo exponencial mediante regresión log-lineal para
       estimar la constante de decaimiento K y la amplitud A0.
    3. Calcular los umbrales relativos del 1 % y 5 %, los tiempos de
       protección y las tasas efectivas omega.
            - Ac=alpha*A0,
            - t*=(1/K)*ln(A0/Ac), 
            - omega=1/t*.
    4. Organizar omega en unidades mensuales y anuales, incluyendo las
       variantes de sensibilidad de ±10 %.
    5. Generar curvas de anticuerpos y determinar los cruces del umbral
       gráfico del 1 %, respetando el calendario experimental.

      Consideraciones:
    - K representa el decaimiento de anticuerpos; omega representa una
      tasa efectiva de pérdida de protección. Son parámetros distintos.
    - El estudio inicia en el mes 0 y el pico experimental se mide en
      el mes 7.
    - Los grupos con booster excluyen del ajuste la medición del mes 61.
    - Las K históricas se conservan únicamente para comparación.

    Integración:
    Proporciona parámetros a inputs.py y recalculate.py, resultados para antibodies.py
    y tasas omega seleccionables para los modelos Tr6 y Tr8.
    
    Grupos INSP: A, B, C y D
        - Por edad:  A/B, 18-24 años;  C/D, 9-10 años. 
        - Por dosis: A/C: dosis 0,1,6 meses; B/D: 0,6,60 meses. 
        - Cada grupo incluye HPV16 y HPV18. 
    Fuente de mediciones: Drive/BD/Mias/INSP; 
    Ajuste: INSP - Titulos de anticuerpos, hojas ABCD - Ln.
     
    Originale: BD_param.m, Decaimiento_D_Anticuerpos.m, 
               CaidaDeAnticuerpos.m, Omega_Anual.m y 
               f_modeloCaida.m. 
    Snapshots íntegros (comentarios, referencias,unidades y hashes) en tests/fixtures/waning.


    Referencias Datos: 


    NOTA: 
    1) Las K históricas de k_8Grupos.mat son distintas del ajuste actual. Se conservan como
    entradas de las curvas de CaidaDeAnticuerpos.m, nunca se mezclan implícitamente con el ajuste que genera BD_omegas.mat.


"""

from dataclasses import dataclass  # Permite definir contenedores separados para entradas y resultados
import numpy as np                 # Importar numpy
from numpy.typing import NDArray   # Permite utilizar areglos

# Orden común de grupos y genotipos para todos los cálculos.
GROUPS = ("A16", "A18", "B16", "B18", "C16", "C18", "D16", "D18")
MEASUREMENTS_SOURCE = "4 - Perdida de inmunidad/BD_param.m"
FIT_SOURCE = "4 - Perdida de inmunidad/Decaimiento_D_Anticuerpos.m"
LEGACY_K_SOURCE = "tests/fixtures/waning/matlab4/k_8Grupos.mat (snapshot antiguo de MATLAB)"

# Valores centrales de anticuerpos, en EU/mL RINSP.
_GTM = {
    "A16": (6, 6619, 1034, 693, 569),
    "A18": (4, 3397, 439, 370, 245),
    "B16": (9, 5115, 807, 199, 1412),
    "B18": (4, 3291, 403, 160, 715),
    "C16": (17861, 2330, 1304, 1206),
    "C18": (8912, 1009, 585, 555),
    "D16": (10189, 1418, 777, 4462),
    "D18": (5749, 613, 363, 2232),
}

# Límites inferiores GTM  (95 % CI).
_ICL = {
    "A16": (5, 5886, 952, 466, 507),
    "A18": (3, 3061, 397, 236, 215),
    "B16": (4, 3998, 654, 59, 980),
    "B18": (4, 2654, 332, 53, 506),
    "C16": (16351, 2159, 1170, 1107),
    "C18": (8200, 932, 517, 502),
    "D16": (9597, 1343, 680, 3981),
    "D18": (5417, 577, 312, 1979),
}

# Límites superiores GTM  (95 % CI).
_ICH = {
    "A16": (7, 7444, 1123, 1030, 638),
    "A18": (4, 3770, 486, 581, 279),
    "B16": (21, 6545, 996, 675, 2032),
    "B18": (4, 4080, 490, 485, 1010),
    "C16": (19511, 2514, 1453, 1314),
    "C18": (9685, 1113, 661, 614),
    "D16": (10817, 1497, 889, 5001),
    "D18": (6102, 652, 423, 2518),
}

# Entradas del ajuste: excluyen el valor basal A/B y el incremento final B/D.
_FIT_TITERS = {
    "A16": (6619, 1034, 693, 569),
    "A18": (3397, 439, 370, 245),
    "B16": (5115, 807, 199),
    "B18": (3291, 403, 160),
    "C16": (17861, 2330, 1304, 1206),
    "C18": (8912, 1009, 585, 555),
    "D16": (10189, 1418, 777),
    "D18": (5749, 613, 363),
}

# K almacenadas originales, NO resultados del ajuste actual. mes^-1.
# Referencia antigua para comparaciones explícitas; no alimenta el recálculo predeterminado.
_LEGACY_K_MONTHLY = {'A16': 0.04519774011299438, 'A18': 0.030508474576271247, 'B16': 0.07329240214888716, 'B18': 0.06830391404451268, 'C16': 0.0531073446327684, 'C18': 0.05310734463276842, 'D16': 0.042210283960092104, 'D18': 0.06331542594013814}

# Mediciones GTM y límites ICL/ICH (EU/mL)
@dataclass
class AntibodyMeasurements:
    GTM: dict[str, NDArray[np.float64]]
    ICL: dict[str, NDArray[np.float64]]
    ICH: dict[str, NDArray[np.float64]]
    td: dict[str, NDArray[np.float64]]  # Conserva mediciones completas [Meses].
    tf: dict[str, NDArray[np.float64]]  # Conserva los tiempos sin refuerzo [Meses]. Excluye la medición final de B/D por booster.
    t_peak_months: float                # r=3/t_peak se conserva como dato auxiliar original, no se usa en el ajuste.
    r: float

# Datos específicos de ajuste, independientes de las mediciones.
@dataclass
class AntibodyFitInputs:
    # A/C utilizan cuatro tiempos; B/D, tres.
    t1_months: NDArray[np.float64]
    t2_months: NDArray[np.float64]
    titers: dict[str, NDArray[np.float64]]

# Resultados del ajuste de anticuerpos, sin hipótesis de protección.
@dataclass
class AntibodyDecayFit:
    p: dict[str, NDArray[np.float64]]    # Pendiente e intercepto
    lnA: dict[str, NDArray[np.float64]]  # mean(Ln(A))
    K_monthly: dict[str, float]          # [mes^-1]
    A0: dict[str, float]                 # [EU/mL]

#  Hipótesis de protección
@dataclass
class EffectiveWaning:
    # La protección se pierde cuando los anticuerpos bajan al n% del nivel máximo.
    #    1%: 0.01 → aún más conservador.
    #    5%: 0.05 → más conservador.
    #   10%: 0.1  → agresivo (protección dura más) - No recomendable para HPV.
    alpha: NDArray[np.float64]      # alpha=[0.01,0.05] Adimensional

    # Ac = n% de A0 -> n = alpha*100
    #    = nivel mínimo de protección
    Ac: dict[str, NDArray[np.float64]] # [EU/mL]

    # t∗ = el tiempo que tardan los anticuerpos en bajar desde A0 hasta el umbral Ac 
    #    = duración de la inmunidad efectiva
    t_star_months: dict[str, NDArray[np.float64]] # [meses]
    t_star_years: dict[str, NDArray[np.float64]]  # [años]

    # ω = Tasa de pérdida de inmunidad
    #   = Qué tan rápido una persona deja de estar protegida 
    # Low/high son perturbaciones ±10 %, no intervalos de confianza estimados.
    #    Mensual:
    omega_monthly: dict[str, NDArray[np.float64]]
    omega_low_monthly: dict[str, NDArray[np.float64]]
    omega_high_monthly: dict[str, NDArray[np.float64]]
    #    Anual:
    omega_annual: dict[str, NDArray[np.float64]]
    omega_low_annual: dict[str, NDArray[np.float64]]
    omega_high_annual: dict[str, NDArray[np.float64]]

    # Matrices de cuatro filas y tres columnas por población y genotipo.
    matrices_monthly: dict[str, NDArray[np.float64]]
    matrices_annual: dict[str, NDArray[np.float64]]
    # Selección  A16/B16, Pob.Sex.Activa (15-49 años).
    omegas_monthly: NDArray[np.float64]
    omegas_annual: NDArray[np.float64]

# Referencias utilizadas en las curvas históricas.
# Umbrales de la visualización, referidos al máximo GTM[0:2], no A0
@dataclass
class MeasuredProtectionThresholds:
    Up: float
    Nat: float
    Down: float
    alpha1: dict[str, float]
    alpha5: dict[str, float]

# Reproducción de las ecuaciones de CaidaDeAnticuerpos.m
# HPV16 y HPV18 usan el umbral del 1 %, mas sercano a la banda de inmunidad natural.
@dataclass
class LegacyAntibodyCurves:
    t_months: NDArray[np.float64]
    t_years: NDArray[np.float64]
    K_monthly: dict[str, float]
    model: dict[str, NDArray[np.float64]]
    protect: MeasuredProtectionThresholds
    t_cross_months: dict[str, float]

# Calcula el auxiliar original de ascenso de anticuerpos en meses^-1.
def antibody_rise_rate(t_peak_months: float = 7.0) -> float:
    """Auxiliar original r=3/t_peak [month^-1], independiente del ajuste."""
    return 3 / t_peak_months


# Recupera mediciones, límites y tiempos originales en arreglos independientes.
# Copias de los ocho grupos, valores centrales y límites disponibles.
def original_measurements() -> AntibodyMeasurements:
    # Convierte las tablas de cada grupo en arreglos nuevos.
    def arrays(values):
        return {g: np.array(values[g], dtype=float) for g in GROUPS}
    t_peak = 7.0
    return AntibodyMeasurements(
        arrays(_GTM), arrays(_ICL), arrays(_ICH),
        # Tiempos completos de BD_param.m, incluyendo el mes 61. Grupos A y B
        {"m": np.array([0,7,21,48,61], dtype=float),
         "n": np.array([7,21,48,61], dtype=float)},
        # Tiempos conservados en el original para excluir el refuerzo. Grupos C y D
        {"m": np.array([0,7,21,48], dtype=float),
         "n": np.array([7,21,48], dtype=float)},
        t_peak, antibody_rise_rate(t_peak),
    )

# Recupera las entradas literales usadas por el ajuste exponencial MATLAB.
# Datos literales del script de ajuste; no toman GTM de BD_params.
def original_fit_inputs() -> AntibodyFitInputs:
    return AntibodyFitInputs(
        # A/C incluyen la medición del mes 61; el mes 60 corresponde al booster B/D.
        # B/D usan t2: se excluye la medición de 61 porque el booster se administra en 60.
        np.array([7,21,48,61], dtype=float),
        np.array([7,21,48], dtype=float),
        {g: np.array(_FIT_TITERS[g], dtype=float) for g in GROUPS},
    )

# Devuelve una copia de las K históricas, sin volver a estimarlas.
# Copia de las K de la versión archivada de BD_param.m; no ajuste actual.
def legacy_decay_rates_monthly() -> dict[str, float]:
    return _LEGACY_K_MONTHLY.copy()

# Ajusta logaritmos de títulos y obtiene K mensual y amplitud extrapolada A0.
def fit_exponential_decay(data: AntibodyFitInputs | None = None) -> AntibodyDecayFit:
    # polyfit(t, log(A), 1), K=-pendiente, A0=exp(intercepto), como MATLAB.
    if data is None:
        data = original_fit_inputs()
    p, lnA, rates, amplitudes = {}, {}, {}, {}
    for g in GROUPS:
        """ A/C usan cuatro mediciones; B/D excluyen la medición del refuerzo. """ 
        times = data.t1_months if g[0] in ("A", "C") else data.t2_months
        values = np.asarray(data.titers[g])
        # Evita ajustar tiempos y títulos con dimensiones incompatibles.
        if np.ndim(times) != 1 or values.shape != np.shape(times):
            raise ValueError(f"Tiempos y títulos deben ser vectores de igual forma para {g}.")
        # Ajuste lineal de ln(A): devuelve pendiente e intercepto.
        lnA[g] = np.log(values)
        p[g] = np.polyfit(times, lnA[g], 1)
        # Convierte los coeficientes lineales a parámetros exponenciales.
        rates[g] = float(-p[g][0])
        amplitudes[g] = float(np.exp(p[g][1]))
    return AntibodyDecayFit(p, lnA, rates, amplitudes)

# Evalúa una curva exponencial con el origen temporal recibido explícitamente.
def exponential_curve(A0: float, K_monthly: float, t_months) -> NDArray[np.float64]:
    """A(t)=A0*exp(-K*t), sin desplazamiento temporal implícito."""
    return A0 * np.exp(-K_monthly * np.asarray(t_months))

# Convierte tiempos expresados en meses a años.
def months_to_years(t_months):
    """Conversión de tiempo: meses / 12, como ta=t/12."""
    return np.asarray(t_months) / 12

# Convierte tasas por mes a tasas por año, sin convertirlas en probabilidades.
def monthly_to_annual_rate(rate_monthly):
    """Conversión de tasa: mes^-1 * 12 = año^-1, como Omega_Anual.m."""
    return np.asarray(rate_monthly) * 12

# Calcula umbrales, tiempos y omega a partir del ajuste exponencial recibido.
def calculate_waning(fit: AntibodyDecayFit | None = None, *, alpha=(0.01, 0.05),
                     low_factor=0.9, high_factor=1.1) -> EffectiveWaning:
    """
    Reproduce Ac, t*, omega, ±10 % y matrices del ajuste original.
    Aunque t*=ln(1/alpha)/K, se mantiene la secuencia de operaciones MATLAB
    Ac=alpha*A0; t*=(1/K)*log(A0/Ac). No se usa 1/(t*+7) ni otra interpretación.
    """
    if fit is None:
        fit = fit_exponential_decay()
    # Conserva dos umbrales relativos en el orden suministrado.
    alpha = np.array(alpha, dtype=float, copy=True)
    if alpha.shape != (2,):
        raise ValueError("Se requieren dos umbrales en el orden original.")
    Ac, times, omega, low, high = {}, {}, {}, {}, {}
    for g in GROUPS:
        # Umbrales absolutos en EU/mL, relativos a la amplitud ajustada.
        Ac[g] = alpha * fit.A0[g]
        # Tiempo desde el origen del modelo exponencial, en meses.
        times[g] = (1 / fit.K_monthly[g]) * np.log(fit.A0[g] / Ac[g])
        # Tasa efectiva original y perturbaciones de sensibilidad, en meses^-1.
        omega[g] = 1 / times[g]
        low[g] = low_factor * omega[g]
        high[g] = high_factor * omega[g]

    # Organiza dos grupos y dos umbrales en columnas inferior, nominal y superior.
    def matrix(first, second):
        return np.array([
            [low[g][i], omega[g][i], high[g][i]]
            for g in (first, second) for i in (0,1)
        ])

    matrices = {
        "Omega_Mujeres_HPV16": matrix("A16", "B16"),
        "Omega_Mujeres_HPV18": matrix("A18", "B18"),
        "Omega_Ninnas_HPV16": matrix("C16", "D16"),
        "Omega_Ninnas_HPV18": matrix("C18", "D18"),
    }
    # Corrige únicamente las celdas centrales B18/D18: cada genotipo usa su propia omega.
    matrices["Omega_Mujeres_HPV18"][2,1] = omega["B18"][0]
    matrices["Omega_Ninnas_HPV18"][2,1] = omega["D18"][0]
    # Convierte las matrices completas a años^-1.
    annual_matrices = {name: monthly_to_annual_rate(value) for name,value in matrices.items()}
    # Reproduce la selección guardada originalmente como omegas en BD_omegas.mat.
    selected = matrices["Omega_Mujeres_HPV16"].copy()
    return EffectiveWaning(
        alpha, Ac, times, {g: months_to_years(times[g]) for g in GROUPS},
        omega, low, high,
        {g: monthly_to_annual_rate(omega[g]) for g in GROUPS},
        {g: monthly_to_annual_rate(low[g]) for g in GROUPS},
        {g: monthly_to_annual_rate(high[g]) for g in GROUPS},
        matrices, annual_matrices, selected, monthly_to_annual_rate(selected),
    )

# Calcula referencias gráficas naturales y umbrales relativos a las mediciones.
def measured_protection_thresholds(
    measurements: AntibodyMeasurements | None = None, *,
    relative=(0.01, 0.05), natural=(64, 14.6, 7),
) -> MeasuredProtectionThresholds:
    """Umbrales originales de CaidaDeAnticuerpos, separados de Ac del ajuste."""
    if measurements is None:
        measurements = original_measurements()
    # Reproduce max(GTM.(g)(1:2)) de MATLAB.
    maxima = {g: float(np.max(measurements.GTM[g][:2])) for g in GROUPS}
    # R491: rango natural 7-64 EU/mL. R492: 14.6 EU/mL asociado a protección parcial.
    return MeasuredProtectionThresholds(
        *natural,
        {g: relative[0] * maxima[g] for g in GROUPS},
        {g: relative[1] * maxima[g] for g in GROUPS},
    )

# Reproduce las curvas históricas y sus tiempos de cruce con las K seleccionadas.
def legacy_antibody_curves(
    measurements: AntibodyMeasurements | None = None,
    K_monthly: dict[str, float] | None = None,
    t_months=None, *, relative=(0.01, 0.05), natural=(64, 14.6, 7),
) -> LegacyAntibodyCurves:
    """
    Curvas de visualización originales; por defecto usan K del ajuste Python.
    K_monthly permite un escenario explícito o comparar las K antiguas almacenadas.
    P corresponde al mes 7 para todos los grupos; las curvas usan t-t_peak.
    Esto no cambia los tiempos experimentales ni el ajuste log-lineal de K.
    """
    if measurements is None:
        measurements = original_measurements()
    # No se carga un MAT: calcula K desde títulos y tiempos, o copia una selección explícita.
    rates = fit_exponential_decay().K_monthly if K_monthly is None else K_monthly.copy()
    # Conserva la malla original de 7 a 150 meses, salvo entrada explícita.
    t = np.arange(7,151,dtype=float) if t_months is None else np.array(t_months,dtype=float,copy=True)
    if t.ndim != 1:
        raise ValueError("t_months debe ser un vector.")
    model = {}
    for g in GROUPS:
        # A/B tienen medición basal; su pico seleccionado está en la segunda posición.
        with_baseline = g[0] in ("A", "B")
        peak = measurements.GTM[g][1 if with_baseline else 0]
        # C/D empiezan a medirse en 7 meses, no en 0; su P también corresponde al mes 7.
        # El calendario del estudio es común y no se añade ninguna medición basal.
        time = t - measurements.t_peak_months
        model[g] = exponential_curve(peak, rates[g], time)
    protect = measured_protection_thresholds(measurements, relative=relative, natural=natural)
    # Los ocho grupos usan el umbral del 1 %; no se añaden cruces del 5 %.
    crossing = {}
    for g in GROUPS:
        peak = measurements.GTM[g][1 if g[0] in ("A","B") else 0]
        # El mes 0 inicia el estudio; C/D se miden por primera vez en el mes 7.
        # Resuelve P*exp(-K*(t-7))=U en meses del estudio; no es omega.
        crossing[g] = float(
            measurements.t_peak_months + (1 / rates[g]) * np.log(peak / protect.alpha1[g])
        )
    return LegacyAntibodyCurves(t, months_to_years(t), rates, model, protect, crossing)

# Construye la variante lineal original entre el pico y un extremo exponencial.
def linear_decline_curve(GTM_peak: float, K_monthly: float, t_months) -> NDArray[np.float64]:
    """Variante lineal de f_modeloCaida.m, NO sustituto del exponencial."""
    t = np.asarray(t_months)
    # El origen de esta variante permanece fijado en siete meses.
    t_peak = 7
    t_fin = t[-1]
    # El extremo final es calculado, no una nueva observación.
    GTM_final = GTM_peak * np.exp(-K_monthly * (t_fin - t_peak))
    # Interpolación entre ambos extremos; depende del horizonte suministrado.
    return GTM_peak + (GTM_final - GTM_peak) * (t - t_peak) / (t_fin - t_peak)

# # END # #