"""Compare calibrated Tr4/Tr6 solutions and their Tr8 transfers using saved CSVs."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "src"))

from hpv.calibrations.comparison_calibrated_tr4_tr6_tr8 import main


if __name__ == "__main__":
    main()
