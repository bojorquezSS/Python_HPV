"""Genera seis paneles y un CSV anual a partir del contrafactual Tr0 guardado."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from hpv.experiments.contrafactual.tr0_historical_incidence import main


# Posprocesa las trayectorias existentes sin ejecutar simulaciones ni recalibraciones.
if __name__ == "__main__":
    main()
