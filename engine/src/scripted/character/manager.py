from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical
from scripted.registry.licences import LicenceRecord

DEFAULT_POSES = ("standing_idle", "seated", "alert")


class CharacterAssetSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity_id: str
    asset_id: str
    stylised_base: str = "stylised_human_v1"
    attire_variants: list[str] = Field(default_factory=list)
    poses: list[str] = Field(default_factory=lambda: list(DEFAULT_POSES))
    licence_record_id: str
    approved: bool = False
    is_proxy: bool = False

    def asset_hash(self) -> str:
        return sha256_canonical(self.model_dump(mode="json"))


class NeutralProxySpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity_id: str
    label: str
    shape: str = "capsule"
    is_proxy: bool = True


def resolve_entity_asset(
    entity_id: str,
    character_assets: dict[str, CharacterAssetSpec],
    licences: dict[str, LicenceRecord],
) -> tuple[CharacterAssetSpec | NeutralProxySpec, list[dict[str, str]]]:
    """Resolve character asset or fall back to labelled neutral proxy (TD-P1-07)."""
    findings: list[dict[str, str]] = []
    spec = character_assets.get(entity_id)
    if spec is None:
        findings.append(
            {
                "code": "QA-PRX-001",
                "severity": "I",
                "message": f"Entity '{entity_id}' has no approved asset; using neutral labelled proxy.",
            }
        )
        return NeutralProxySpec(entity_id=entity_id, label=entity_id), findings

    lic = licences.get(spec.licence_record_id)
    if lic is None or lic.status != "cleared":
        findings.append(
            {
                "code": "QA-LIC-001",
                "severity": "E",
                "message": f"Asset '{spec.asset_id}' for '{entity_id}' lacks a cleared licence record.",
            }
        )
    return spec, findings
