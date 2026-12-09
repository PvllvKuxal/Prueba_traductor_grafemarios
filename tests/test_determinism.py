"""AC-04: determinismo k=3. Tres ejecuciones sobre la misma entrada dan salidas identicas,
tambien entre procesos con distinta semilla de hash."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from grafemarios.composition import build_engine
from grafemarios.core.domain import Location, parse_source

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ["kawit'u", "ge", "mapuche", "dat'a", "txvkur", "Gehgelu"]


def _run_all(engine, cases):
    out = []
    for case in cases:
        page, line, offset = case["loc"]
        seg = engine.convert_token(case["t"], parse_source(case["s"]), Location(page, line, offset))
        out.append(seg.to_dict())
    return out


def test_three_runs_are_identical(golden_cases):
    runs = [_run_all(build_engine(), golden_cases) for _ in range(3)]
    assert runs[0] == runs[1] == runs[2]


def test_same_engine_repeated_runs_are_identical(engine, golden_cases):
    assert _run_all(engine, golden_cases) == _run_all(engine, golden_cases)


def test_identical_across_processes_with_different_hash_seeds():
    outputs = []
    for seed in ("0", "1", "12345"):
        env = {**os.environ, "PYTHONHASHSEED": seed}
        results = []
        for text in SAMPLE:
            payload = {"text": text, "declared_source": None, "location": {"page": 1, "line": 1, "offset": 0}}
            proc = subprocess.run(
                [sys.executable, "-m", "grafemarios.adapters.oracle_cli"],
                input=json.dumps(payload).encode("utf-8"),
                capture_output=True,
                cwd=REPO_ROOT,
                env=env,
                check=True,
            )
            results.append(proc.stdout)
        outputs.append(results)
    assert outputs[0] == outputs[1] == outputs[2]
