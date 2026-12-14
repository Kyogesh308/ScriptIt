from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ErrorDef:
    code: str
    severity: str
    summary: str


ERROR_CATALOGUE: list[ErrorDef] = [
    ErrorDef("E-SYN-001", "E", "Unterminated director block or note."),
    ErrorDef("E-SYN-002", "E", "Director-block data not in the restricted YAML subset."),
    ErrorDef("E-SYN-003", "E", "Duplicate key within a director block."),
    ErrorDef("E-SYN-004", "E", "Unknown director block kind."),
    ErrorDef("E-ID-001", "E", "Duplicate entity ID."),
    ErrorDef("E-ID-002", "E", "ID violates naming rule or reuses a retired ID."),
    ErrorDef("E-REF-001", "E", "Reference to an undefined character, object, location, attire, or scene."),
    ErrorDef("E-ANC-001", "E", "named_anchors references an anchor not declared for the shot's location."),
    ErrorDef("E-ANC-002", "E", "Same entity placed at two anchors in one shot."),
    ErrorDef("E-ANC-003", "E", "Two entities placed on an exclusive anchor in the same shot."),
    ErrorDef("E-REL-001", "E", "Spatial relation missing a reference frame."),
    ErrorDef("E-REL-002", "E", "Spatial relation refers to an entity not present in the shot."),
    ErrorDef("E-CAM-001", "E", "Required camera field missing, or value outside controlled vocabulary."),
    ErrorDef("E-DLG-001", "E", "Dialogue without a defined speaker."),
    ErrorDef("E-DLG-002", "E", "Dialogue text in IR differs from source span bytes."),
    ErrorDef("E-PRV-001", "E", "Field lacks provenance or source span where required."),
    ErrorDef("E-REQ-001", "E", "Required field is UNRESOLVED (blocks G1)."),
    ErrorDef("E-CTR-001", "E", "Contradictory instructions within a scene."),
    ErrorDef("E-STG-001", "E", "Entity appears in shot dialogue/action with no placement or inheritance."),
    ErrorDef("E-DEF-001", "E", "A DEFAULT was applied in strict mode."),
    ErrorDef("W-UNA-001", "W", "Fountain element not assigned to any shot."),
    ErrorDef("W-DEF-001", "W", "A DEFAULT was applied."),
    ErrorDef("W-TIM-001", "W", "Shot duration_ms absent."),
    ErrorDef("I-ANC-001", "I", "Anchor declared on location but never used in any shot."),
]


def generate_error_catalogue_md() -> str:
    lines = [
        "# Scripted Phase 0 Error Catalogue",
        "",
        "| Code | Severity | Rule |",
        "|---|---|---|",
    ]
    for item in ERROR_CATALOGUE:
        lines.append(f"| `{item.code}` | {item.severity} | {item.summary} |")
    return "\n".join(lines) + "\n"
