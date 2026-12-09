"""Adaptador: fuente de tablas JSON empaquetadas en `grafemarios/data/`."""

from __future__ import annotations

import json
from collections.abc import Mapping
from importlib import resources
from typing import Any

from grafemarios.core.domain import Graphemary


class JsonTableSource:
    """Implementa `TableSource` leyendo `data/<grafemario>.json` del paquete."""

    def load(self, graphemary: Graphemary) -> Mapping[str, Any]:
        resource = resources.files("grafemarios").joinpath("data", f"{graphemary.value}.json")
        data: Mapping[str, Any] = json.loads(resource.read_text(encoding="utf-8"))
        return data
