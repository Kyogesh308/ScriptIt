from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class SceneDigest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scene_ids: list[str] = Field(default_factory=list)
    location_ids: list[str] = Field(default_factory=list)
    bound_anchors: list[str] = Field(default_factory=list)
    placements: dict[str, str] = Field(default_factory=dict)
    cameras: dict[str, str] = Field(default_factory=dict)


def verify_digest(expected: SceneDigest, actual: SceneDigest) -> list[str]:
    """Compare expected Command Plan digest against Blender scene read-back (C-VER-001)."""
    errors: list[str] = []
    if expected.scene_ids != actual.scene_ids:
        errors.append("C-VER-001: Scene list mismatch in scene digest.")
    if expected.location_ids != actual.location_ids:
        errors.append("C-VER-001: Location list mismatch in scene digest.")
    if expected.bound_anchors != actual.bound_anchors:
        errors.append("C-VER-001: Bound anchors mismatch in scene digest.")
    if expected.placements != actual.placements:
        errors.append("C-VER-001: Entity placements mismatch in scene digest.")
    if expected.cameras != actual.cameras:
        errors.append("C-VER-001: Camera presets mismatch in scene digest.")
    return errors
