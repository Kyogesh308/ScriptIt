from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictCmdModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SceneCreateArgs(StrictCmdModel):
    scene_id: str
    units: Literal["metre"] = "metre"
    fps_num: int = Field(ge=1)
    fps_den: int = Field(ge=1)
    res_x: int = Field(ge=64)
    res_y: int = Field(ge=64)


class EnvLoadArgs(StrictCmdModel):
    location_id: str
    asset_id: str
    version: int = Field(ge=1)


class EnvBindAnchorArgs(StrictCmdModel):
    anchor_qualified_id: str
    x_um: int
    y_um: int
    z_um: int
    yaw_udeg: int = 0
    clearance_um: int = Field(default=500_000, ge=0)


class PropPlaceArgs(StrictCmdModel):
    object_id: str
    anchor: str | None = None
    x_um: int | None = None
    y_um: int | None = None
    z_um: int | None = None


class EntityPlaceArgs(StrictCmdModel):
    entity_id: str
    anchor: str
    yaw_udeg: int = 0


class EntitySetAttireArgs(StrictCmdModel):
    entity_id: str
    attire_id: str


class EntitySetPoseArgs(StrictCmdModel):
    entity_id: str
    pose_id: str


class ShotCreateArgs(StrictCmdModel):
    shot_id: str
    start_frame: int = Field(ge=1)
    end_frame: int = Field(ge=1)


class CameraSetArgs(StrictCmdModel):
    shot_id: str
    preset: str
    targets: list[str] = Field(min_length=1)
    lens_um: int = Field(ge=5_000, le=500_000)


class LightApplyPresetArgs(StrictCmdModel):
    scope: Literal["scene", "shot"]
    scope_id: str
    preset_id: str
    version: int = Field(ge=1)


class RenderConfigureArgs(StrictCmdModel):
    shot_id: str
    profile_id: str
    engine: Literal["WORKBENCH", "EEVEE", "CYCLES"] = "WORKBENCH"
    samples: int = Field(default=16, ge=1)
    seed: int = Field(default=1, ge=0)
    res_x: int = Field(default=960, ge=64)
    res_y: int = Field(default=540, ge=64)


class SceneDigestArgs(StrictCmdModel):
    scope: Literal["scene", "shot"] = "scene"


class SceneSaveArgs(StrictCmdModel):
    path: str  # project-relative only; validated for no '..' or absolute prefix


# Command API v2 (Phase 2 additive commands)
class AudioAttachArgs(StrictCmdModel):
    shot_id: str
    line_id: str
    audio_asset_id: str
    start_ms: int = Field(ge=0)


class FaceApplyVisemeTrackArgs(StrictCmdModel):
    entity_id: str
    track_hash: str
    fps_num: int = Field(default=24, ge=1)


class FaceApplyExpressionTrackArgs(StrictCmdModel):
    entity_id: str
    track_hash: str


class FaceSetRestArgs(StrictCmdModel):
    entity_id: str


class RigVerifyArgs(StrictCmdModel):
    entity_id: str
    rig_version: str


# Command API v3 (Phase 3 additive commands)
class MotionPlayClipArgs(StrictCmdModel):
    entity_id: str
    clip_id: str
    start_ms: int = Field(ge=0)
    speed_ppm: int = Field(default=1_000_000, ge=500_000, le=1_500_000)


class MotionWalkPathArgs(StrictCmdModel):
    entity_id: str
    path_hash: str
    start_ms: int = Field(ge=0)


class InteractSitStandArgs(StrictCmdModel):
    entity_id: str
    anchor_id: str
    start_ms: int = Field(ge=0)


class InteractPropArgs(StrictCmdModel):
    entity_id: str
    prop_id: str
    socket: str
    target_id: str
    start_ms: int = Field(ge=0)


class InteractDoorArgs(StrictCmdModel):
    entity_id: str
    door_id: str
    state: Literal["open", "close"]
    start_ms: int = Field(ge=0)


class CameraMoveArgs(StrictCmdModel):
    shot_id: str
    preset: Literal["static", "pan", "tilt", "dolly", "track", "orbit"]
    start_ms: int = Field(ge=0)
    duration_ms: int = Field(ge=1)


class TimelineVerifyArgs(StrictCmdModel):
    shot_id: str


