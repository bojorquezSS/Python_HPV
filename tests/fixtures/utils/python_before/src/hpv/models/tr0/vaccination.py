"""Seven F_Set_EsqVac.m scenarios; coverage is not a vaccination rate."""
from dataclasses import dataclass
import numpy as np

_COVERAGES = ((0, 0), (0.48, 0), (0.70, 0), (0.90, 0),
              (0.48, 0.20), (0.70, 0.40), (0.90, 0.90))

@dataclass(frozen=True)
class VaccinationScenario:
    case: int
    coverage_f: float
    coverage_m: float
    kF: float
    kM: float
    target_years: float

def coverage_to_rate(coverage, target_years: float = 1.0):
    """-log(1-c)/T [year^-1], literal F_Cobertura_a_Tasa.m."""
    values = np.asarray(coverage, dtype=float)
    if not np.all(np.isfinite(values)) or np.any(values < 0) or np.any(values >= 1):
        raise ValueError("Coverage must be finite and satisfy 0 <= c < 1.")
    if not np.isfinite(target_years) or target_years <= 0:
        raise ValueError("target_years must be finite and positive.")
    rates = -np.log(1 - values) / target_years
    return np.where(rates == 0, 0.0, rates)

def vaccination_scenario(case: int = 0, target_years: float = 1.0) -> VaccinationScenario:
    if isinstance(case, (bool, np.bool_)) or not isinstance(case, (int, np.integer)) or not 0 <= case <= 6:
        raise ValueError("case must be an integer from 0 to 6.")
    cf, cm = _COVERAGES[case]
    kf, km = coverage_to_rate([cf, cm], target_years)
    return VaccinationScenario(int(case), cf, cm, float(kf), float(km), float(target_years))
