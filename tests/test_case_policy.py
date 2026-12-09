"""AC-03: politica de mayusculas (pipeline P-4 y P-7; CASE-001)."""

from __future__ import annotations

import pytest

from grafemarios.core.casing import CasePattern, classify_case
from grafemarios.core.domain import Location, parse_source

from conftest import N_BAR

LOC = Location(1, 1, 0)


@pytest.mark.parametrize(
    ("token", "expected"),
    [
        ("mapuche", CasePattern.LOWER),
        ("Mapuche", CasePattern.TITLE),
        ("M", CasePattern.TITLE),
        ("MAPUCHE", CasePattern.UPPER),
        ("CH", CasePattern.UPPER),
        ("mApuche", None),
        ("CHe", None),
        ("NHamunh", None),
        ("mapucHE", None),
    ],
)
def test_classify_case(token, expected):
    assert classify_case(token) is expected


def test_marks_do_not_count_as_letters():
    assert classify_case("Ngen_ngelu") is CasePattern.TITLE
    assert classify_case("NGEN_NGELU") is CasePattern.UPPER


@pytest.mark.parametrize(
    ("source", "text", "expected"),
    [
        ("raguileo", "Mapuce", "Mapuche"),
        ("raguileo", "MAPUCE", "MAPUCHE"),
        ("raguileo", "Gehgelu", "Ngeṉngelu".replace("ṉ", N_BAR)),
        ("raguileo", "GEHGELU", "NGE" + N_BAR.upper() + "NGELU"),
        ("azumchefe", "Nhamunh", N_BAR.upper() + "amu" + N_BAR),
        ("azumchefe", "TXOMÜ", "TROMÜ"),
        ("azumchefe", "Che", "Che"),
        ("unificado", "NGEN_NGELU", "NGE" + N_BAR.upper() + "NGELU"),
    ],
)
def test_case_is_reapplied_on_output_graphemes(engine, source, text, expected):
    seg = engine.convert_token(text, parse_source(source), LOC)
    assert seg.status == "ok"
    assert seg.normalized == expected


@pytest.mark.parametrize(
    ("source", "text", "rule_ids"),
    [
        ("raguileo", "mApuce", ["CASE-001"]),
        ("raguileo", "mApuche", ["CASE-001", "RAG-U01"]),
        ("azumchefe", "CHe", ["CASE-001"]),
        ("azumchefe", "NHamunh", ["CASE-001"]),
        ("azumchefe", "TXomü", ["CASE-001"]),
    ],
)
def test_other_patterns_are_unknown_with_case_001_first(engine, source, text, rule_ids):
    seg = engine.convert_token(text, parse_source(source), LOC)
    assert seg.status == "unknown"
    assert seg.normalized is None
    assert seg.unknown_reason == "unsupported_case_pattern"
    assert list(seg.rule_ids) == rule_ids
    assert seg.original == text


def test_case_001_precedes_inventory_in_auto(engine):
    seg = engine.convert_token("mApuzugun", None, LOC)
    assert seg.status == "unknown"
    assert seg.unknown_reason == "unsupported_case_pattern"
