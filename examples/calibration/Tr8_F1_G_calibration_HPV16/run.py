"""Transfer the four Tr6-calibrated solutions to Tr8 with km=0 and Vm0=0."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.tr8.transfer_tr6_calibration import main


if __name__ == "__main__":
    main()
