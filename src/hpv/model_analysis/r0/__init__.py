"""Números de reproducción deterministas; actualmente implementados para Tr0."""

from .tr0 import basic_reproduction_number, vaccinated_reproduction_number
from .types import ReproductionNumberResult

__all__ = [
    "ReproductionNumberResult",
    "basic_reproduction_number",
    "vaccinated_reproduction_number",
]
