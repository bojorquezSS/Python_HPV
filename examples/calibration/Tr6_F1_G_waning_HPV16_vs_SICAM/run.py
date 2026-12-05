"""Run the fixed F1/G HPV16 waning experiment against SICAM."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.tr6.selected_waning import main


if __name__ == "__main__":
    main()
