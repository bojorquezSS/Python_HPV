"""Punto de entrada científico del experimento F1; componentes comunes de Tr0 reutilizados."""
from ..selected_references import ReferenceExperiment, execute as _execute, main as _main
from ..Tr0_eA.experiment import Config

def execute(config=Config(), output_root=None):
    return _execute("F1", config, output_root)

def main(argv=None):
    return _main("F1", argv)
