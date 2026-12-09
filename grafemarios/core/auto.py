"""Resolutor del modo auto, AUTO-001 (T-08). Sin heuristicas ni contexto.

Clasifica el resultado de cada grafemario: (a) valido, (b) descartado (alguna causa
de clase b), (c) plausible sin salida (solo causas de clase c).
"""

from __future__ import annotations

from dataclasses import dataclass

from .domain import (
    AUTO_RULE_ID,
    GRAPHEMARY_ORDER,
    Candidate,
    Graphemary,
    Location,
    Segment,
    SegmentStatus,
    UnknownReason,
)
from .unknown import Cause


@dataclass(frozen=True, slots=True)
class GraphemaryResult:
    graphemary: Graphemary
    normalized: str | None  # None si hay causas
    rule_ids: tuple[str, ...]  # reglas aplicadas (ok) o causas (unknown)
    causes: tuple[Cause, ...] = ()

    @property
    def is_valid(self) -> bool:
        return not self.causes

    @property
    def is_discarded(self) -> bool:
        return any(c.is_class_b for c in self.causes)

    @property
    def is_plausible_without_output(self) -> bool:
        return bool(self.causes) and not self.is_discarded


def _dedupe(ids: list[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(ids))


def _unknown(
    original: str,
    location: Location,
    reason: UnknownReason,
    rule_ids: tuple[str, ...],
    candidates: tuple[Candidate, ...] = (),
) -> Segment:
    return Segment(
        SegmentStatus.UNKNOWN, original, None, None, location, rule_ids, reason, candidates
    )


def resolve_auto(
    results: dict[Graphemary, GraphemaryResult],
    original: str,
    location: Location,
    pre_ids: tuple[str, ...] = (),
) -> Segment:
    ordered = [results[g] for g in GRAPHEMARY_ORDER]
    valid = [r for r in ordered if r.is_valid]
    plausible = [r for r in ordered if r.is_plausible_without_output]

    if plausible:
        if valid:
            candidates = tuple(
                Candidate(r.graphemary, r.normalized) for r in ordered if r.is_valid
            ) + tuple(Candidate(r.graphemary, None) for r in plausible)
            # Mantener el orden unificado, raguileo, azumchefe en los candidatos.
            candidates = tuple(
                sorted(candidates, key=lambda c: GRAPHEMARY_ORDER.index(c.graphemary))
            )
            return _unknown(
                original,
                location,
                UnknownReason.AMBIGUOUS,
                (AUTO_RULE_ID,),
                candidates,
            )
        first = plausible[0]
        return _unknown(
            original,
            location,
            first.causes[0].reason,
            _dedupe([AUTO_RULE_ID, *(c.rule_id for c in first.causes)]),
        )

    outputs = {r.normalized for r in valid}
    if len(outputs) == 1:
        sources = tuple(r.graphemary for r in valid)
        ids = _dedupe([AUTO_RULE_ID, *pre_ids, *(i for r in valid for i in r.rule_ids)])
        return Segment(
            SegmentStatus.OK,
            original,
            next(iter(outputs)),
            sources,
            location,
            ids,
        )
    if len(outputs) > 1:
        candidates = tuple(Candidate(r.graphemary, r.normalized) for r in valid)
        return _unknown(
            original, location, UnknownReason.AMBIGUOUS, (AUTO_RULE_ID,), candidates
        )

    first_discarded = ordered[0]  # todo (b): razon del primero en orden unificado, raguileo, azumchefe
    return _unknown(
        original,
        location,
        first_discarded.causes[0].reason,
        _dedupe([AUTO_RULE_ID, *(c.rule_id for c in first_discarded.causes)]),
    )
