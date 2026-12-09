"""Raiz de composicion (T-10): ensambla el nucleo con sus adaptadores."""

from __future__ import annotations

from grafemarios.adapters.json_tables import JsonTableSource
from grafemarios.core.engine import Engine
from grafemarios.core.ports import TableSource


def build_engine(source: TableSource | None = None) -> Engine:
    return Engine.from_source(source if source is not None else JsonTableSource())
