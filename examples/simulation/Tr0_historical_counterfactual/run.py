"""Ejecuta el contrafactual histórico de Tr0 con la calibración eA seleccionada."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from hpv.experiments.contrafactual.tr0_historical import main


# Inicia la ejecución sin recalibrar ni habilitar proyecciones posteriores a 2023.
if __name__ == "__main__":
    main()
