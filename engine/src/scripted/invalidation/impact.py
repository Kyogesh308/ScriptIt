from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ImpactReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    change_class: str
    target_id: str
    invalidated_artefacts: list[str] = Field(default_factory=list)
    voided_approvals: list[str] = Field(default_factory=list)


def compute_impact(change_class: str, target_id: str) -> ImpactReport:
    """Compute exact-set invalidation report before applying an edit (TD-P3-12)."""
    if change_class == "dialogue_line":
        return ImpactReport(
            change_class=change_class,
            target_id=target_id,
            invalidated_artefacts=[f"{target_id}.audio", f"{target_id}.alignment", f"{target_id}.viseme_track"],
            voided_approvals=["G5"],
        )
    if change_class == "camera_preset":
        return ImpactReport(
            change_class=change_class,
            target_id=target_id,
            invalidated_artefacts=[f"{target_id}.camera_track", f"{target_id}.preview"],
            voided_approvals=["G4", "G6"],
        )
    return ImpactReport(
        change_class=change_class,
        target_id=target_id,
        invalidated_artefacts=[f"{target_id}.plan", f"{target_id}.preview"],
        voided_approvals=["G6"],
    )
