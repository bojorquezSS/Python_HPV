"""Mapeo de la trayectoria común a los compartimentos existentes."""
import numpy as np

# Inserta vacunados nulos conservando los estados y sus totales originales.
def model_state(state, model="tr4"):
    x = np.asarray(state, float)
    if x.shape != (7,) or not np.all(np.isfinite(x)) or np.any(x < 0):
        raise ValueError("Seven finite nonnegative shared states required")
    sf, infected, low, high, cancer, sm, im = x
    if model in ("tr4", "tr6"):
        return np.array([sf, 0., infected, low, high, cancer, sm, im])
    if model == "tr8":
        return np.array([sf, 0., infected, low, high, cancer, sm, 0., im])
    raise ValueError("model must be tr4, tr6 or tr8")
