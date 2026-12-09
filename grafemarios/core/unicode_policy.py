"""Politica Unicode (PRE-001): unico lugar donde se decide la forma de normalizacion.

Decision: todo el texto se normaliza a NFC antes de tokenizar. Offsets, `original`
y `normalized` se expresan sobre NFC. NFC compone l/n/t + U+0331 en ḻ ṉ ṯ,
n + U+0303 en ñ y u + U+0308 en ü. La entrada en NFD y en NFC da el mismo resultado.
"""

from __future__ import annotations

import re
import unicodedata

NORMALIZATION_FORM = "NFC"
REPLACEMENT = "�"

# Un sustituto suelto (U+D800..U+DFFF) no es texto valido: no se puede codificar en
# UTF-8 y derribaria cualquier salida. Se sustituye por U+FFFD (que es separador).
_LONE_SURROGATE = re.compile("[\ud800-\udfff]")


def to_nfc(text: str) -> str:
    return unicodedata.normalize(NORMALIZATION_FORM, _LONE_SURROGATE.sub(REPLACEMENT, text))
