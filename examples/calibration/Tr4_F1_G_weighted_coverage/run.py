"""Recalibrate Tr4 F1/G and draw results with the recovered graphical format."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.tr4.selected.weighted_coverage_calibration import main


if __name__ == "__main__":
    main()
