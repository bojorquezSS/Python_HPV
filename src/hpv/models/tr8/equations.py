"""
    SBS - 22/10/2026 - 29/10/2026

    ECUACIONES DEL MODELO EPIDEMIOLÓGICO Tr8

    Define las nueve ecuaciones diferenciales del modelo Tr8,
    incorporando la vacunación de ambos sexos y la pérdida de protección.

    Funciones:
        derivatives(): calcula las nueve derivadas del modelo.
        rhs(): selecciona los parámetros temporales y evalúa
        las ecuaciones diferenciales.

    Consideraciones (modo original; constant_population usa d_eff=df):
        Conserva el orden de los compartimentos:
        Sf, Vf, If, L, H, Cf, Sm, Vm, Im.

        Una misma tasa anual omega transfiere vacunados
        hacia susceptibles en ambos sexos, utilizando
        también una eficacia de vacunación compartida eV.

        Conserva los mecanismos propios y utiliza tasas demograficas centrales directas, 
        sin incorporar integración ni calibración.

    Supuesto de CC en modo original (constant_population usa d_eff=df):
        Cf conserva mujeres hasta el fallecimiento incluso despues de los 49
        anos. La unica salida es d*Cf, sin Of ni df adicionales; entra PrC*H.
        Se conserva Cf en Nf y la fuerza masculina con If+L+H para HPV.

    Origen:
        MATLAB: mod_Tr8HPV.m.

    Integración:
        Proporciona las derivadas utilizadas para la simulación numérica del modelo Tr8.
"""
from hpv.models.demography import effective_demography
import numpy as np                                          # Valida los estados y construye el vector de derivadas.
from .parameters import Tr8Parameters, Tr8ParameterSeries   # Recibe parámetros instantáneos o series adaptadas de la base central.

# Calcula las nueve derivadas con vacunación y pérdida de protección en ambos sexos.
def derivatives(state, p: Tr8Parameters, *, demography_mode="original") -> np.ndarray:
    """
    demography_mode selecciona la formulacion compartida; original es el predeterminado.

    Orden Sf,Vf,If,L,H,Cf,Sm,Vm,Im; cantidades normalizadas por año con las condiciones revisadas.

    Utiliza tasas centrales de egreso sin abs ni division adicional por poblacion.
    La fuerza de infección masculina incluye If+L+H.
    La pérdida de protección aporta +omega*V a S y -omega*V a V en ambos sexos.
    Utiliza una misma omega y eficacia eV para ambos sexos, sin sustituciones específicas.
    omega es la tasa efectiva anual de pérdida de protección, no el decaimiento de anticuerpos K.
    """
    x = np.asarray(state, dtype=float)
    # Exige nueve estados finitos en el orden propio de Tr8.
    if x.shape != (9,) or not np.all(np.isfinite(x)):
        raise ValueError("A finite nine-compartment state is required.")
    missing = [name for name in ("beta_f", "beta_m", "k_f", "k_m", "omega") if getattr(p, name) is None]
    # Impide evaluar las ecuaciones con coeficientes beta, tasas vacunales u omega pendientes.
    if missing:
        raise ValueError("Pending Tr8 parameters: " + ", ".join(missing))
    # Exige parámetros instantáneos escalares y finitos, no series temporales completas.
    if not all(np.isscalar(v) and np.isfinite(v) for v in vars(p).values()):
        raise ValueError("Instantaneous parameters must be finite scalars.")
    Sf, Vf, If, L, H, Cf, Sm, Vm, Im = x    # Femeninos: susceptibles, vacunadas, HPV, lesiones L/H y CC; masculinos: susceptibles, vacunados y HPV.
    Nf = Sf + Vf + If + L + H + Cf          # Total femenino actual, incluidos lesiones y CC.
    Nm = Sm + Vm + Im                       # Total masculino actual, incluidos los vacunados.
    Nf_safe = max(Nf, np.finfo(float).eps)  # Conserva el límite inferior MATLAB del denominador, incluso si Nf es negativo.
    Nm_safe = max(Nm, np.finfo(float).eps)  # Protege la división masculina sin modificar los estados.
    d = p.J_d                             # Mortalidad de CC con muC una sola vez.
    df = p.J_df                           # Egreso femenino sin CC, en anos^-1.
    dm = p.J_dm                           # Egreso masculino, en anos^-1.
    lambdaf = p.beta_f*(Im/Nm_safe)         # Fuerza de infección femenina por HPV bajo la convención anual.
    lambdam = p.beta_m*((If+L+H)/Nf_safe)   # Fuerza de infección masculina; incluye lesiones L/H, pero no Cf.
    # Resuelve la demografía en cada evaluación, incluidos los subpasos de RK4.
    demographic = effective_demography(p, Nf, Nm, Cf=Cf, demography_mode=demography_mode)
    A_f, A_m, d = demographic.A_f, demographic.A_m, demographic.d
    return np.array([
        A_f + p.omega*Vf + p.gamma_f*If - (lambdaf + p.k_f + df)*Sf,  # Sf: entrada demográfica, retorno desde Vf y recuperación menos infección, vacunación y salida demográfica.
        p.k_f*Sf - (lambdaf*(1-p.eV) + p.omega + df)*Vf,                # Vf: vacunación menos infección residual, pérdida de protección y salida demográfica.
        lambdaf*(Sf+(1-p.eV)*Vf) + p.r_I*L - (p.PL+p.gamma_f+df)*If,    # If: infección y regresión desde L menos progresión, recuperación y salida demográfica.
        p.PL*If + p.r_L*H - (p.r_I+p.PH+df)*L,                          # L: entradas desde If y H menos regresión a If, progresión a H y salida demográfica.
        p.PH*L - (p.r_L+p.PrC+df)*H,                                    # H: entrada desde L menos regresión, progresión a CC y salida demográfica.
        p.PrC*H - d*Cf,                                                 # Cf: progresión desde H menos la salida original d*Cf, sin añadir df*Cf.
        A_m + p.omega*Vm + p.gamma_m*Im - (lambdam+p.k_m+dm)*Sm,      # Sm: entrada demográfica, retorno desde Vm y recuperación menos infección, vacunación y salida demográfica.
        p.k_m*Sm - (lambdam*(1-p.eV)+p.omega+dm)*Vm,                    # Vm: vacunación masculina menos infección residual, pérdida de protección y salida demográfica.
        lambdam*(Sm+(1-p.eV)*Vm) - (p.gamma_m+dm)*Im,                   # Im: infección en susceptibles y vacunados con eficacia eV menos recuperación y salida demográfica.
    ])

# Selecciona los parámetros del tiempo transcurrido y evalúa las ecuaciones, sin integrar.
def rhs(t: float, state, parameters: Tr8ParameterSeries, *, demography_mode="original") -> np.ndarray:
    """Evalúa los parámetros temporales originales y después las ecuaciones; no incluye un integrador."""
    return derivatives(state, parameters.at_time(t), demography_mode=demography_mode)

# # END # #
