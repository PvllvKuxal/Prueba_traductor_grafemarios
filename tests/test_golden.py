"""AC-01 / AC-04: banco golden (112 casos) y casos de abstencion via el adaptador oraculo.

Replica el oraculo de benchmark_harness: unknown exige normalized null, original y
location identicos; ok exige normalized identico.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

from grafemarios.adapters.oracle_cli import run_oracle

REPO_ROOT = Path(__file__).resolve().parent.parent


def _payload(case: dict) -> dict:
    page, line, offset = case["loc"]
    return {
        "text": case["t"],
        "declared_source": case["s"],
        "location": {"page": page, "line": line, "offset": offset},
    }


def _check(case: dict, segment: dict) -> None:
    assert segment["location"] == _payload(case)["location"]
    assert segment["original"] == case["t"]
    if case["n"] is None:
        assert segment["status"] == "unknown", segment
        assert segment["normalized"] is None
        assert segment["unknown_reason"] is not None
        assert segment["rule_ids"]
    else:
        assert segment["status"] == "ok", segment
        assert segment["normalized"] == case["n"]
        assert segment["unknown_reason"] is None
        assert segment["candidates"] == []


def test_fixture_is_nfc_and_complete(golden_cases):
    bank = [c for c in golden_cases if not c["id"].startswith("ABST")]
    assert len(bank) == 112
    for case in golden_cases:
        for value in (case["t"], case["n"]):
            if value is not None:
                assert unicodedata.normalize("NFC", value) == value, case["id"]


def test_golden_bank(engine, golden_cases):
    for case in golden_cases:
        _check(case, run_oracle(_payload(case), engine))


def test_oracle_cli_stdin_stdout():
    cases = [
        ({"text": "mapuce", "declared_source": "raguileo", "location": {"page": 1, "line": 1, "offset": 0}}, "ok", "mapuche"),
        ({"text": "kɨʃe", "declared_source": None, "location": {"page": 1, "line": 4, "offset": 12}}, "unknown", None),
    ]
    for payload, status, normalized in cases:
        proc = subprocess.run(
            [sys.executable, "-m", "grafemarios.adapters.oracle_cli"],
            input=json.dumps(payload).encode("utf-8"),
            capture_output=True,
            cwd=REPO_ROOT,
            check=False,
        )
        assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")
        segment = json.loads(proc.stdout.decode("utf-8"))
        assert segment["status"] == status
        assert segment["normalized"] == normalized
        assert segment["location"] == payload["location"]


@pytest.mark.skipif(
    not os.environ.get("ANILLO_EVALS_DIR"), reason="banco completo de la fabrica no disponible"
)
def test_full_factory_bank_matches_fixture(engine):
    bank = Path(os.environ["ANILLO_EVALS_DIR"]) / "golden_rules_bank.jsonl"
    for line in bank.read_text(encoding="utf-8").splitlines():
        case = json.loads(line)
        expect = case["expect"]
        segment = run_oracle(case["input"], engine)
        assert segment["status"] == expect["status"], case["id"]
        if expect["status"] == "ok":
            assert segment["normalized"] == expect["normalized"], case["id"]
