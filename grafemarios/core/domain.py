"""Tipos de dominio inmutables (T-01)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any

SPEC_ID = "GRS-ANILLO-001"
AUTO_RULE_ID = "AUTO-001"


class Graphemary(StrEnum):
    UNIFICADO = "unificado"
    RAGUILEO = "raguileo"
    AZUMCHEFE = "azumchefe"


# Orden fijo de resolucion y de listados (auto_mode.list_order).
GRAPHEMARY_ORDER: tuple[Graphemary, ...] = (
    Graphemary.UNIFICADO,
    Graphemary.RAGUILEO,
    Graphemary.AZUMCHEFE,
)


class SegmentStatus(StrEnum):
    OK = "ok"
    UNKNOWN = "unknown"


class UnknownReason(StrEnum):
    OUT_OF_INVENTORY = "out_of_inventory"
    HYBRID_OR_COLLIDING = "hybrid_or_colliding_sequence"
    AMBIGUOUS = "ambiguous_across_graphemaries"
    UNDECIDED_RULE = "undecided_rule"
    UNSUPPORTED_CASE = "unsupported_case_pattern"
    EXPRESSIVE_MARK = "expressive_mark_without_equivalent"


# unknown_precedence: clase b descarta el grafemario; clase c es "plausible sin salida".
CLASS_B_REASONS = frozenset(
    {
        UnknownReason.OUT_OF_INVENTORY,
        UnknownReason.HYBRID_OR_COLLIDING,
        UnknownReason.UNSUPPORTED_CASE,
    }
)
CLASS_C_REASONS = frozenset({UnknownReason.UNDECIDED_RULE, UnknownReason.EXPRESSIVE_MARK})


def parse_source(value: str | None) -> Graphemary | None:
    """Convierte `declared_source` en un grafemario; None o 'auto' -> None (modo auto)."""
    if value is None:
        return None
    key = value.strip().lower()
    if key in ("", "auto"):
        return None
    if key == "azümchefe":
        key = "azumchefe"
    try:
        return Graphemary(key)
    except ValueError:
        raise ValueError(f"grafemario desconocido: {value!r}") from None


@dataclass(frozen=True, slots=True)
class Location:
    page: int
    line: int
    offset: int

    def __post_init__(self) -> None:
        if self.page < 1 or self.line < 1 or self.offset < 0:
            raise ValueError("location fuera de rango (page>=1, line>=1, offset>=0)")

    def to_dict(self) -> dict[str, int]:
        return {"page": self.page, "line": self.line, "offset": self.offset}


@dataclass(frozen=True, slots=True)
class Token:
    text: str
    location: Location


@dataclass(frozen=True, slots=True)
class Candidate:
    graphemary: Graphemary
    normalized: str | None

    def to_dict(self) -> dict[str, Any]:
        return {"graphemary": str(self.graphemary), "normalized": self.normalized}


@dataclass(frozen=True, slots=True)
class Segment:
    status: SegmentStatus
    original: str
    normalized: str | None
    source_graphemary: Graphemary | tuple[Graphemary, ...] | None
    location: Location
    rule_ids: tuple[str, ...]
    unknown_reason: UnknownReason | None = None
    candidates: tuple[Candidate, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        source: Any
        if self.source_graphemary is None:
            source = None
        elif isinstance(self.source_graphemary, tuple):
            source = [str(g) for g in self.source_graphemary]
        else:
            source = str(self.source_graphemary)
        return {
            "status": str(self.status),
            "original": self.original,
            "normalized": self.normalized,
            "source_graphemary": source,
            "location": self.location.to_dict(),
            "rule_ids": list(self.rule_ids),
            "unknown_reason": None if self.unknown_reason is None else str(self.unknown_reason),
            "candidates": [c.to_dict() for c in self.candidates],
        }


@dataclass(frozen=True, slots=True)
class NormalizationResult:
    text: str
    segments: tuple[Segment, ...]
