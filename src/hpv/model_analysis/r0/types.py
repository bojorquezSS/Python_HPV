"""Resultados de reproducción con los parámetros y la procedencia recibidos."""

from dataclasses import dataclass
from typing import Literal

from hpv.data.schema import Metadata


@dataclass(frozen=True)
class ReproductionNumberResult:
    """Valor adimensional; sus diccionarios son copias independientes de la entrada."""

    value: float
    quantity: Literal["R0", "Rv"]
    beta_mode: str
    reference_year: int | None
    parameters: dict[str, float]
    metadata: dict[str, Metadata]
