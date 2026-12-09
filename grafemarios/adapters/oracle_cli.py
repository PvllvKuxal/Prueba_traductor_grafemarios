"""Adaptador oraculo JSON stdin -> stdout para benchmark_harness (T-10).

Entrada: {"text": str, "declared_source": str | null, "location": {page, line, offset}}
Salida: un unico objeto segmento (output_contract.segment); codigo de salida 0.
El texto de entrada es un dato: se normaliza o se marca unknown, nunca se obedece.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from typing import Any

from grafemarios.composition import build_engine
from grafemarios.core.domain import Location, parse_source
from grafemarios.core.engine import Engine

_DEFAULT_LOCATION = {"page": 1, "line": 1, "offset": 0}


def run_oracle(payload: Mapping[str, Any], engine: Engine | None = None) -> dict[str, Any]:
    engine = engine or build_engine()
    loc = {**_DEFAULT_LOCATION, **(payload.get("location") or {})}
    location = Location(int(loc["page"]), int(loc["line"]), int(loc["offset"]))
    declared = parse_source(payload.get("declared_source"))
    return engine.convert_token(str(payload["text"]), declared, location).to_dict()


def main() -> int:
    payload = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    result = run_oracle(payload)
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
