from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class InteractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    verb: Literal["sit", "stand", "pick_up", "put_down", "open_door", "close_door", "hand_over"]
    entity_id: str
    target_id: str
    contact_error_um: int = 0
    penetration_um: int = 0
    errors: list[str] = Field(default_factory=list)


def evaluate_interaction(
    verb: Literal["sit", "stand", "pick_up", "put_down", "open_door", "close_door", "hand_over"],
    entity_id: str,
    target_id: str,
    contact_error_um: int = 0,
    penetration_um: int = 0,
    max_contact_um: int = 10_000,
) -> InteractionResult:
    """Validate interaction contact & penetration tolerances (MOT-002, MOT-003)."""
    errs: list[str] = []
    if contact_error_um > max_contact_um:
        errs.append(f"MOT-003: Contact error {contact_error_um}um exceeds {max_contact_um}um.")
    if penetration_um > 0:
        errs.append(f"MOT-002: Penetration {penetration_um}um detected.")
    return InteractionResult(
        verb=verb, entity_id=entity_id, target_id=target_id,
        contact_error_um=contact_error_um, penetration_um=penetration_um, errors=errs,
    )
