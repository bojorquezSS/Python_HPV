"""Simulate selected Tr4 F1/G with explicit coverage/rate vaccination weighting."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.tr4.selected.vaccination_simulation import main


if __name__ == "__main__":
    main()
