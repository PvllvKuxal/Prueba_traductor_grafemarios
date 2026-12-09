"""PRE-001 / politica Unicode: un sustituto suelto no debe derribar el producto.

Hallazgo F-001 (flow-breaker): `json.loads` acepta "\\udc00"; el texto resultante
no se puede codificar en UTF-8. La politica lo sustituye por U+FFFD.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from grafemarios.adapters.oracle_cli import run_oracle
from grafemarios.core.domain import Graphemary as G
from grafemarios.core.unicode_policy import to_nfc

REPO_ROOT = Path(__file__).resolve().parent.parent
LONE = ["\ud800", "\udc00", "\udfff"]


@pytest.mark.parametrize("sur", LONE)
def test_to_nfc_replaces_lone_surrogate(sur):
    assert to_nfc(f"che{sur}") == "che�"


@pytest.mark.parametrize("sur", LONE)
@pytest.mark.parametrize("source", [None, G.UNIFICADO, G.RAGUILEO, G.AZUMCHEFE])
def test_normalize_text_output_is_utf8_encodable(engine, sur, source):
    result = engine.normalize_text(f"che{sur} mapu", source)
    result.text.encode("utf-8")
    for seg in result.segments:
        seg.original.encode("utf-8")
        if seg.normalized is not None:
            seg.normalized.encode("utf-8")


def test_oracle_survives_lone_surrogate(engine):
    out = run_oracle(
        {"text": "che\udc00", "declared_source": None, "location": {"page": 3, "line": 7, "offset": 12}},
        engine,
    )
    json.dumps(out, ensure_ascii=False).encode("utf-8")
    assert out["location"] == {"page": 3, "line": 7, "offset": 12}


def test_oracle_cli_subprocess_exit_zero_on_lone_surrogate():
    stdin = b'{"text": "che\\udc00", "declared_source": null, "location": {"page": 3, "line": 7, "offset": 12}}'
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "grafemarios.adapters.oracle_cli"],
        input=stdin,
        capture_output=True,
        cwd=REPO_ROOT,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")
    out = json.loads(proc.stdout.decode("utf-8"))
    assert out["location"] == {"page": 3, "line": 7, "offset": 12}
