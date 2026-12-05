"""Original M1 budget type, distinct from historical M0 budget."""
from __future__ import annotations
from dataclasses import dataclass
import time
BUDGET = {'starts': 6, 'max_simulations': 3000, 'max_seconds': 600.0, 'simulations_per_start': 500, 'block_nfev': [10, 15, 35], 'strict_seconds': 60.0, 'diagnostic_max_simulations': 120}

class BudgetExhausted(RuntimeError):
    pass

BudgetExhausted.__module__ = 'hpv.models.tr4.time_varying_beta_calibration'

@dataclass
class Budget:
    max_simulations: int = BUDGET['max_simulations']
    seconds: float = BUDGET['max_seconds']
    simulations: int = 0
    started: float = 0.0

    def __post_init__(self):
        if not self.started:
            self.started = time.perf_counter()

    def check(self):
        if time.perf_counter() - self.started >= self.seconds:
            raise BudgetExhausted('Predeclared global wall-clock budget exhausted')

    def reserve(self):
        self.check()
        if self.simulations >= self.max_simulations:
            raise BudgetExhausted('Predeclared global simulation budget exhausted')
        self.simulations += 1

Budget.__module__ = 'hpv.models.tr4.time_varying_beta_calibration'

