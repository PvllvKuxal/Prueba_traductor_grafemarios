"""Motor: orquesta pre-normalizacion, tokenizacion, conversion, unknown y auto.

Determinista: tabla de reglas explicita; sin modelos, azar ni heuristicas.
Nota sobre PRE-001/UNI-003: se registran en `rule_ids` solo cuando `convert_token`
recibe un token que NFC modifica; `normalize_text` ya trabaja sobre texto NFC.
"""

from __future__ import annotations

from collections.abc import Mapping

from .auto import GraphemaryResult, resolve_auto
from .casing import CasePattern, apply_case, classify_case, to_lower
from .converter import UnitKind, render, segment_units
from .domain import (
    GRAPHEMARY_ORDER,
    Graphemary,
    Location,
    NormalizationResult,
    Segment,
    SegmentStatus,
)
from .ports import SegmentSink, TableSource
from .tables import GraphemaryTable, parse_table
from .tokenizer import APOSTROPHES, FINAL_MARKS, tokenize
from .unicode_policy import to_nfc
from .unknown import collect_causes

PRE_001 = "PRE-001"
PRE_002 = "PRE-002"
UNI_003 = "UNI-003"
_COMBINING_MACRON_BELOW = "̱"


class Engine:
    def __init__(self, tables: Mapping[Graphemary, GraphemaryTable]) -> None:
        missing = [g for g in GRAPHEMARY_ORDER if g not in tables]
        if missing:
            raise ValueError(f"faltan tablas para: {', '.join(missing)}")
        self._tables = dict(tables)

    @classmethod
    def from_source(cls, source: TableSource) -> Engine:
        return cls({g: parse_table(source.load(g)) for g in GRAPHEMARY_ORDER})

    # -- una unidad -------------------------------------------------------
    def convert_token(
        self, raw: str, declared: Graphemary | None, location: Location
    ) -> Segment:
        token = to_nfc(raw)
        pre_ids: list[str] = []
        if token != raw:
            pre_ids.append(PRE_001)
            if _COMBINING_MACRON_BELOW in raw:
                pre_ids.append(UNI_003)
        case = classify_case(token)
        targets = GRAPHEMARY_ORDER if declared is None else (declared,)
        results = {g: self._analyze(g, token, case) for g in targets}

        if declared is None:
            return resolve_auto(results, token, location, tuple(pre_ids))

        result = results[declared]
        if result.causes:
            first = result.causes[0]
            return Segment(
                SegmentStatus.UNKNOWN,
                token,
                None,
                declared,
                location,
                tuple(c.rule_id for c in result.causes),
                first.reason,
            )
        ids = tuple(dict.fromkeys([*pre_ids, *result.rule_ids]))
        return Segment(SegmentStatus.OK, token, result.normalized, declared, location, ids)

    def _analyze(
        self, graphemary: Graphemary, token: str, case: CasePattern | None
    ) -> GraphemaryResult:
        lowered = to_lower(token)
        final_mark = (
            len(lowered) >= 2 and lowered[-1] in FINAL_MARKS and lowered[-2] in "lnt"
        )
        body = lowered[:-1] if final_mark else lowered
        canonical = "".join("'" if c in APOSTROPHES else c for c in body)
        units = segment_units(self._tables[graphemary], canonical)
        causes = collect_causes(units, unsupported_case=case is None, final_mark=final_mark)
        if causes or case is None:
            return GraphemaryResult(graphemary, None, (), causes)

        ids: list[str] = []
        if any(u.kind is UnitKind.CONVERT for u in units) and any(
            c in APOSTROPHES and c != "'" for c in body
        ):
            ids.append(PRE_002)
        ids.extend(u.rule_id for u in units)
        normalized = apply_case(case, render(units))
        return GraphemaryResult(graphemary, normalized, tuple(dict.fromkeys(ids)))

    # -- un texto ---------------------------------------------------------
    def normalize_text(
        self,
        text: str,
        declared: Graphemary | None,
        page: int = 1,
        sink: SegmentSink | None = None,
    ) -> NormalizationResult:
        nfc = to_nfc(text)
        out: list[str] = []
        segments: list[Segment] = []
        for piece in tokenize(nfc, page):
            if piece.location is None:
                out.append(piece.text)
                continue
            segment = self.convert_token(piece.text, declared, piece.location)
            segments.append(segment)
            out.append(segment.normalized if segment.normalized is not None else piece.text)
        if sink is not None:
            sink.write(segments)
        return NormalizationResult("".join(out), tuple(segments))
