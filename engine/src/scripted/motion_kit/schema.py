from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FootContactWindow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    foot: Literal["L", "R"]
    plant_start_ms: int = Field(ge=0)
    plant_end_ms: int = Field(ge=0)


class RootMotionSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    stride_um: int = Field(ge=0)
    loop: bool = True


class MotionClipMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    clip_id: str
    version: int = Field(ge=1)
    fps_num: int = Field(default=24, ge=1)
    fps_den: int = Field(default=1, ge=1)
    duration_ms: int = Field(ge=1)
    root_motion: RootMotionSpec
    foot_contacts: list[FootContactWindow] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    source: Literal["owned", "candidate"] = "owned"
    licence_record: str
    rig_conventions_version: int = 1
    sha256: str


CORE_MOTION_CLIPS: dict[str, MotionClipMetadata] = {
    cid: MotionClipMetadata(
        clip_id=cid,
        version=1,
        duration_ms=1000,
        root_motion=RootMotionSpec(stride_um=1_350_000 if "WALK" in cid else 0, loop="WALK" in cid or "IDLE" in cid),
        foot_contacts=[
            FootContactWindow(foot="L", plant_start_ms=0, plant_end_ms=450),
            FootContactWindow(foot="R", plant_start_ms=500, plant_end_ms=950),
        ],
        tags=[cid.lower()],
        source="owned",
        licence_record="LIC-0201",
        sha256="a" * 64,
    )
    for cid in (
        "MK_IDLE_V1", "MK_WALK_FWD_NORMAL_V1", "MK_TURN_IN_PLACE_V1", "MK_STOP_V1",
        "MK_SIT_V1", "MK_STAND_V1", "MK_PICK_UP_V1", "MK_PUT_DOWN_V1",
        "MK_OPEN_DOOR_V1", "MK_CLOSE_DOOR_V1",
    )
}
