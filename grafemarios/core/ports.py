"""Puertos abstractos (T-09). Los adaptadores los implementan; el nucleo no hace E/S."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Protocol

from .domain import Graphemary, Segment


class TableSource(Protocol):
    """Fuente de tablas: devuelve la tabla declarativa (dict) de un grafemario."""

    def load(self, graphemary: Graphemary) -> Mapping[str, Any]: ...


class SegmentSink(Protocol):
    """Salida de segmentos, en orden de aparicion."""

    def write(self, segments: Sequence[Segment]) -> None: ...
