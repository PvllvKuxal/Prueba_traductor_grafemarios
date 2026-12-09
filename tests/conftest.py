"""Fixtures compartidas. Las pruebas no usan red ni escriben fuera del repositorio."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from grafemarios.composition import build_engine
from grafemarios.core.engine import Engine

DATA_DIR = Path(__file__).parent / "data"

# Caracteres de Unificado escritos con escapes para no depender de la forma Unicode del archivo.
L_BAR = "ḻ"  # ḻ
N_BAR = "ṉ"  # ṉ
T_BAR = "ṯ"  # ṯ
U_UML = "ü"  # ü
N_TILDE = "ñ"  # ñ


@pytest.fixture(scope="session")
def engine() -> Engine:
    return build_engine()


@pytest.fixture(scope="session")
def golden_cases() -> list[dict]:
    lines = (DATA_DIR / "golden_cases.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]
