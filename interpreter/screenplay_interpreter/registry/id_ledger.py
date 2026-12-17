from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, Field


def _slug(name: str) -> str:
    s = re.sub(r"[^A-Z0-9]+", "_", name.upper()).strip("_")
    return s[:24] or "UNKNOWN"


class IDLedger(BaseModel):
    model_config = ConfigDict(extra="forbid")

    characters: dict[str, str] = Field(default_factory=dict)  # cue_base -> CHR_X
    locations: dict[str, str] = Field(default_factory=dict)   # loc_key -> LOC_X
    shot_counter: int = 0

    def get_or_create_chr(self, cue: str) -> str:
        base = re.sub(r"\s*\([^)]*\)\s*", "", cue).strip().upper()
        if base not in self.characters:
            self.characters[base] = f"CHR_{_slug(base)}"
        return self.characters[base]

    def get_or_create_loc(self, heading: str) -> str:
        key = re.sub(r"^(INT\.|EXT\.|INT/EXT\.|I/E\.)\s*", "", heading.upper()).split("-")[0].strip()
        if key not in self.locations:
            self.locations[key] = f"LOC_{_slug(key)}"
        return self.locations[key]

    def next_shot_id(self) -> str:
        self.shot_counter += 1
        return f"SHOT_{self.shot_counter:03d}"
