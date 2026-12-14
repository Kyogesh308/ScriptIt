from __future__ import annotations

from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")

ProvenanceClass = Literal["DIRECTOR", "DERIVED", "DEFAULT", "UNRESOLVED", "PROPOSAL"]


class SourceSpan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    file: str
    start_byte: int
    end_byte: int
    line: int
    col: int


class Prov(BaseModel, Generic[T]):
    model_config = ConfigDict(extra="forbid")

    value: T | None = None
    prov: ProvenanceClass
    src: SourceSpan | None = None
    rule: str | None = None
    default_id: str | None = None
    default_table_version: str | None = None
    reason: str | None = None
    blocks: list[str] = Field(default_factory=list)
