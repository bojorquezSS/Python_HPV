"""Lanzador Tr0_eB; no contiene lógica científica."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"src"))
from hpv.calibrations.Tr0.Tr0_eB.experiment import main
if __name__ == "__main__":
    main()
