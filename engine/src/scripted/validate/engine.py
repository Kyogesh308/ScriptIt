from __future__ import annotations

from scripted.compile.project_config import ProjectConfig
from scripted.ir.screenplay import IRFinding, ScreenplayIR
from scripted.ir.staging import StagingIR
from scripted.ir.vocab import (
    CAMERA_ANGLES,
    CAMERA_MOVEMENTS,
    CAMERA_SIZES,
    SPATIAL_RELATIONS,
    TRANSITIONS_OUT,
)


def validate_ir(
    source_bytes: bytes,
    screenplay_ir: ScreenplayIR,
    staging_ir: StagingIR,
    config: ProjectConfig | None = None,
) -> list[IRFinding]:
    cfg = config or ProjectConfig()
    findings: list[IRFinding] = list(screenplay_ir.findings)

    loc_map = {loc.id: loc for loc in screenplay_ir.locations}
    char_map = {ch.id: ch for ch in screenplay_ir.characters}
    obj_map = {obj.id: obj for obj in screenplay_ir.objects}
    scene_ids = {sc.id for sc in screenplay_ir.scenes}
    used_anchors: set[str] = set()

    # Map speaker cue -> character id
    cue_to_char: dict[str, str] = {}
    for ch in screenplay_ir.characters:
        for cue in ch.cues:
            cue_to_char[cue.upper()] = ch.id
        if ch.name.value:
            cue_to_char[ch.name.value.upper()] = ch.id
        if ch.attire_default and not any(a.id == ch.attire_default for a in screenplay_ir.attires):
            findings.append(
                IRFinding(
                    code="E-REF-001",
                    severity="E",
                    message=f"Character {ch.id} references undefined attire '{ch.attire_default}'.",
                    entity_id=ch.id,
                )
            )

    # Dialogue checks (E-DLG-001, E-DLG-002)
    for dlg in screenplay_ir.dialogue:
        if not dlg.speaker:
            findings.append(
                IRFinding(
                    code="E-DLG-001",
                    severity="E",
                    message=f"Dialogue {dlg.id} has no defined speaker.",
                    entity_id=dlg.id,
                    span=dlg.span,
                )
            )
        span_bytes = source_bytes[dlg.span.start_byte : dlg.span.end_byte].decode("utf-8", errors="replace").rstrip("\r\n")
        if span_bytes != dlg.text:
            findings.append(
                IRFinding(
                    code="E-DLG-002",
                    severity="E",
                    message=f"Dialogue {dlg.id} text differs from source span bytes.",
                    entity_id=dlg.id,
                    span=dlg.span,
                )
            )

    # Unassigned elements (W-UNA-001)
    for ua in screenplay_ir.unassigned_elements:
        findings.append(
            IRFinding(
                code="W-UNA-001",
                severity="W",
                message=f"{ua.kind.capitalize()} in {ua.scene_id} is not assigned to any @shot block.",
                entity_id=ua.scene_id,
                span=ua.span,
            )
        )

    # Per-shot checks
    shot_map = {sh.id: sh for sh in screenplay_ir.shots}
    for rshot in staging_ir.shots:
        ashot = shot_map[rshot.id]
        if ashot.scene_id and scene_ids and ashot.scene_id not in scene_ids:
            findings.append(
                IRFinding(
                    code="E-REF-001",
                    severity="E",
                    message=f"Shot {ashot.id} references undefined scene '{ashot.scene_id}'.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )

        loc_id = ashot.location_id.value
        loc = loc_map.get(loc_id) if loc_id else None
        if loc_id and loc is None and loc_id.count("-") != 4:  # allow UUID location_uid from ScriptIt
            findings.append(
                IRFinding(
                    code="E-REF-001",
                    severity="E",
                    message=f"Shot {ashot.id} references undefined location '{loc_id}'.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )

        if ashot.storyboard.prov == "UNRESOLVED":
            findings.append(
                IRFinding(
                    code="E-REQ-001",
                    severity="E",
                    message=f"Shot {ashot.id} is missing required storyboard description.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )

        # Camera vocab & required checks (E-CAM-001)
        csize = ashot.camera.size.value
        cang = ashot.camera.angle.value
        cmov = ashot.camera.movement.value
        tout = ashot.transition_out.value

        if not csize or csize not in CAMERA_SIZES:
            findings.append(
                IRFinding(
                    code="E-CAM-001",
                    severity="E",
                    message=f"Shot {ashot.id} camera.size '{csize or ''}' is missing or outside controlled vocabulary.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )
        if not cang or cang not in CAMERA_ANGLES:
            findings.append(
                IRFinding(
                    code="E-CAM-001",
                    severity="E",
                    message=f"Shot {ashot.id} camera.angle '{cang or ''}' is missing or outside controlled vocabulary.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )
        if cmov and cmov not in CAMERA_MOVEMENTS:
            findings.append(
                IRFinding(
                    code="E-CAM-001",
                    severity="E",
                    message=f"Shot {ashot.id} camera.movement '{cmov}' is outside controlled vocabulary.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )
        if tout and tout not in TRANSITIONS_OUT:
            findings.append(
                IRFinding(
                    code="E-CAM-001",
                    severity="E",
                    message=f"Shot {ashot.id} transition_out '{tout}' is outside controlled vocabulary.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )

        # Anchors & exclusivity (E-ANC-001, E-ANC-003)
        declared_anchors = {a.name: a for a in loc.anchors} if loc else {}
        anchor_occupants: dict[str, list[str]] = {}
        for ent_id, anc_name in ashot.named_anchors.items():
            if ent_id not in char_map and ent_id not in obj_map:
                findings.append(
                    IRFinding(
                        code="E-REF-001",
                        severity="E",
                        message=f"Shot {ashot.id} places undefined entity '{ent_id}'.",
                        entity_id=ashot.id,
                        span=ashot.src,
                    )
                )
            if loc is not None and anc_name not in declared_anchors:
                findings.append(
                    IRFinding(
                        code="E-ANC-001",
                        severity="E",
                        message=f"Shot {ashot.id} uses undeclared anchor '{anc_name}' on {loc.id}.",
                        entity_id=ashot.id,
                        span=ashot.src,
                    )
                )
            elif loc is not None:
                used_anchors.add(f"{loc.id}.{anc_name}")
            anchor_occupants.setdefault(anc_name, []).append(ent_id)

        for anc_name, occupants in anchor_occupants.items():
            if len(occupants) > 1 and anc_name in declared_anchors and declared_anchors[anc_name].exclusive:
                findings.append(
                    IRFinding(
                        code="E-ANC-003",
                        severity="E",
                        message=f"Shot {ashot.id} places multiple entities ({', '.join(occupants)}) on exclusive anchor '{anc_name}'.",
                        entity_id=ashot.id,
                        span=ashot.src,
                    )
                )

        # Spatial relations (E-REL-001, E-REL-002)
        present_entities = {p.entity for p in rshot.placements} | set(declared_anchors.keys())
        for rel in ashot.relations:
            if not rel.frame.strip():
                findings.append(
                    IRFinding(
                        code="E-REL-001",
                        severity="E",
                        message=f"Shot {ashot.id} relation '{rel.subject} {rel.relation} {rel.object}' is missing a reference frame.",
                        entity_id=ashot.id,
                        span=rel.src or ashot.src,
                    )
                )
            if rel.relation not in SPATIAL_RELATIONS:
                findings.append(
                    IRFinding(
                        code="E-SYN-002",
                        severity="E",
                        message=f"Shot {ashot.id} relation '{rel.relation}' is outside controlled vocabulary.",
                        entity_id=ashot.id,
                        span=rel.src or ashot.src,
                    )
                )
            if rel.subject and rel.subject not in present_entities:
                findings.append(
                    IRFinding(
                        code="E-REL-002",
                        severity="E",
                        message=f"Shot {ashot.id} relation subject '{rel.subject}' is not placed in this shot.",
                        entity_id=ashot.id,
                        span=rel.src or ashot.src,
                    )
                )

        # Speakers in shot must have placement or inheritance (E-STG-001)
        placed_ids = {p.entity for p in rshot.placements}
        for dlg_id in rshot.dialogue_ids:
            dlg = next((d for d in screenplay_ir.dialogue if d.id == dlg_id), None)
            if dlg and dlg.speaker:
                cid = cue_to_char.get(dlg.speaker.upper())
                if cid and cid not in placed_ids:
                    findings.append(
                        IRFinding(
                            code="E-STG-001",
                            severity="E",
                            message=f"Speaker {cid} speaks in {ashot.id} without placement or inheritance.",
                            entity_id=ashot.id,
                            span=dlg.span,
                        )
                    )

        # Duration warning (W-TIM-001)
        if ashot.duration_ms.prov == "UNRESOLVED":
            findings.append(
                IRFinding(
                    code="W-TIM-001",
                    severity="W",
                    message=f"Shot {ashot.id} has no duration_ms specified.",
                    entity_id=ashot.id,
                    span=ashot.src,
                )
            )

    # Defaults used (W-DEF-001 / E-DEF-001 in strict mode)
    for du in staging_ir.defaults_used:
        findings.append(
            IRFinding(
                code="E-DEF-001" if cfg.strict_mode else "W-DEF-001",
                severity="E" if cfg.strict_mode else "W",
                message=f"Default '{du['default_id']}' applied to {du['shot']}.{du['field']}.",
                entity_id=du["shot"],
            )
        )

    # Unused anchors (I-ANC-001)
    for loc in screenplay_ir.locations:
        for anc in loc.anchors:
            qual = f"{loc.id}.{anc.name}"
            if qual not in used_anchors:
                findings.append(
                    IRFinding(
                        code="I-ANC-001",
                        severity="I",
                        message=f"Anchor '{qual}' is declared but never used in any shot.",
                        entity_id=loc.id,
                    )
                )

    return findings
