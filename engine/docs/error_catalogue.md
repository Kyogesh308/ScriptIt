# Scripted Phase 0 Error Catalogue

| Code | Severity | Rule |
|---|---|---|
| `E-SYN-001` | E | Unterminated director block or note. |
| `E-SYN-002` | E | Director-block data not in the restricted YAML subset. |
| `E-SYN-003` | E | Duplicate key within a director block. |
| `E-SYN-004` | E | Unknown director block kind. |
| `E-ID-001` | E | Duplicate entity ID. |
| `E-ID-002` | E | ID violates naming rule or reuses a retired ID. |
| `E-REF-001` | E | Reference to an undefined character, object, location, attire, or scene. |
| `E-ANC-001` | E | named_anchors references an anchor not declared for the shot's location. |
| `E-ANC-002` | E | Same entity placed at two anchors in one shot. |
| `E-ANC-003` | E | Two entities placed on an exclusive anchor in the same shot. |
| `E-REL-001` | E | Spatial relation missing a reference frame. |
| `E-REL-002` | E | Spatial relation refers to an entity not present in the shot. |
| `E-CAM-001` | E | Required camera field missing, or value outside controlled vocabulary. |
| `E-DLG-001` | E | Dialogue without a defined speaker. |
| `E-DLG-002` | E | Dialogue text in IR differs from source span bytes. |
| `E-PRV-001` | E | Field lacks provenance or source span where required. |
| `E-REQ-001` | E | Required field is UNRESOLVED (blocks G1). |
| `E-CTR-001` | E | Contradictory instructions within a scene. |
| `E-STG-001` | E | Entity appears in shot dialogue/action with no placement or inheritance. |
| `E-DEF-001` | E | A DEFAULT was applied in strict mode. |
| `W-UNA-001` | W | Fountain element not assigned to any shot. |
| `W-DEF-001` | W | A DEFAULT was applied. |
| `W-TIM-001` | W | Shot duration_ms absent. |
| `I-ANC-001` | I | Anchor declared on location but never used in any shot. |
