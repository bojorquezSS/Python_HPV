"""Compara ambas formulaciones de Tr0 con parámetros fijos; no calibra."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"src"))
from hpv.experiments.tr0.vaccination_sensitivity import main

if __name__ == "__main__":
    main()
