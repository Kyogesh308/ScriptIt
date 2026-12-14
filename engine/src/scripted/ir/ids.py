from __future__ import annotations

import re
from dataclasses import dataclass, field

ID_PATTERNS: dict[str, re.Pattern[str]] = {
    "scene": re.compile(r"^SC\d{3,}$"),
    "shot": re.compile(r"^SHOT_\d{3,}$"),
    "character": re.compile(r"^CHR_[A-Z0-9_]+$"),
    "attire": re.compile(r"^ATT_[A-Z0-9_]+$"),
    "location": re.compile(r"^LOC_[A-Z0-9_]+$"),
    "object": re.compile(r"^OBJ_[A-Z0-9_]+$"),
    "anchor": re.compile(r"^[a-z][a-z0-9_]*$"),
}


@dataclass
class IdLedger:
    active: dict[str, str] = field(default_factory=dict)  # id -> kind
    retired: set[str] = field(default_factory=set)

    def register(self, entity_id: str, kind: str) -> str | None:
        """Register an ID; returns an error code ('E-ID-001' or 'E-ID-002') if invalid."""
        pat = ID_PATTERNS.get(kind)
        if pat and not pat.match(entity_id):
            return "E-ID-002"
        if entity_id in self.retired:
            return "E-ID-002"
        if entity_id in self.active:
            return "E-ID-001"
        self.active[entity_id] = kind
        return None

    def retire(self, entity_id: str) -> None:
        self.active.pop(entity_id, None)
        self.retired.add(entity_id)
