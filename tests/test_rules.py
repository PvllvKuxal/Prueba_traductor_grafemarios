"""Cada regla del inventario tiene al menos una prueba que cita su `id` (AC-01, AC-04).

Cada fila: (rule_id, grafemario | None para auto, texto, normalizado esperado | None si unknown).
"""

from __future__ import annotations

import pytest

from grafemarios.core.domain import Graphemary as G
from grafemarios.core.domain import Location, parse_source

from conftest import L_BAR, N_BAR, T_BAR, U_UML
from test_traceability import VALID_RULE_IDS

NFD_N = "aṉa"  # n + U+0331 (se compone en NFC)

CASES: list[tuple[str, str | None, str, str | None]] = [
    ("RAG-001", "raguileo", "ca", "cha"),
    ("RAG-002", "raguileo", "za", "da"),
    ("RAG-003", "raguileo", "qa", "ga"),
    ("RAG-004", "raguileo", "ba", L_BAR + "a"),
    ("RAG-005", "raguileo", "ja", "lla"),
    ("RAG-006", "raguileo", "ha", N_BAR + "a"),
    ("RAG-007", "raguileo", "ga", "nga"),
    ("RAG-008", "raguileo", "xa", "tra"),
    ("RAG-009", "raguileo", "va", U_UML + "a"),
    ("RAG-010", "raguileo", "ana", "ana"),
    ("RAG-011", "raguileo", "ta", "ta"),
    ("AZU-001", "azumchefe", "cha", "cha"),
    ("AZU-002", "azumchefe", "za", "da"),
    ("AZU-003", "azumchefe", "qa", "ga"),
    ("AZU-004", "azumchefe", "ga", "nga"),
    ("AZU-005", "azumchefe", "txa", "tra"),
    ("AZU-006", "azumchefe", "nha", N_BAR + "a"),
    ("AZU-007", "azumchefe", "lha", L_BAR + "a"),
    ("AZU-008", "azumchefe", "ana", "ana"),
    ("AZU-009", "azumchefe", "ta", "ta"),
    ("UNI-001", "unificado", "ana", "ana"),
    ("UNI-002", "unificado", "an_a", "a" + N_BAR + "a"),
    ("UNI-003", "unificado", NFD_N, "a" + N_BAR + "a"),
    ("UNI-004", "unificado", "an'a", "a" + N_BAR + "a"),
    ("UNI-005", "unificado", "at'a", "a" + T_BAR + "a"),
    ("PRE-001", "unificado", NFD_N, "a" + N_BAR + "a"),
    ("PRE-002", "unificado", "an’a", "a" + N_BAR + "a"),
    ("RAG-U01", "raguileo", "cha", None),
    ("RAG-U02", "raguileo", "lla", None),
    ("RAG-U03", "raguileo", "nga", None),
    ("RAG-U04", "raguileo", "tra", None),
    ("RAG-U05", "raguileo", "txa", None),
    ("RAG-U06", "raguileo", "sha", None),
    ("RAG-U07", "raguileo", "tha", None),
    ("RAG-U08", "raguileo", "nqa", None),
    ("AZU-U01", "azumchefe", "sha", None),
    ("AZU-U02", "azumchefe", "at'a", None),
    ("AZU-U03", "azumchefe", "nga", None),
    ("AZU-U04", "azumchefe", "tra", None),
    ("AZU-U06", "azumchefe", "nqa", None),
    ("UNI-U01", "unificado", "at·a", None),
    ("AUTO-U01", "unificado", "za", None),
    ("AUTO-U02", "unificado", "lafken'", None),
    ("CASE-001", "raguileo", "mApuce", None),
    ("AUTO-001", None, "zomo", "domo"),
]


@pytest.mark.parametrize(("rule_id", "source", "text", "expected"), CASES, ids=lambda v: str(v)[:24])
def test_rule(engine, rule_id, source, text, expected):
    segment = engine.convert_token(text, parse_source(source), Location(1, 1, 0))
    assert rule_id in segment.rule_ids
    if expected is None:
        assert segment.status == "unknown"
        assert segment.normalized is None
        assert segment.original == text
    else:
        assert segment.status == "ok"
        assert segment.normalized == expected


def test_every_rule_of_the_inventory_has_a_test():
    assert {c[0] for c in CASES} == VALID_RULE_IDS


def test_t_is_never_guessed_as_interdental(engine):
    """RAG-011 / AZU-009: t -> t; la interdental no se adivina."""
    for g in (G.RAGUILEO, G.AZUMCHEFE):
        assert engine.convert_token("pataka", g, Location(1, 1, 0)).normalized == "pataka"
