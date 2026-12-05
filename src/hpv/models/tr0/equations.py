"""
    SBS - 22/10/2026 - 28/10/2026

    ECUACIONES DEL MODELO EPIDEMIOLÓGICO Tr0

    Define las nueve ecuaciones diferenciales del modelo Tr0, conservando los flujos epidemiológicos
    y el ruido multiplicativo del compartimento Cf según la implementación original de MATLAB.

    Funciones:
        _state(): organiza y valida el vector de estado.
        population_totals(): calcula las poblaciones totales.
        drift(): calcula la parte determinista de las ecuaciones.
        diffusion(): calcula el término estocástico asociado a Cf.

    Consideraciones:
        Conserva la normalización, las unidades y el orden de los
        compartimentos: Sf, Vf, If, Rf, Cf, Sm, Vm, Im, Rm.

    Origen:
        MATLAB: modTr0.m.

    Integración:
        Proporciona las ecuaciones deterministas y estocásticas
        utilizadas para simular el modelo Tr0.
"""

import numpy as np                                    # Construye y valida los vectores de estados, derivadas y difusión.
from types import SimpleNamespace
from hpv.models.demography import effective_demography
from .initial_conditions import Tr0InitialConditions  # Proporciona las poblaciones iniciales usadas en el reclutamiento.
from .parameters import Tr0Parameters                 # Agrupa los parámetros específicos de las ecuaciones de Tr0.

DEMOGRAPHY_MODES = ("original", "constant_population_differentiated")


def validate_demography_mode(mode):
    if mode not in DEMOGRAPHY_MODES:
        raise ValueError("Tr0 demography_mode must be one of: " + ", ".join(DEMOGRAPHY_MODES))
    return mode

# Valida el vector finito de nueve compartimentos en el orden de Tr0.
def _state(state):
    x = np.asarray(state, dtype=float)
    # Rechaza dimensiones incompatibles y valores no finitos.
    if x.shape != (9,) or not np.all(np.isfinite(x)):
        raise ValueError("A finite nine-compartment state vector is required.")
    return x

# Suma los compartimentos femeninos y masculinos por separado.
def population_totals(state) -> tuple[float, float]:
    Sf, Vf, If, Rf, Cf, Sm, Vm, Im, Rm = _state(state)
    return Sf + Vf + If + Rf + Cf, Sm + Vm + Im + Rm

# Calcula las nueve derivadas deterministas, conservando los términos originales de MATLAB.
def drift(state, p: Tr0Parameters, initial: Tr0InitialConditions, *,
          demography_mode="original") -> np.ndarray:
    """Sin recortes ni renormalización; solo cambia el reclutamiento seleccionado.

    differentiated conserva los totales de la deriva, también en subpasos.
    Con sigma distinto de cero el ruido original todavía modifica Nf.
    """
    return _drift_components(_state(state), p, initial, demography_mode)


def drift_ensemble(states, p, initial, *, demography_mode="original"):
    """Las mismas nueve ecuaciones sobre filas independientes, sin promediar estados."""
    x = np.asarray(states, dtype=float)
    if x.ndim != 2 or x.shape[1] != 9 or not np.isfinite(x).all():
        raise ValueError("Finite ensemble rows with nine states required.")
    return _drift_components(x.T, p, initial, demography_mode).T


def _drift_components(components, p, initial, demography_mode):
    """Única implementación algebraica para una trayectoria o un ensamble."""
    validate_demography_mode(demography_mode)
    Sf, Vf, If, Rf, Cf, Sm, Vm, Im, Rm = components
    Nf = Sf + Vf + If + Rf + Cf  # Total femenino actual, incluido el compartimento de CC.
    Nm = Sm + Vm + Im + Rm       # Total masculino actual; no se supone constante.
    # Evita denominadores nulos en las proporciones infecciosas Im/Nm e If/Nf.
    if np.any(Nf == 0) or np.any(Nm == 0):
        raise ValueError("Tr0 incidence denominators cannot be zero.")
    Bf, Bm = p.bF*initial.N0F, p.bM*initial.N0M
    if demography_mode == "constant_population_differentiated":
        # Reutiliza el balance de Tr4 sin modificar tasas ni sustituir dc por dF.
        rates = SimpleNamespace(J_df=p.dF, J_dm=p.dM, J_d=p.dc)
        demographic = effective_demography(rates, Nf, Nm, Cf=Cf,
                                            demography_mode=demography_mode)
        Bf, Bm = demographic.A_f, demographic.A_m
    # Conserva la agrupación original de productos y cocientes de MATLAB, sin factorizar la fuerza de infección.
    return np.array([
        # f
        Bf - (p.kF + p.beta_f*(Im/Nm) + p.dF)*Sf,                       # Sf: reclutamiento menos vacunación, infección por HPV y mortalidad.
        p.kF*Sf - (p.beta_f*(Im/Nm)*(1-p.eV) + p.dF)*Vf,                # Vf: vacunación menos infección residual y mortalidad.
        p.beta_f*(Im/Nm)*(Sf+(1-p.eV)*Vf) - (p.prC+p.gamma_f+p.dF)*If,  # If: infecciones por HPV menos progresión a CC, recuperación y mortalidad.
        p.gamma_f*If - p.dF*Rf,                                         # Rf: recuperación femenina menos mortalidad.
        p.prC*If - p.dc*Cf,                                             # Cf: progresión a CC menos la salida dc*Cf original, sin añadir dF.
        # m
        Bm - (p.kM + p.beta_m*(If/Nf) + p.dM)*Sm,                       # Sm: reclutamiento menos vacunación, infección por HPV y mortalidad.
        p.kM*Sm - (p.beta_m*(If/Nf)*(1-p.eV) + p.dM)*Vm,                # Vm: vacunación menos infección residual y mortalidad.
        p.beta_m*(If/Nf)*(Sm+(1-p.eV)*Vm) - (p.gamma_m+p.dM)*Im,        # Im: infecciones por HPV menos recuperación y mortalidad.
        p.gamma_m*Im - p.dM*Rm,                                         # Rm: recuperación masculina menos mortalidad.
    ])

# Construye el coeficiente de ruido multiplicativo aplicado únicamente al compartimento Cf.
def diffusion(state, p: Tr0Parameters) -> np.ndarray:
    """Un único proceso browniano escalar; NfH(n)=Cf(n) en el bucle de integración original."""
    x = _state(state)
    result = np.zeros(9)        # Los otros ocho compartimentos no reciben ruido directamente.
    result[4] = p.sigma * x[4]  # Coeficiente sigma*Cf que el integrador multiplica por dW; sigma en años^(-1/2).
    return result

# # END # #
