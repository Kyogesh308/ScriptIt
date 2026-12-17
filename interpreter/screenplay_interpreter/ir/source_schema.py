from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class LineRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    line_id: str  # L00001, L00002, ...
    page: int = Field(ge=1)
    line_in_page: int = Field(ge=1)
    raw_text: str
    text: str
    x_pt: int = 0  # integer points (rounded from PDF x0)
    y_pt: int = 0  # integer points (rounded from PDF top)


class PageUnit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    page: int = Field(ge=1)
    width_pt: int = 612
    height_pt: int = 792
    lines: list[LineRecord] = Field(default_factory=list)


class IngestReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str
    source_sha256: str
    format: str
    page_count: int = Field(ge=1)
    line_count: int = Field(ge=0)
    errors: list[str] = Field(default_factory=list)
