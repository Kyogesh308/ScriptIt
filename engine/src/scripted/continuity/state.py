from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class EntityShotState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity_id: str
    pos_um: tuple[int, int, int] = (0, 0, 0)
    facing_udeg: int = 0
    posture: str = "stand"
    left_hand_prop: str = ""
    right_hand_prop: str = ""
    attire_id: str = "ATTIRE_DEFAULT"


class ShotBoundaryState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    shot_id: str
    entities: dict[str, EntityShotState] = Field(default_factory=dict)
    doors_open_ppm: dict[str, int] = Field(default_factory=dict)
    declared_time_skip: bool = False


def validate_continuity(prev_exit: ShotBoundaryState, next_entry: ShotBoundaryState) -> list[dict[str, str]]:
    """Deterministic continuity state machine across consecutive shots (CON-001..007)."""
    findings: list[dict[str, str]] = []
    if next_entry.declared_time_skip:
        findings.append({"code": "CON-007", "severity": "I", "message": f"Declared time skip before {next_entry.shot_id}."})
        return findings

    for eid, prev_st in prev_exit.entities.items():
        nxt_st = next_entry.entities.get(eid)
        if nxt_st is None:
            continue
        if prev_st.pos_um != nxt_st.pos_um:
            findings.append({"code": "CON-001", "severity": "E", "message": f"Entity '{eid}' position jumped between shots."})
        if prev_st.posture != nxt_st.posture:
            findings.append({"code": "CON-002", "severity": "E", "message": f"Entity '{eid}' posture mismatch ({prev_st.posture} -> {nxt_st.posture})."})
        if (prev_st.left_hand_prop, prev_st.right_hand_prop) != (nxt_st.left_hand_prop, nxt_st.right_hand_prop):
            findings.append({"code": "CON-003", "severity": "E", "message": f"Entity '{eid}' hand prop mismatch."})
        if prev_st.attire_id != nxt_st.attire_id:
            findings.append({"code": "CON-005", "severity": "E", "message": f"Entity '{eid}' attire mismatch."})
        if abs(prev_st.facing_udeg - nxt_st.facing_udeg) > 15_000_000:
            findings.append({"code": "CON-006", "severity": "W", "message": f"Entity '{eid}' facing mismatch."})

    for did, prev_open in prev_exit.doors_open_ppm.items():
        if next_entry.doors_open_ppm.get(did, prev_open) != prev_open:
            findings.append({"code": "CON-004", "severity": "E", "message": f"Door '{did}' state mismatch."})

    return findings
