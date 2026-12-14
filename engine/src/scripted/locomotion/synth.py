from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical
from scripted.pathing.astar import PlannedPath


class BodyMotionTrack(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity_id: str
    clip_id: str
    speed_ppm: int = 1_000_000
    duration_ms: int = Field(ge=1)
    foot_slide_um: int = 0
    pose_pop_udeg: int = 0
    track_hash: str = ""
    errors: list[str] = Field(default_factory=list)


def synthesise_locomotion(
    entity_id: str,
    path: PlannedPath,
    speed_ppm: int = 1_000_000,
    clip_id: str = "MK_WALK_FWD_NORMAL_V1",
) -> BodyMotionTrack:
    """Synthesise body motion from planned path with ±15% speed limit (E-LOC-001)."""
    if not (850_000 <= speed_ppm <= 1_150_000):
        return BodyMotionTrack(
            entity_id=entity_id, clip_id=clip_id, speed_ppm=speed_ppm, duration_ms=1,
            errors=[f"E-LOC-001: Speed {speed_ppm} ppm outside ±15% clip limit."],
        )
    if not path.waypoints_um:
        return BodyMotionTrack(entity_id=entity_id, clip_id=clip_id, speed_ppm=speed_ppm, duration_ms=1, errors=["E-PTH-001: Empty path."])

    dur_ms = max(1, (len(path.waypoints_um) * 250 * 1_000_000) // speed_ppm)
    tr = BodyMotionTrack(entity_id=entity_id, clip_id=clip_id, speed_ppm=speed_ppm, duration_ms=dur_ms)
    tr.track_hash = sha256_canonical(tr.model_dump(mode="json", exclude={"track_hash"}))
    return tr
