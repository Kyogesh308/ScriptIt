from __future__ import annotations

import yaml
from pydantic import BaseModel, ConfigDict, Field


class ProjectConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")

    schema_version: int = 1
    title: str = "Untitled"
    author: str = "Writer"
    reference_frame: str = "camera"
    strict_mode: bool = True
    default_table_version: str = "1"
    defaults: dict[str, str] = Field(default_factory=dict)

    @classmethod
    def from_yaml(cls, text: str) -> ProjectConfig:
        loaded = yaml.safe_load(text) or {}
        if not isinstance(loaded, dict):
            return cls()
        defaults = {str(k): str(v) for k, v in (loaded.get("defaults") or {}).items()}
        return cls(
            schema_version=int(loaded.get("schema_version", 1)),
            title=str(loaded.get("title", "Untitled")),
            author=str(loaded.get("author", "Writer")),
            reference_frame=str(loaded.get("reference_frame", "camera")),
            strict_mode=bool(loaded.get("strict_mode", True)),
            default_table_version=str(loaded.get("default_table_version", "1")),
            defaults=defaults,
        )
