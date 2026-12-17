from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class CPIRCharacter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    cues: list[str] = Field(default_factory=list)
    appearance: str = ""


class CPIRLocation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    int_ext: str = "INT."
    description: str = ""
    anchors: list[dict[str, str]] = Field(default_factory=list)


class CPIRElementRef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: str  # action | character_cue | parenthetical | dialogue | transition
    text: str
    line_ids: list[str] = Field(default_factory=list)


class CPIRShot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    scene_id: str
    location_id: str
    storyboard: str
    named_anchors: dict[str, str] = Field(default_factory=dict)
    camera_size: str = "medium"
    camera_angle: str = "eye_level"
    camera_movement: str = "static"
    elements: list[CPIRElementRef] = Field(default_factory=list)


class CPIRScene(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    heading: str
    shots: list[CPIRShot] = Field(default_factory=list)


class CPIRBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    author: str = "Unknown"
    characters: list[CPIRCharacter] = Field(default_factory=list)
    locations: list[CPIRLocation] = Field(default_factory=list)
    scenes: list[CPIRScene] = Field(default_factory=list)
