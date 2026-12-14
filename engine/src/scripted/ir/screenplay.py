from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from scripted.ir.provenance import Prov, SourceSpan


class SourceInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    file: str
    sha256: str
    byte_length: int


class IRFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    severity: str
    message: str
    entity_id: str | None = None
    span: SourceSpan | None = None


class AnchorDecl(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    description: Prov[str]
    exclusive: bool = False


class LocationIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: Prov[str]
    int_ext: str = ""
    description: Prov[str]
    anchors: list[AnchorDecl] = Field(default_factory=list)


class CharacterIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: Prov[str]
    cues: list[str] = Field(default_factory=list)
    appearance: Prov[str]
    attire_default: str | None = None
    voice_note: Prov[str]


class AttireIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    character_id: str
    description: Prov[str]


class ObjectIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: Prov[str]
    category: str = "prop"
    description: Prov[str]
    location_id: str | None = None


class RelationIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject: str
    relation: str
    object: str
    frame: str
    src: SourceSpan | None = None


class CameraIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    size: Prov[str]
    angle: Prov[str]
    movement: Prov[str]
    lens_mm: Prov[int]
    framing_note: Prov[str]


class ShotAuthoredIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    scene_id: str
    location_id: Prov[str]
    storyboard: Prov[str]
    named_anchors: dict[str, str] = Field(default_factory=dict)
    relations: list[RelationIR] = Field(default_factory=list)
    camera: CameraIR
    lighting: Prov[str]
    duration_ms: Prov[int]
    transition_out: Prov[str]
    src: SourceSpan


class SceneIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    number: int
    heading: Prov[str]
    status: str = "draft"


class DialogueIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    speaker: str
    text: str
    delivery: str | None = None
    scene_id: str
    shot_id: str | None = None
    span: SourceSpan


class ActionIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    text: str
    scene_id: str
    shot_id: str | None = None
    span: SourceSpan


class UnassignedElementIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: str
    text: str
    scene_id: str
    span: SourceSpan


class ScreenplayIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str = "screenplay_ir.v1"
    project_title: str = "Untitled"
    source: SourceInfo
    scenes: list[SceneIR] = Field(default_factory=list)
    locations: list[LocationIR] = Field(default_factory=list)
    characters: list[CharacterIR] = Field(default_factory=list)
    attires: list[AttireIR] = Field(default_factory=list)
    objects: list[ObjectIR] = Field(default_factory=list)
    shots: list[ShotAuthoredIR] = Field(default_factory=list)
    dialogue: list[DialogueIR] = Field(default_factory=list)
    actions: list[ActionIR] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    unassigned_elements: list[UnassignedElementIR] = Field(default_factory=list)
    findings: list[IRFinding] = Field(default_factory=list)
