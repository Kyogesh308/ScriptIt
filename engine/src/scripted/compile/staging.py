from __future__ import annotations

from scripted.compile.project_config import ProjectConfig
from scripted.ir.provenance import Prov
from scripted.ir.screenplay import ScreenplayIR
from scripted.ir.staging import (
    AnchorBindingIR,
    AssetRequirementIR,
    EntityEntry,
    PlacementIR,
    ResolvedShotIR,
    StagingIR,
)


def compile_staging_ir(
    screenplay_ir: ScreenplayIR,
    config: ProjectConfig | None = None,
) -> StagingIR:
    _ = config or ProjectConfig()
    entities: list[EntityEntry] = []
    asset_reqs: list[AssetRequirementIR] = []
    anchor_bindings: list[AnchorBindingIR] = []
    defaults_used: list[dict[str, str]] = []
    unresolved: list[dict[str, str]] = []

    for ch in screenplay_ir.characters:
        entities.append(EntityEntry(id=ch.id, kind="character", name=ch.name.value or ch.id))
        asset_reqs.append(
            AssetRequirementIR(
                id=ch.id,
                kind="character",
                description=ch.appearance.value or ch.name.value or ch.id,
            )
        )
    for att in screenplay_ir.attires:
        entities.append(EntityEntry(id=att.id, kind="attire", name=att.id))
        asset_reqs.append(
            AssetRequirementIR(id=att.id, kind="attire", description=att.description.value or att.id)
        )
    for loc in screenplay_ir.locations:
        entities.append(EntityEntry(id=loc.id, kind="location", name=loc.name.value or loc.id))
        asset_reqs.append(
            AssetRequirementIR(id=loc.id, kind="environment", description=loc.description.value or loc.id)
        )
        for anc in loc.anchors:
            anchor_bindings.append(
                AnchorBindingIR(
                    anchor=f"{loc.id}.{anc.name}",
                    description=anc.description.value or anc.name,
                    geometry="PENDING_STAGE_3",
                )
            )
    for obj in screenplay_ir.objects:
        entities.append(EntityEntry(id=obj.id, kind="object", name=obj.name.value or obj.id))
        asset_reqs.append(
            AssetRequirementIR(id=obj.id, kind="object", description=obj.description.value or obj.id)
        )

    # Track per-scene placements for INHERIT-PLACEMENT (Phase 0 R-6: same scene only)
    last_scene_id: str | None = None
    scene_placements: dict[str, tuple[str, str]] = {}  # entity_id -> (anchor_qualified, source_shot_id)
    resolved_shots: list[ResolvedShotIR] = []

    for shot in screenplay_ir.shots:
        if shot.scene_id != last_scene_id:
            scene_placements = {}
            last_scene_id = shot.scene_id

        loc_id = shot.location_id.value or ""
        placements: list[PlacementIR] = []

        # Explicit placements from this shot
        for ent_id, anchor_name in sorted(shot.named_anchors.items()):
            qualified = f"{loc_id}.{anchor_name}" if loc_id else anchor_name
            placements.append(
                PlacementIR(
                    entity=ent_id,
                    anchor_qualified=qualified,
                    prov=Prov[str](value=qualified, prov="DIRECTOR", src=shot.src),
                )
            )
            scene_placements[ent_id] = (qualified, shot.id)

        # Inherit placements from earlier shot in same scene
        for ent_id, (prev_qual, prev_shot_id) in sorted(scene_placements.items()):
            if ent_id not in shot.named_anchors:
                placements.append(
                    PlacementIR(
                        entity=ent_id,
                        anchor_qualified=prev_qual,
                        inherited_from=prev_shot_id,
                        prov=Prov[str](
                            value=prev_qual,
                            prov="DERIVED",
                            rule="INHERIT-PLACEMENT",
                        ),
                    )
                )

        # Track defaults and unresolved camera/timing fields
        for fname, fprov in [
            ("camera.size", shot.camera.size),
            ("camera.angle", shot.camera.angle),
            ("camera.movement", shot.camera.movement),
            ("camera.lens_mm", shot.camera.lens_mm),
            ("transition_out", shot.transition_out),
            ("duration_ms", shot.duration_ms),
        ]:
            if fprov.prov == "DEFAULT":
                defaults_used.append({"shot": shot.id, "field": fname, "default_id": fprov.default_id or ""})
            elif fprov.prov == "UNRESOLVED" and fname in {"camera.size", "camera.angle"}:
                unresolved.append({"shot": shot.id, "field": fname, "reason": fprov.reason or ""})

        dlg_ids = [d.id for d in screenplay_ir.dialogue if d.shot_id == shot.id]
        act_ids = [a.id for a in screenplay_ir.actions if a.shot_id == shot.id]

        resolved_shots.append(
            ResolvedShotIR(
                id=shot.id,
                scene_id=shot.scene_id,
                location_id=shot.location_id,
                storyboard=shot.storyboard,
                placements=placements,
                relations=shot.relations,
                camera=shot.camera,
                duration_ms=shot.duration_ms,
                transition_out=shot.transition_out,
                lighting=shot.lighting,
                dialogue_ids=dlg_ids,
                action_ids=act_ids,
            )
        )

    return StagingIR(
        source=screenplay_ir.source,
        entities=entities,
        shots=resolved_shots,
        asset_requirements=asset_reqs,
        anchor_bindings=anchor_bindings,
        defaults_used=defaults_used,
        unresolved=unresolved,
    )
