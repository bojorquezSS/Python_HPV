"""Objetivos centrales y conversión operativa con escalas SICAM fijas de 2016."""
from dataclasses import dataclass
import numpy as np

INDICATORS = ("HPV_f", "HPV_m", "LSIL", "HSIL", "CC")

@dataclass(frozen=True)
class Observations:
    targets: np.ndarray
    scales: np.ndarray
    male_factor: float
    classification: tuple = ("observado", "derivado", "observado", "observado", "reconstruido")

# Recupera objetivos sin duplicar los datos ni ejecutar ajustes centrales.
def from_dataset(dataset):
    o = dataset.inputs.original_data
    i = int(np.flatnonzero(dataset.inputs.configurations["historical_years"] == 2016)[0])
    f, m = float(o["sicam"]["Pob_F"][i]), float(o["sicam"]["Pob_M"][i])
    targets = np.array([o["sicam"]["casos_HPV_f"][i],
                        dataset.transmission.estimated.casos_HPV_m[i],
                        o["lesions"]["casos_LSIL"][i], o["lesions"]["casos_HSIL"][i],
                        dataset.progression.reconstructed.casos_CC_2016], float)
    if np.any(targets <= 0) or not np.all(np.isfinite(targets)) or min(f, m) <= 0:
        raise ValueError("Invalid central targets or reference populations")
    return Observations(targets, np.array([f, m, f, f, f]),
                        float(dataset.transmission.estimated.factor_HPV_m))
