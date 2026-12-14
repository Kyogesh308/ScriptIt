from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical


class CameraMoveTrack(BaseModel):
    model_config = ConfigDict(extra="forbid")

    shot_id: str
    preset: Literal["static", "pan", "tilt", "dolly", "track", "orbit"]
    easing: Literal["linear", "ease_in", "ease_out", "ease_in_out"] = "ease_in_out"
    duration_ms: int = Field(ge=1)
    framing_ok: bool = True
    clearance_ok: bool = True
    track_hash: str = ""
    errors: list[str] = Field(default_factory=list)


def build_camera_move(
    shot_id: str,
    preset: Literal["static", "pan", "tilt", "dolly", "track", "orbit"],
    duration_ms: int,
    easing: Literal["linear", "ease_in", "ease_out", "ease_in_out"] = "ease_in_out",
    framing_ok: bool = True,
    clearance_ok: bool = True,
) -> CameraMoveTrack:
    errs: list[str] = []
    if not framing_ok:
        errs.append("CAM-004: Camera framing failure.")
    if not clearance_ok:
        errs.append("CAM-005: Camera obstacle clearance failure.")
    tr = CameraMoveTrack(
        shot_id=shot_id, preset=preset, easing=easing, duration_ms=duration_ms,
        framing_ok=framing_ok, clearance_ok=clearance_ok, errors=errs,
    )
    tr.track_hash = sha256_canonical(tr.model_dump(mode="json", exclude={"track_hash"}))
    return tr
