"""Lanzador del experimento Tr0_eA; la lógica científica reside en src/hpv."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"src"))

from hpv.calibrations.Tr0.Tr0_eA.experiment import main

if __name__ == "__main__":
    main()