CommandArgs = (
    SceneCreateArgs
    | EnvLoadArgs
    | EnvBindAnchorArgs
    | PropPlaceArgs
    | EntityPlaceArgs
    | EntitySetAttireArgs
    | EntitySetPoseArgs
    | ShotCreateArgs
    | CameraSetArgs
    | LightApplyPresetArgs
    | RenderConfigureArgs
    | SceneDigestArgs
    | SceneSaveArgs
    | AudioAttachArgs
    | FaceApplyVisemeTrackArgs
    | FaceApplyExpressionTrackArgs
    | FaceSetRestArgs
    | RigVerifyArgs
    | MotionPlayClipArgs
    | MotionWalkPathArgs
    | InteractSitStandArgs
    | InteractPropArgs
    | InteractDoorArgs
    | CameraMoveArgs
    | TimelineVerifyArgs
)

COMMAND_MODELS: dict[str, type[StrictCmdModel]] = {
    "scene.create": SceneCreateArgs,
    "env.load": EnvLoadArgs,
    "env.bind_anchor": EnvBindAnchorArgs,
    "prop.place": PropPlaceArgs,
    "entity.place": EntityPlaceArgs,
    "entity.set_attire": EntitySetAttireArgs,
    "entity.set_pose": EntitySetPoseArgs,
    "shot.create": ShotCreateArgs,
    "camera.set": CameraSetArgs,
    "light.apply_preset": LightApplyPresetArgs,
    "render.configure": RenderConfigureArgs,
    "scene.digest": SceneDigestArgs,
    "scene.save": SceneSaveArgs,
    "audio.attach": AudioAttachArgs,
    "face.apply_viseme_track": FaceApplyVisemeTrackArgs,
    "face.apply_expression_track": FaceApplyExpressionTrackArgs,
    "face.set_rest": FaceSetRestArgs,
    "rig.verify": RigVerifyArgs,
    "motion.play_clip": MotionPlayClipArgs,
    "motion.walk_path": MotionWalkPathArgs,
    "interact.sit": InteractSitStandArgs,
    "interact.stand": InteractSitStandArgs,
    "interact.pick_up": InteractPropArgs,
    "interact.put_down": InteractPropArgs,
    "interact.door": InteractDoorArgs,
    "camera.move": CameraMoveArgs,
    "timeline.verify": TimelineVerifyArgs,
}

COMMAND_ERROR_CODES: dict[str, str] = {
    "C-SCN-001": "Invalid scene creation parameters.",
    "C-ENV-001": "Environment asset missing or licence not cleared.",
    "C-ENV-002": "Environment asset hash mismatch.",
    "C-ANC-001": "Anchor binding invalid or environment not loaded.",
    "C-OBJ-001": "Object asset missing or placement invalid.",
    "C-PLC-001": "Anchor not bound prior to entity placement.",
    "C-PLC-002": "Entity asset or proxy unavailable.",
    "C-ATT-001": "Attire variant not found.",
    "C-POS-001": "Pose incompatible with rig.",
    "C-SHT-001": "Invalid shot frame range or missing scene.",
    "C-CAM-001": "Camera preset unknown or invalid lens.",
    "C-CAM-002": "Camera targets not placed in scene.",
    "C-LGT-001": "Look-Dev lighting preset not found.",
    "C-RND-001": "Render profile invalid or unsupported.",
    "C-DIG-001": "Scene digest read-back failed.",
    "C-IO-001": "Absolute or escaping path rejected in scene.save.",
    "C-VER-001": "Scene-state digest mismatch against expected Command Plan digest.",
}


class CommandProvenance(StrictCmdModel):
    ir_path: str
    prov: Literal["DIRECTOR", "DERIVED", "DEFAULT"]
    default_id: str | None = None


class PlannedCommand(StrictCmdModel):
    id: str
    cmd: str
    args: dict[str, object]
    src: CommandProvenance


class CommandResult(StrictCmdModel):
    ok: bool
    state_delta_hash: str
    errors: list[str] = Field(default_factory=list)


def validate_command_args(cmd: str, args: dict[str, object]) -> StrictCmdModel:
    model = COMMAND_MODELS.get(cmd)
    if model is None:
        raise ValueError(f"Unknown command '{cmd}'")
    parsed = model.model_validate(args)
    if cmd == "scene.save":
        p = str(args.get("path", ""))
        if p.startswith(("/", "\\")) or ":" in p or ".." in p:
            raise ValueError("C-IO-001: Absolute or parent-escaping path rejected.")
    return parsed
