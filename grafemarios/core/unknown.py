"""Detector de unknown y orden de causas (T-06; unknown_precedence, Q-06 opcion 1).

Dentro de un grafemario: clase b (descarta) antes que clase c. Entre causas de la
misma clase: CASE-001, luego AUTO-U02 y despues las unidades de izquierda a derecha.
`rule_ids` lista todas las causas en ese orden (sin repetir ids) y `unknown_reason`
es la de la primera.
"""

from __future__ import annotations

from dataclasses import dataclass

from .converter import Unit, UnitKind
from .domain import CLASS_B_REASONS, UnknownReason

CASE_001 = "CASE-001"
AUTO_U02 = "AUTO-U02"


@dataclass(frozen=True, slots=True)
class Cause:
    rule_id: str
    reason: UnknownReason

    @property
    def is_class_b(self) -> bool:
        return self.reason in CLASS_B_REASONS


def collect_causes(
    units: tuple[Unit, ...], *, unsupported_case: bool, final_mark: bool
) -> tuple[Cause, ...]:
    causes: list[Cause] = []
    if unsupported_case:
        causes.append(Cause(CASE_001, UnknownReason.UNSUPPORTED_CASE))
    if final_mark:
        causes.append(Cause(AUTO_U02, UnknownReason.OUT_OF_INVENTORY))
    for unit in units:
        if unit.kind is not UnitKind.CONVERT and unit.reason is not None:
            causes.append(Cause(unit.rule_id, unit.reason))
    ordered = [c for c in causes if c.is_class_b] + [c for c in causes if not c.is_class_b]
    seen: set[str] = set()
    unique: list[Cause] = []
    for cause in ordered:
        if cause.rule_id not in seen:
            seen.add(cause.rule_id)
            unique.append(cause)
    return tuple(unique)
