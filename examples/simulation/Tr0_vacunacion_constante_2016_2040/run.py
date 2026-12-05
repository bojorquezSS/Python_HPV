"""Ejecuta Tr0 con coberturas constantes desde 2016 y compara con el experimento A."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from hpv.experiments.tr0.constant_vaccination_2016_2040 import main


# Inicia el nuevo experimento sin sobrescribir simulaciones previas.
if __name__ == "__main__":
    main()
