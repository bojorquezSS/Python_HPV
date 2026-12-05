"""Ejecuta Tr0 con el último bloque eA constante en 2016–2040 y siete escenarios."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from hpv.experiments.tr0.vaccination_2016_2040 import main


# Inicia el experimento independiente sin sobrescribir calibraciones ni resultados anteriores.
if __name__ == "__main__":
    main()
