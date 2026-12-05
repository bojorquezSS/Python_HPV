"""Genera las figuras principales desde las trayectorias archivadas de Tr0."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from hpv.experiments.tr0.vaccination_figures import main


# Regenera solo las figuras principales sin ejecutar simulaciones.
if __name__ == "__main__":
    main()
