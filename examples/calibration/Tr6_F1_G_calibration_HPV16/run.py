"""Calibrate four independent Tr6 F1/G scenarios with fixed central HPV16 omega."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.tr6.calibrate_selected_waning import main


if __name__ == "__main__":
    main()
