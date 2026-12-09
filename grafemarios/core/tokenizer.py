"""Tokenizador (T-04; pipeline P-2). Opera sobre texto ya NFC.

Token = secuencia maxima de letras (L*), marcas combinantes (M*) y marcas internas
permitidas. `_` y las marcas ' ’ ʼ ` · solo son parte del token inmediatamente
despues de l, n o t (cualquier caja). Todo lo demas es separador y pasa intacto.
Linea base 1, offset base 0 en caracteres NFC desde el inicio de la linea.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import Literal

from .domain import Location, Token

UNDERSCORE = "_"
APOSTROPHES = frozenset("'’ʼ")  # ' ’ ʼ  (PRE-002)
GRAVE = "`"
MIDDLE_DOT = "·"
FINAL_MARKS = frozenset("'’ʼ`·")  # marcas que activan AUTO-U02 al final
INTERNAL_MARKS = frozenset(UNDERSCORE) | FINAL_MARKS
VARIANT_BASES = frozenset("lntLNT")


def is_word_char(ch: str) -> bool:
    """Letra o marca combinante; las marcas internas se tratan aparte (ʼ es Lm)."""
    if ch in INTERNAL_MARKS:
        return False
    return unicodedata.category(ch)[0] in ("L", "M")


@dataclass(frozen=True, slots=True)
class Piece:
    kind: Literal["token", "separator"]
    text: str
    location: Location | None = None

    @property
    def token(self) -> Token | None:
        if self.kind == "token" and self.location is not None:
            return Token(self.text, self.location)
        return None


def tokenize(text: str, page: int = 1) -> tuple[Piece, ...]:
    pieces: list[Piece] = []
    n = len(text)
    i = 0
    line = 1
    line_start = 0
    sep_start: int | None = None
    while i < n:
        ch = text[i]
        if not is_word_char(ch):
            if sep_start is None:
                sep_start = i
            if ch == "\n":
                line += 1
                line_start = i + 1
            i += 1
            continue
        if sep_start is not None:
            pieces.append(Piece("separator", text[sep_start:i]))
            sep_start = None
        j = i + 1
        while j < n:
            nxt = text[j]
            if is_word_char(nxt):
                j += 1
            elif nxt in INTERNAL_MARKS and text[j - 1] in VARIANT_BASES:
                j += 1
            else:
                break
        pieces.append(Piece("token", text[i:j], Location(page, line, i - line_start)))
        i = j
    if sep_start is not None:
        pieces.append(Piece("separator", text[sep_start:]))
    return tuple(pieces)
