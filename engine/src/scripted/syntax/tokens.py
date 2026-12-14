from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Span:
    file: str
    start_byte: int
    end_byte: int
    line: int
    col: int


@dataclass(frozen=True)
class SyntaxFinding:
    code: str
    severity: str  # "E" | "W" | "I"
    message: str
    span: Span


@dataclass(frozen=True)
class Token:
    kind: str
    raw: str
    text: str
    span: Span
    block_kind: str | None = None
    block_id: str | None = None
    block_data: dict[str, Any] = field(default_factory=dict)
    field_spans: dict[str, Span] = field(default_factory=dict)
