"""Run Tr8 F1/G with central HPV16 waning against SICAM."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.tr8.selected_waning import main


if __name__ == "__main__":
    main()
