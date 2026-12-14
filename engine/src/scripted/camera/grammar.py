from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class CameraPreset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    preset_id: str
    size: str
    angle: str
    movement: str
    distance_um: int
    height_offset_um: int
    pitch_udeg: int
    default_lens_um: int
    min_frame_fill_pct: int
    max_frame_fill_pct: int


_SIZE_DIST_UM = {
    "establishing": 8_000_000,
    "wide": 5_000_000,
    "medium": 2_500_000,
    "over_the_shoulder": 2_000_000,
    "close_up": 1_200_000,
    "extreme_close_up": 600_000,
}

_SIZE_LENS_UM = {
    "establishing": 24_000,
    "wide": 35_000,
    "medium": 50_000,
    "over_the_shoulder": 50_000,
    "close_up": 85_000,
    "extreme_close_up": 100_000,
}

_ANGLE_HEIGHT_UM = {
    "eye_level": 1_600_000,
    "high": 2_400_000,
    "low": 900_000,
    "top_down": 4_000_000,
    "other": 1_600_000,
}

_ANGLE_PITCH_UDEG = {
    "eye_level": 0,
    "high": -20_000_000,
    "low": 15_000_000,
    "top_down": -85_000_000,
    "other": 0,
}


def resolve_camera_preset(size: str, angle: str, movement: str) -> CameraPreset | None:
    if size not in _SIZE_DIST_UM or angle not in _ANGLE_HEIGHT_UM:
        return None
    return CameraPreset(
        preset_id=f"{size}.{angle}.{movement}",
        size=size,
        angle=angle,
        movement=movement,
        distance_um=_SIZE_DIST_UM[size],
        height_offset_um=_ANGLE_HEIGHT_UM[angle],
        pitch_udeg=_ANGLE_PITCH_UDEG[angle],
        default_lens_um=_SIZE_LENS_UM[size],
        min_frame_fill_pct=15 if size in {"establishing", "wide"} else 35,
        max_frame_fill_pct=95,
    )
