"""Generate the selected Tr4 F1/G comparison with SICAM (2016–2023)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from hpv.calibrations.tr4.selected.comparison_sicam import main


if __name__ == "__main__":
    main()
