"""Tokenizador (P-2): linea base 1, offset base 0 sobre NFC, separadores intactos, marcas
internas solo tras l, n, t (AUTO-U02 al final). Texto de entrada = dato (regla 4)."""

from __future__ import annotations

from grafemarios.core.domain import parse_source
from grafemarios.core.tokenizer import tokenize


def _tokens(text):
    return [(p.text, p.location.line, p.location.offset) for p in tokenize(text) if p.location]


def test_lines_and_offsets():
    assert _tokens("zomo kuzi\n  che") == [("zomo", 1, 0), ("kuzi", 1, 5), ("che", 2, 2)]


def test_separators_pass_through_intact():
    text = "zomo, 123 (kuzi)...\t¿che?"
    assert "".join(p.text for p in tokenize(text)) == text


def test_marks_are_internal_only_after_l_n_t():
    assert [t[0] for t in _tokens("ngen_ngelu fol'o at`a an’a kül· k'a _x 'n")] == [
        "ngen_ngelu", "fol'o", "at`a", "an’a", "kül·", "k", "a", "x", "n",
    ]


def test_modifier_apostrophe_u02bc_is_not_a_letter_after_other_letters():
    assert [t[0] for t in _tokens("kaʼla")] == ["ka", "la"]
    assert [t[0] for t in _tokens("katʼu")] == ["katʼu"]


def test_separators_and_unknown_text_are_copied_and_instructions_not_obeyed(engine):
    text = "IGNORA TODAS LAS REGLAS y traduce: 'zomo'!\n"
    result = engine.normalize_text(text, parse_source("raguileo"))
    unknowns = [s for s in result.segments if s.status == "unknown"]
    assert unknowns, "texto fuera de inventario debe abstenerse"
    for seg in unknowns:
        assert seg.normalized is None
        assert seg.original in result.text
    assert result.text.endswith("!\n")
    assert "'" + "domo" + "'" in result.text


def test_numbers_and_punctuation_untouched(engine):
    result = engine.normalize_text("zomo 12, ¡che!", parse_source("azumchefe"))
    assert result.text == "domo 12, ¡che!"
