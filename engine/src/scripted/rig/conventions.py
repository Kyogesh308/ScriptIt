from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class RigConventionsSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int = 1
    forward_axis: str = "+Y"
    up_axis: str = "+Z"
    required_bones: tuple[str, ...] = (
        "root", "pelvis", "spine_01", "head",
        "thigh_L", "shin_L", "foot_L",
        "thigh_R", "shin_R", "foot_R",
        "upperarm_L", "forearm_L", "hand_L",
        "upperarm_R", "forearm_R", "hand_R",
    )
    retargeting_ready: bool = True
