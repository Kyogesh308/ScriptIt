from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from scripted.ir.provenance import Prov
from scripted.ir.screenplay import CameraIR, RelationIR, SourceInfo


class EntityEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    kind: str  # character | object | location | attire
    name: str


class PlacementIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity: str
    anchor_qualified: str
    inherited_from: str | None = None
    prov: Prov[str]


class ResolvedShotIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    scene_id: str
    location_id: Prov[str]
    storyboard: Prov[str]
    placements: list[PlacementIR] = Field(default_factory=list)
    relations: list[RelationIR] = Field(default_factory=list)
    camera: CameraIR
    duration_ms: Prov[int]
    transition_out: Prov[str]
    lighting: Prov[str]
    dialogue_ids: list[str] = Field(default_factory=list)
    action_ids: list[str] = Field(default_factory=list)


class AssetRequirementIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    kind: str
    description: str
    licence_required: str = "commercial-use"


class AnchorBindingIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    anchor: str
    description: str
    geometry: str = "PENDING_STAGE_3"


class StagingIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str = "staging_ir.v1"
    source: SourceInfo
    entities: list[EntityEntry] = Field(default_factory=list)
    shots: list[ResolvedShotIR] = Field(default_factory=list)
    asset_requirements: list[AssetRequirementIR] = Field(default_factory=list)
    anchor_bindings: list[AnchorBindingIR] = Field(default_factory=list)
    defaults_used: list[dict[str, str]] = Field(default_factory=list)
    unresolved: list[dict[str, str]] = Field(default_factory=list)
    contradictions: list[dict[str, str]] = Field(default_factory=list)
