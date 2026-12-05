"""Punto de entrada científico del experimento G; componentes comunes de Tr0 reutilizados."""
from ..selected_references import ReferenceExperiment, execute as _execute, main as _main
from ..Tr0_eA.experiment import Config

def execute(config=Config(), output_root=None):
    return _execute("G", config, output_root)

def main(argv=None):
    return _main("G", argv)
