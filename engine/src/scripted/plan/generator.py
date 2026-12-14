from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from scripted.command_api.schemas import (
    CommandProvenance,
    PlannedCommand,
    validate_command_args,
)
from scripted.graph.hashing import sha256_canonical
from scripted.ir.staging import StagingIR
from scripted.scene.digest import SceneDigest


class AnchorBindingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    anchor_qualified_id: str
    x_um: int
    y_um: int
    z_um: int
    yaw_udeg: int = 0
    clearance_um: int = 500_000


class CommandPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    command_api: int = 1
    plan_version: int = 1
    source_staging_ir_hash: str
    plan_hash: str
    commands: list[PlannedCommand] = Field(default_factory=list)
    expected_digest: SceneDigest


def generate_command_plan(
    staging_ir: StagingIR,
    staging_ir_hash: str,
    anchor_bindings: list[AnchorBindingInput] | None = None,
    lookdev_preset_id: str = "window_key_interior",
    render_engine: str = "WORKBENCH",
) -> CommandPlan:
    """Pure, Level A deterministic Command Plan generator (P1-T05)."""
    bindings = sorted(anchor_bindings or [], key=lambda b: b.anchor_qualified_id)
    commands: list[PlannedCommand] = []
    cmd_seq = 0

    def add_cmd(cmd: str, args: dict[str, Any], ir_path: str, prov: str = "DIRECTOR", default_id: str | None = None) -> None:
        nonlocal cmd_seq
        cmd_seq += 1
        validate_command_args(cmd, args)
        commands.append(
            PlannedCommand(
                id=f"c{cmd_seq:04d}",
                cmd=cmd,
                args=args,
                src=CommandProvenance(ir_path=ir_path, prov=prov, default_id=default_id),  # type: ignore[arg-type]
            )
        )

    # 1. Scenes
    scene_ids = sorted({sh.scene_id for sh in staging_ir.shots}) or ["SC001"]
    for idx, sc_id in enumerate(scene_ids):
        add_cmd(
            "scene.create",
            {"scene_id": sc_id, "units": "metre", "fps_num": 24, "fps_den": 1, "res_x": 960, "res_y": 540},
            f"scenes[{idx}]",
            prov="DEFAULT",
            default_id="DFLT-FRAME-01",
        )

    # 2. Environments
    locs = sorted([e for e in staging_ir.entities if e.kind == "location"], key=lambda e: e.id)
    for idx, loc in enumerate(locs):
        add_cmd(
            "env.load",
            {"location_id": loc.id, "asset_id": f"AST_ENV_{loc.id}", "version": 1},
            f"entities[{idx}]",
        )

    # 3. Anchor bindings
    bound_anchors: dict[str, tuple[int, int, int, int]] = {}
    for idx, b in enumerate(bindings):
        add_cmd(
            "env.bind_anchor",
            {
                "anchor_qualified_id": b.anchor_qualified_id,
                "x_um": b.x_um,
                "y_um": b.y_um,
                "z_um": b.z_um,
                "yaw_udeg": b.yaw_udeg,
                "clearance_um": b.clearance_um,
            },
            f"anchor_bindings[{idx}]",
        )
        bound_anchors[b.anchor_qualified_id] = (b.x_um, b.y_um, b.z_um, b.yaw_udeg)

    # 4. Shots, entity placements, cameras, lighting, render config (ordered by shot order)
    expected_placements: dict[str, str] = {}
    expected_cameras: dict[str, str] = {}
    frame_cursor = 1001

    for s_idx, shot in enumerate(staging_ir.shots):
        dur_frames = max(1, round(((shot.duration_ms.value or 4000) / 1000) * 24))
        add_cmd(
            "shot.create",
            {"shot_id": shot.id, "start_frame": frame_cursor, "end_frame": frame_cursor + dur_frames - 1},
            f"shots[{s_idx}]",
        )
        frame_cursor += dur_frames

        targets: list[str] = []
        for p_idx, pl in enumerate(sorted(shot.placements, key=lambda x: x.entity)):
            if pl.entity.startswith("OBJ_"):
                add_cmd(
                    "prop.place",
                    {"object_id": pl.entity, "anchor": pl.anchor_qualified},
                    f"shots[{s_idx}].placements[{p_idx}]",
                    prov="DERIVED" if pl.inherited_from else "DIRECTOR",
                )
            else:
                add_cmd(
                    "entity.place",
                    {"entity_id": pl.entity, "anchor": pl.anchor_qualified, "yaw_udeg": 0},
                    f"shots[{s_idx}].placements[{p_idx}]",
                    prov="DERIVED" if pl.inherited_from else "DIRECTOR",
                )
            expected_placements[f"{shot.id}:{pl.entity}"] = pl.anchor_qualified
            targets.append(pl.entity)

        if not targets:
            targets = ["CHR_PROXY"]

        csize = shot.camera.size.value or "medium"
        cang = shot.camera.angle.value or "eye_level"
        cmov = shot.camera.movement.value or "static"
        preset = f"{csize}.{cang}.{cmov}"
        lens_um = (shot.camera.lens_mm.value or 35) * 1000

        add_cmd(
            "camera.set",
            {"shot_id": shot.id, "preset": preset, "targets": targets, "lens_um": lens_um},
            f"shots[{s_idx}].camera",
        )
        expected_cameras[shot.id] = preset

        add_cmd(
            "light.apply_preset",
            {"scope": "shot", "scope_id": shot.id, "preset_id": lookdev_preset_id, "version": 1},
            f"shots[{s_idx}].lighting",
        )
        add_cmd(
            "render.configure",
            {"shot_id": shot.id, "profile_id": "RP-LOCAL-A.storyboard.v1", "engine": render_engine, "samples": 16, "seed": 1, "res_x": 960, "res_y": 540},
            f"shots[{s_idx}]",
            prov="DEFAULT",
            default_id="DFLT-RENDER-01",
        )

    expected_digest = SceneDigest(
        scene_ids=scene_ids,
        location_ids=[l.id for l in locs],
        bound_anchors=sorted(bound_anchors.keys()),
        placements=expected_placements,
        cameras=expected_cameras,
    )

    plan_payload = [c.model_dump(mode="json") for c in commands]
    plan_hash = sha256_canonical({"source": staging_ir_hash, "commands": plan_payload})

    return CommandPlan(
        source_staging_ir_hash=staging_ir_hash,
        plan_hash=plan_hash,
        commands=commands,
        expected_digest=expected_digest,
    )
