"""Compare existing Tr4, Tr6 and Tr8 annual predictions without simulating."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.comparison_tr4_tr6_tr8 import main


if __name__ == "__main__":
    main()
