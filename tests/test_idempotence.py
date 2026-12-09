"""AC-02: idempotencia. Unificado canonico NFC sale identico; normalizar dos veces una
salida ok da la misma salida. Tambien NFC y NFD dan el mismo resultado (PRE-001)."""

from __future__ import annotations

import json
import random
import unicodedata

from grafemarios.adapters.json_tables import JsonTableSource
from grafemarios.core.domain import GRAPHEMARY_ORDER, Graphemary, Location, parse_source

LOC = Location(1, 1, 0)


def _inventory(graphemary: Graphemary) -> list[str]:
    raw = JsonTableSource().load(graphemary)
    return [e["input"] for e in raw["units"]]


def test_unificado_inventory_is_fixed_point(engine):
    canonical = [u for u in _inventory(Graphemary.UNIFICADO) if len(u) == 1 or u in ("ch", "ll", "ng", "tr")]
    for unit in canonical:
        seg = engine.convert_token(unit, Graphemary.UNIFICADO, LOC)
        assert seg.normalized == unit, unit
        title = engine.convert_token(unit.capitalize(), Graphemary.UNIFICADO, LOC)
        assert title.normalized == unit.capitalize()


def test_output_of_ok_segments_is_a_fixed_point_in_unificado(engine):
    rnd = random.Random(20261209)
    for graphemary in (Graphemary.RAGUILEO, Graphemary.AZUMCHEFE):
        units = [u for u in _inventory(graphemary)]
        checked = 0
        for _ in range(4000):
            word = "".join(rnd.choice(units) for _ in range(rnd.randint(1, 6)))
            seg = engine.convert_token(word, graphemary, LOC)
            if seg.status != "ok":
                continue
            again = engine.convert_token(seg.normalized, Graphemary.UNIFICADO, LOC)
            assert again.status == "ok", (graphemary, word, seg.normalized)
            assert again.normalized == seg.normalized, (graphemary, word)
            checked += 1
        assert checked > 500


def test_golden_ok_outputs_are_idempotent(engine, golden_cases):
    for case in golden_cases:
        if case["n"] is None:
            continue
        seg = engine.convert_token(case["n"], Graphemary.UNIFICADO, LOC)
        assert seg.status == "ok" and seg.normalized == case["n"], case["id"]


def test_nfc_and_nfd_give_same_result(engine, golden_cases):
    for case in golden_cases:
        nfd = unicodedata.normalize("NFD", case["t"])
        declared = parse_source(case["s"])
        a = engine.normalize_text(case["t"], declared)
        b = engine.normalize_text(nfd, declared)
        assert a.text == b.text, case["id"]
        assert [s.status for s in a.segments] == [s.status for s in b.segments], case["id"]
        assert [s.original for s in a.segments] == [s.original for s in b.segments]


def test_normalization_form_is_nfc_single_place():
    from grafemarios.core import unicode_policy

    assert unicode_policy.NORMALIZATION_FORM == "NFC"
    assert json.dumps(unicode_policy.to_nfc("ṉ")) == json.dumps("ṉ")
    assert [g for g in GRAPHEMARY_ORDER] == ["unificado", "raguileo", "azumchefe"]
