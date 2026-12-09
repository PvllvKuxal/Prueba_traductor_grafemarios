"""AC-05: el nucleo `core/` no hace E/S ni depende de adaptadores (analisis AST)."""

from __future__ import annotations

import ast
from pathlib import Path

from grafemarios.core import ports

CORE_DIR = Path(__file__).resolve().parent.parent / "grafemarios" / "core"
FORBIDDEN_MODULES = {
    "os", "sys", "io", "pathlib", "json", "socket", "subprocess", "shutil", "tempfile",
    "urllib", "http", "requests", "importlib", "builtins", "logging", "glob", "pickle",
    "sqlite3", "random", "time", "datetime", "secrets",
}
FORBIDDEN_CALLS = {"open", "print", "input", "exec", "eval", "__import__"}


def _core_files() -> list[Path]:
    files = sorted(CORE_DIR.glob("*.py"))
    assert files
    return files


def test_core_imports_no_io_modules_nor_adapters():
    for path in _core_files():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in FORBIDDEN_MODULES, (path.name, alias.name)
                    assert not alias.name.startswith("grafemarios.adapters"), path.name
                    assert alias.name != "grafemarios.composition", path.name
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                assert module.split(".")[0] not in FORBIDDEN_MODULES, (path.name, module)
                assert "adapters" not in module.split("."), (path.name, module)
                assert "composition" not in module.split("."), (path.name, module)
                if node.level > 0:
                    assert node.level == 1, (path.name, "solo importaciones dentro de core")


def test_core_has_no_io_calls():
    for path in _core_files():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in FORBIDDEN_CALLS, (path.name, node.func.id)
            if isinstance(node, ast.Attribute) and node.attr in {"read_text", "write_text", "read_bytes"}:
                raise AssertionError((path.name, node.attr))


def test_ports_are_protocols():
    for name in ("TableSource", "SegmentSink"):
        cls = getattr(ports, name)
        assert getattr(cls, "_is_protocol", False), name


def test_domain_types_are_immutable():
    import dataclasses

    from grafemarios.core.domain import Location, Segment, Token

    for cls in (Location, Token, Segment):
        assert cls.__dataclass_params__.frozen
    loc = Location(1, 1, 0)
    try:
        loc.page = 2  # type: ignore[misc]
    except dataclasses.FrozenInstanceError:
        pass
    else:
        raise AssertionError("Location deberia ser inmutable")
