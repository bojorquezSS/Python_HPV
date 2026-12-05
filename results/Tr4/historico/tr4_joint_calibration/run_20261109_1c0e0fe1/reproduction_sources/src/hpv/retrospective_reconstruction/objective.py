"""Mínimos cuadrados relativos y restricción masculina derivada."""
import numpy as np

# Escala por objetivo y aplica pesos al cuadrado del residuo, sin doble conteo masculino.
def residuals(cases, observations, weights):
    r = (np.asarray(cases)-observations.targets)/observations.targets
    r[1] = (cases[1]-observations.male_factor*cases[0])/observations.targets[1]
    return np.sqrt(weights)*r
