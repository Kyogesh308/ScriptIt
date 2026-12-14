from __future__ import annotations

import math
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical


class AnchorBindingRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    anchor_qualified_id: str
    x_um: int
    y_um: int
    z_um: int
    yaw_udeg: int = 0
    clearance_um: int = Field(default=500_000, ge=0)
    exclusive: bool = True
    source: Literal["asset_empty", "director_set"] = "director_set"
    approved: bool = False
    notes: str = ""


class LocationBindingsFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    location_id: str
    version: int = 1
    walkable_radius_um: int = 10_000_000
    bindings: list[AnchorBindingRecord] = Field(default_factory=list)

    def content_hash(self) -> str:
        return sha256_canonical(self.model_dump(mode="json"))


def validate_location_bindings(
    declared_qualified_anchors: list[str],
    bindings_file: LocationBindingsFile,
) -> list[dict[str, str]]:
    """Validate anchor bindings (E-BND-001, E-BND-002, W-BND-003)."""
    findings: list[dict[str, str]] = []
    by_id = {b.anchor_qualified_id: b for b in bindings_file.bindings}

    for qid in declared_qualified_anchors:
        if qid not in by_id:
            findings.append(
                {
                    "code": "E-BND-001",
                    "severity": "E",
                    "message": f"Declared anchor '{qid}' has no transform binding.",
                }
            )

    # Pairwise clearance check for exclusive anchors (E-BND-002)
    b_list = bindings_file.bindings
    for i in range(len(b_list)):
        a = b_list[i]
        dist_origin = math.hypot(a.x_um, a.y_um)
        if dist_origin > bindings_file.walkable_radius_um:
            findings.append(
                {
                    "code": "W-BND-003",
                    "severity": "W",
                    "message": f"Anchor '{a.anchor_qualified_id}' is outside walkable bounds.",
                }
            )
        for j in range(i + 1, len(b_list)):
            b = b_list[j]
            if a.exclusive or b.exclusive:
                dx = a.x_um - b.x_um
                dy = a.y_um - b.y_um
                dz = a.z_um - b.z_um
                dist = math.sqrt(dx * dx + dy * dy + dz * dz)
                min_clear = max(a.clearance_um, b.clearance_um)
                if dist < min_clear:
                    findings.append(
                        {
                            "code": "E-BND-002",
                            "severity": "E",
                            "message": f"Exclusive anchors '{a.anchor_qualified_id}' and '{b.anchor_qualified_id}' overlap within clearance.",
                        }
                    )

    return findings
