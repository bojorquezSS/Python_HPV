
"""
    SBS - 22/10/2026 - 29/10/2026

    ECUACIONES DEL MODELO EPIDEMIOLÓGICO Tr6

    Define las ocho ecuaciones diferenciales del modelo Tr6,
    incorporando la pérdida de protección de la vacuna..

    Funciones:
        derivatives(): calcula las ocho derivadas del modelo.
        rhs(): selecciona los parámetros temporales y evalúa
        las ecuaciones diferenciales.

    Consideraciones (modo original; constant_population usa d_eff=df):
        Conserva el orden de los compartimentos:
        Sf, Vf, If, L, H, Cf, Sm, Im.

        La pérdida de protección transfiere omega*Vf desde
        las vacunadas hacia las susceptibles, utilizando
        omega como tasa anual (años^-1).

        Utiliza los egresos centrales corregidos, sin division por poblacion,
        sin incorporar integración numérica ni calibración.

    Supuesto de CC en modo original (constant_population usa d_eff=df):
        Cf conserva a las mujeres hasta el fallecimiento, incluso despues de
        los 49 anos. Su unica salida es d*Cf, sin Of ni df adicionales.
        d utiliza mortalidad femenina de 15 anos o mas y muC. La entrada es PrC*H.
        Se conserva Cf en Nf y la fuerza masculina con If+L+H para HPV.

    Origen:
        MATLAB: mod_Tr6HPV.m.

    Integración:
        Proporciona las derivadas utilizadas para la
        simulación numérica del modelo Tr6.
"""
from hpv.models.demography import effective_demography
import numpy as np                                         # Valida los estados y construye el vector de derivadas.
from .parameters import Tr6Parameters, Tr6ParameterSeries  # Recibe parámetros instantáneos o series adaptadas de la base central.

# Calcula las ocho derivadas de Tr6 con pérdida de protección femenina y parámetros instantáneos.
def derivatives(state, p: Tr6Parameters, *, demography_mode="original") -> np.ndarray:
    """
    demography_mode selecciona la formulacion compartida; original es el predeterminado.

    Orden Sf,Vf,If,L,H,Cf,Sm,Im; cantidades normalizadas por año con las condiciones revisadas.

    Utiliza tasas centrales de egreso sin abs ni division adicional por poblacion.
    La fuerza de infección masculina incluye If+L+H, como en MATLAB.
    La pérdida de protección femenina aporta +omega*Vf a Sf y -omega*Vf a Vf.
    omega es la tasa efectiva anual de pérdida de protección, no el decaimiento de anticuerpos K.
    """
    x = np.asarray(state, dtype=float)
    # Exige ocho estados finitos en el orden propio de Tr6.
    if x.shape != (8,) or not np.all(np.isfinite(x)):
        raise ValueError("A finite eight-compartment state is required.")
    missing = [name for name in ("beta_f", "beta_m", "k_f", "omega") if getattr(p, name) is None]
    # Impide evaluar las ecuaciones con beta, vacunación u omega pendientes.
    if missing:
        raise ValueError("Pending Tr6 parameters: " + ", ".join(missing))
    # Exige parámetros instantáneos escalares y finitos, no series completas.
    if not all(np.isscalar(v) and np.isfinite(v) for v in vars(p).values()):
        raise ValueError("Instantaneous parameters must be finite scalars.")
    Sf, Vf, If, L, H, Cf, Sm, Im = x        # Femeninos: susceptibles, vacunadas, HPV, lesiones L/H y CC; masculinos: susceptibles y HPV.
    Nf = Sf + Vf + If + L + H + Cf          # Total femenino actual, incluidos lesiones y CC.
    Nm = Sm + Im                            # Total masculino actual, sin compartimento vacunado.
    Nf_safe = max(Nf, np.finfo(float).eps)  # Conserva el límite inferior original del denominador, incluso si Nf es negativo.
    Nm_safe = max(Nm, np.finfo(float).eps)  # Protege la división masculina sin modificar los estados.
    d = p.J_d                             # Mortalidad de CC con muC incluida una sola vez.
    df = p.J_df                           # Egreso femenino sin CC, en anos^-1.
    dm = p.J_dm                           # Egreso masculino, en anos^-1.
    lambdaf = p.beta_f*(Im/Nm_safe)         # Fuerza de infección femenina por HPV bajo la convención anual.
    lambdam = p.beta_m*((If+L+H)/Nf_safe)   # Fuerza de infección masculina; incluye lesiones L/H, pero no Cf.
    # Resuelve la demografía en cada evaluación, incluidos los subpasos de RK4.
    demographic = effective_demography(p, Nf, Nm, Cf=Cf, demography_mode=demography_mode)
    A_f, A_m, d = demographic.A_f, demographic.A_m, demographic.d
    return np.array([
        A_f + p.omega*Vf + p.gamma_f*If - (lambdaf + p.k_f + df)*Sf,  # Sf: entrada demográfica, pérdida de protección y recuperación menos infección, vacunación y salida demográfica.
        p.k_f*Sf - (lambdaf*(1-p.eV) + p.omega + df)*Vf,                # Vf: vacunación menos infección residual, retorno a Sf y salida demográfica; omega en años^-1.
        lambdaf*(Sf+(1-p.eV)*Vf) + p.r_I*L - (p.PL+p.gamma_f+df)*If,    # If: infección y regresión desde L menos progresión, recuperación y salida demográfica.
        p.PL*If + p.r_L*H - (p.r_I+p.PH+df)*L,                          # L: entrada desde If y H menos regresión a If, progresión a H y salida demográfica.
        p.PH*L - (p.r_L+p.PrC+df)*H,                                    # H: entrada desde L menos regresión, progresión a CC y salida demográfica.
        p.PrC*H - d*Cf,                                                 # Cf: progresión desde H menos d*Cf, sin añadir el término df*Cf.
        A_m + p.gamma_m*Im - (lambdam+dm)*Sm,                         # Sm: entrada demográfica y recuperación menos infección y salida demográfica.
        lambdam*Sm - (p.gamma_m+dm)*Im,                                 # Im: infección por HPV menos recuperación y salida demográfica.
    ])

# Selecciona los parámetros del tiempo transcurrido y evalúa las ecuaciones, sin integrar.
def rhs(t: float, state, parameters: Tr6ParameterSeries, *, demography_mode="original") -> np.ndarray:
    """Evalúa los parámetros temporales originales y después las ecuaciones; no incluye un integrador."""
    return derivatives(state, parameters.at_time(t), demography_mode=demography_mode)

# # END # #
