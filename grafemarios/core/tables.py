"""Tablas declarativas por grafemario (T-02). El nucleo las recibe como datos.

Formato (JSON ya parseado por un adaptador):
  {"spec_id": "GRS-ANILLO-001", "graphemary": "raguileo",
   "units":         [{"input": "c", "output": "ch", "rule_id": "RAG-001"}, ...],
   "unknown_units": [{"input": "ch", "rule_id": "RAG-U01", "reason": "hybrid_or_colliding_sequence"}, ...]}
Las unidades de entrada son de longitud 1 o 2; los apostrofos ’ ʼ se escriben como '.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from .domain import SPEC_ID, Graphemary, UnknownReason
from .unicode_policy import to_nfc

MAX_UNIT_LENGTH = 2


@dataclass(frozen=True, slots=True)
class ConversionUnit:
    input: str
    output: str
    rule_id: str


@dataclass(frozen=True, slots=True)
class UnknownUnit:
    input: str
    rule_id: str
    reason: UnknownReason


@dataclass(frozen=True, slots=True)
class GraphemaryTable:
    spec_id: str
    graphemary: Graphemary
    conversions: Mapping[str, ConversionUnit]
    unknowns: Mapping[str, UnknownUnit]


def parse_table(raw: Mapping[str, Any]) -> GraphemaryTable:
    if raw.get("spec_id") != SPEC_ID:
        raise ValueError(f"la tabla debe declarar spec_id {SPEC_ID}")
    graphemary = Graphemary(raw["graphemary"])
    conversions: dict[str, ConversionUnit] = {}
    unknowns: dict[str, UnknownUnit] = {}
    for entry in raw["units"]:
        key = to_nfc(entry["input"])
        _check_key(key, conversions, unknowns)
        rule_id = _rule_id(entry)
        conversions[key] = ConversionUnit(key, to_nfc(entry["output"]), rule_id)
    for entry in raw["unknown_units"]:
        key = to_nfc(entry["input"])
        _check_key(key, conversions, unknowns)
        unknowns[key] = UnknownUnit(key, _rule_id(entry), UnknownReason(entry["reason"]))
    return GraphemaryTable(
        SPEC_ID, graphemary, MappingProxyType(conversions), MappingProxyType(unknowns)
    )


def _rule_id(entry: Mapping[str, Any]) -> str:
    rule_id = entry.get("rule_id")
    if not rule_id:
        raise ValueError(f"entrada sin rule_id: {entry!r}")
    return str(rule_id)


def _check_key(key: str, *tables: Mapping[str, Any]) -> None:
    if not 1 <= len(key) <= MAX_UNIT_LENGTH:
        raise ValueError(f"unidad de longitud no soportada: {key!r}")
    if any(key in t for t in tables):
        raise ValueError(f"unidad duplicada: {key!r}")
