from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Classification = Literal["Explicit", "Inferred", "Suggested", "Unknown"]


class Pass1Result(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scene_id: str
    location_id: str
    present_characters: list[str] = Field(default_factory=list)
    offscreen_characters: list[str] = Field(default_factory=list)


class Pass2ShotSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    shot_id: str
    storyboard: str
    line_ids: list[str] = Field(default_factory=list)
    named_anchors: dict[str, str] = Field(default_factory=dict)
    camera_size: str = "medium"
    camera_angle: str = "eye_level"
    camera_movement: str = "static"
    classification: Classification = "Suggested"
    confidence_per_mille: int = Field(default=800, ge=0, le=1000)


class Pass2Result(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scene_id: str
    shots: list[Pass2ShotSpec] = Field(default_factory=list)
