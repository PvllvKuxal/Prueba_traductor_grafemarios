"""Politica de mayusculas (T-07; pipeline P-4 y P-7).

Patrones aceptados: lower, title (solo la primera letra en mayuscula) y upper
(dos o mas letras, todas en mayuscula). Cualquier otro patron es CASE-001.
Solo cuentan las letras del token; marcas internas y combinantes no cuentan.
"""

from __future__ import annotations

import unicodedata
from enum import StrEnum

from .tokenizer import INTERNAL_MARKS
from .unicode_policy import to_nfc


class CasePattern(StrEnum):
    LOWER = "lower"
    TITLE = "title"
    UPPER = "upper"


def classify_case(token: str) -> CasePattern | None:
    """Devuelve el patron de caja o None si no esta soportado (CASE-001)."""
    letters = [
        c for c in token if c not in INTERNAL_MARKS and unicodedata.category(c)[0] == "L"
    ]
    uppers = [c.isupper() for c in letters]
    lowers = [c.islower() for c in letters]
    n_upper = sum(uppers)
    if n_upper == 0:
        return CasePattern.LOWER
    if uppers[0] and n_upper == 1:
        return CasePattern.TITLE
    if n_upper >= 2 and not any(lowers):
        return CasePattern.UPPER
    return None


def to_lower(token: str) -> str:
    return to_nfc(token.lower())


def apply_case(pattern: CasePattern, converted: str) -> str:
    """Reaplica la caja sobre la salida en Unificado (ya en minuscula)."""
    if pattern is CasePattern.LOWER or not converted:
        return converted
    if pattern is CasePattern.TITLE:
        return to_nfc(converted[0].upper() + converted[1:])
    return to_nfc(converted.upper())
