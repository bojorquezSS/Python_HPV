"""Reutilización de las derivadas Tr4; no contiene ecuaciones duplicadas."""
import numpy as np
from hpv.models.tr4.equations import derivatives
from .adapters import model_state

# Evalúa siete derivadas mediante el sistema Tr4 con Vf exactamente cero.
def reduced_derivatives(state, parameters, *, demography_mode="original"):
    if parameters.k_f != 0:
        raise ValueError("Reduced backend requires zero vaccination")
    return derivatives(model_state(state), parameters, demography_mode=demography_mode)[[0, 2, 3, 4, 5, 6, 7]]

# Calcula entradas de incidencia; las regresiones no son casos nuevos.
def incidence_flows(state, p):
    sf, infected, low, high, cancer, sm, im = state
    nf, nm = sum(state[:5]), sum(state[5:])
    if nf <= 0 or nm <= 0:
        raise ValueError("Positive population totals required")
    return np.array([p.beta_f*im/nm*sf, p.beta_m*(infected+low+high)/nf*sm,
                     p.PL*infected, p.PH*low, p.PrC*high])
