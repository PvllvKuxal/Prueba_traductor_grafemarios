"""Segmentacion y conversion de una sola pasada (T-05; pipeline P-5 y P-6).

De izquierda a derecha, en cada posicion se prueba primero toda unidad de
longitud 2 de la tabla (conversion o unknown) y despues las de longitud 1.
No se usan letras como marcadores temporales: la salida se arma por unidades.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from .domain import UnknownReason
from .tables import GraphemaryTable


class UnitKind(StrEnum):
    CONVERT = "convert"
    UNKNOWN = "unknown"
    OUT_OF_INVENTORY = "out_of_inventory"


AUTO_U01 = "AUTO-U01"


@dataclass(frozen=True, slots=True)
class Unit:
    kind: UnitKind
    text: str
    rule_id: str
    output: str | None = None
    reason: UnknownReason | None = None


def segment_units(table: GraphemaryTable, body: str) -> tuple[Unit, ...]:
    """`body` esta en minuscula NFC con ’ ʼ ya reducidos a '."""
    units: list[Unit] = []
    i = 0
    n = len(body)
    while i < n:
        for length in (2, 1):
            chunk = body[i : i + length]
            if len(chunk) != length:
                continue
            conv = table.conversions.get(chunk)
            if conv is not None:
                units.append(Unit(UnitKind.CONVERT, chunk, conv.rule_id, conv.output))
                i += length
                break
            unk = table.unknowns.get(chunk)
            if unk is not None:
                units.append(Unit(UnitKind.UNKNOWN, chunk, unk.rule_id, None, unk.reason))
                i += length
                break
        else:
            units.append(
                Unit(
                    UnitKind.OUT_OF_INVENTORY,
                    body[i],
                    AUTO_U01,
                    None,
                    UnknownReason.OUT_OF_INVENTORY,
                )
            )
            i += 1
    return tuple(units)


def render(units: tuple[Unit, ...]) -> str:
    """Une las salidas de las unidades de conversion (sin caja ni unknown)."""
    return "".join(u.output or "" for u in units if u.kind is UnitKind.CONVERT)
