"""Original competing-hazard quadrature; unchanged operations/tolerances."""
import numpy as np
from scipy.integrate import quad

def competing_probabilities(progression, other, df0, slope):
    """Same linear-calendar hazards, rescaled time for reliable sharp integrands."""
    total = progression + other + df0
    upper = min(total, 60.0)
    survival = lambda v: np.exp(-v - 0.5 * slope * (v / total) ** 2)
    integral = quad(survival, 0, upper, epsabs=1e-13, epsrel=1e-12)[0] / total
    fd = quad(lambda v: (df0 + slope * v / total) * survival(v), 0, upper, epsabs=1e-13, epsrel=1e-12)[0] / total
    values = (progression * integral, other * integral, fd, float(np.exp(-total - 0.5 * slope)))
    assert abs(sum(values) - 1) < 1e-12
    return values

competing_probabilities.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F_report'

