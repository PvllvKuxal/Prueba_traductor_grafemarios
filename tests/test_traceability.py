"""AC-06: trazabilidad. Cada segmento lleva original, location, source_graphemary y
rule_ids no vacios y existentes en GRS-ANILLO-001; las tablas declaran su spec_id."""

from __future__ import annotations

from grafemarios.adapters.json_tables import JsonTableSource
from grafemarios.core.domain import GRAPHEMARY_ORDER, SPEC_ID, Location, parse_source

# Ids de GRS-ANILLO-001 (pre_normalization, rules, unknown_rules, auto_mode).
VALID_RULE_IDS = frozenset(
    {"PRE-001", "PRE-002", "AUTO-001", "AUTO-U01", "AUTO-U02", "CASE-001", "UNI-U01"}
    | {f"RAG-{n:03d}" for n in range(1, 12)}
    | {f"AZU-{n:03d}" for n in range(1, 10)}
    | {f"UNI-{n:03d}" for n in range(1, 6)}
    | {f"RAG-U{n:02d}" for n in range(1, 9)}
    | {"AZU-U01", "AZU-U02", "AZU-U03", "AZU-U04", "AZU-U06"}
)


def test_tables_declare_spec_id_and_rule_ids():
    source = JsonTableSource()
    for g in GRAPHEMARY_ORDER:
        raw = source.load(g)
        assert raw["spec_id"] == SPEC_ID
        assert raw["graphemary"] == g.value
        for entry in [*raw["units"], *raw["unknown_units"]]:
            assert entry["rule_id"] in VALID_RULE_IDS, entry


def test_every_segment_is_traceable(engine, golden_cases):
    for case in golden_cases:
        page, line, offset = case["loc"]
        location = Location(page, line, offset)
        segment = engine.convert_token(case["t"], parse_source(case["s"]), location)
        assert segment.original
        assert segment.location == location
        assert segment.rule_ids, case["id"]
        assert set(segment.rule_ids) <= VALID_RULE_IDS, (case["id"], segment.rule_ids)
        if case["s"] not in (None, "auto"):
            assert segment.source_graphemary == parse_source(case["s"])
        if segment.status == "ok":
            assert segment.source_graphemary is not None
            assert segment.unknown_reason is None and not segment.candidates


def test_normalize_text_returns_ordered_segments_with_locations(engine):
    result = engine.normalize_text("zomo kuzi\nzomo", parse_source("azumchefe"), page=3)
    assert [(s.location.page, s.location.line, s.location.offset) for s in result.segments] == [
        (3, 1, 0),
        (3, 1, 5),
        (3, 2, 0),
    ]
    assert result.text == "domo kudi\ndomo"
