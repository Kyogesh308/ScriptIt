from __future__ import annotations

import hashlib
from typing import Any

from scripted.compile.project_config import ProjectConfig
from scripted.ir.ids import IdLedger
from scripted.ir.provenance import Prov, SourceSpan
from scripted.ir.screenplay import (
    ActionIR,
    AnchorDecl,
    AttireIR,
    CameraIR,
    CharacterIR,
    DialogueIR,
    IRFinding,
    LocationIR,
    ObjectIR,
    RelationIR,
    SceneIR,
    ScreenplayIR,
    ShotAuthoredIR,
    SourceInfo,
    UnassignedElementIR,
)
from scripted.syntax.fountain import tokenize_fountain
from scripted.syntax.tokens import Span


def _to_span(sp: Span) -> SourceSpan:
    return SourceSpan(
        file=sp.file,
        start_byte=sp.start_byte,
        end_byte=sp.end_byte,
        line=sp.line,
        col=sp.col,
    )


def _prov_str(
    val: str | None,
    span: SourceSpan | None,
    config: ProjectConfig,
    default_key: str | None = None,
    blocks: list[str] | None = None,
    reason: str = "Value omitted in source",
) -> Prov[str]:
    if val is not None and val != "":
        return Prov[str](value=val, prov="DIRECTOR", src=span)
    if default_key and default_key in config.defaults:
        return Prov[str](
            value=config.defaults[default_key],
            prov="DEFAULT",
            default_id=default_key,
            default_table_version=config.default_table_version,
        )
    return Prov[str](value=None, prov="UNRESOLVED", reason=reason, blocks=blocks or [])


def _prov_int(
    val: str | None,
    span: SourceSpan | None,
    config: ProjectConfig,
    default_key: str | None = None,
    blocks: list[str] | None = None,
) -> Prov[int]:
    if val is not None and val.strip() != "":
        try:
            return Prov[int](value=int(val.strip()), prov="DIRECTOR", src=span)
        except ValueError:
            return Prov[int](value=None, prov="UNRESOLVED", src=span, reason=f"Invalid integer '{val}'", blocks=blocks or [])
    if default_key and default_key in config.defaults:
        return Prov[int](
            value=int(config.defaults[default_key]),
            prov="DEFAULT",
            default_id=default_key,
            default_table_version=config.default_table_version,
        )
    return Prov[int](value=None, prov="UNRESOLVED", reason="Integer value omitted", blocks=blocks or [])


def build_screenplay_ir(
    source: str,
    file_name: str = "screenplay.fountain",
    config: ProjectConfig | None = None,
    ledger: IdLedger | None = None,
) -> ScreenplayIR:
    cfg = config or ProjectConfig()
    id_ledger = ledger or IdLedger()
    tokens, syntax_findings = tokenize_fountain(source, file_name)

    source_bytes = source.encode("utf-8")
    src_info = SourceInfo(
        file=file_name,
        sha256=hashlib.sha256(source_bytes).hexdigest(),
        byte_length=len(source_bytes),
    )

    ir = ScreenplayIR(project_title=cfg.title, source=src_info)
    for sf in syntax_findings:
        ir.findings.append(
            IRFinding(
                code=sf.code,
                severity=sf.severity,
                message=sf.message,
                span=_to_span(sf.span),
            )
        )

    current_scene_id: str | None = None
    current_shot_id: str | None = None
    current_speaker: str | None = None
    current_delivery: str | None = None
    scene_counter = 0
    dlg_counter = 0
    act_counter = 0

    for tok in tokens:
        sp = _to_span(tok.span)

        if tok.kind == "title_page" and tok.text.lower().startswith("title:"):
            ir.project_title = tok.text.split(":", 1)[1].strip() or ir.project_title
            continue

        if tok.kind == "director_block":
            bk = tok.block_kind
            bid = tok.block_id or ""
            data = tok.block_data
            fspans = {k: _to_span(v) for k, v in tok.field_spans.items()}

            if bk in {"character", "attire", "location", "object", "shot"} and bid:
                err = id_ledger.register(bid, bk)
                if err:
                    ir.findings.append(
                        IRFinding(
                            code=err,
                            severity="E",
                            message=f"Invalid or duplicate {bk} ID '{bid}'.",
                            entity_id=bid,
                            span=sp,
                        )
                    )

            if bk == "character":
                cues_raw = str(data.get("cues", ""))
                cues = [c.strip() for c in cues_raw.split(",") if c.strip()]
                name_val = str(data.get("name", ""))
                if name_val and name_val.upper() not in [c.upper() for c in cues]:
                    cues.append(name_val.upper())
                ir.characters.append(
                    CharacterIR(
                        id=bid,
                        name=_prov_str(name_val, fspans.get("name") or sp, cfg, blocks=["S2"]),
                        cues=cues,
                        appearance=_prov_str(data.get("appearance"), fspans.get("appearance"), cfg, blocks=["S2"]),
                        attire_default=data.get("attire_default"),
                        voice_note=_prov_str(data.get("voice_note"), fspans.get("voice_note"), cfg, blocks=["S6"]),
                    )
                )
            elif bk == "attire":
                ir.attires.append(
                    AttireIR(
                        id=bid,
                        character_id=str(data.get("character", "")),
                        description=_prov_str(data.get("description"), fspans.get("description"), cfg, blocks=["S2"]),
                    )
                )
            elif bk == "location":
                anchors: list[AnchorDecl] = []
                raw_anchors = data.get("anchors")
                if isinstance(raw_anchors, list):
                    for item in raw_anchors:
                        if isinstance(item, dict):
                            aname = str(item.get("name", ""))
                            adesc = str(item.get("description", ""))
                            excl = str(item.get("exclusive", "false")).lower() == "true"
                            anchors.append(
                                AnchorDecl(
                                    name=aname,
                                    description=_prov_str(adesc, sp, cfg, blocks=["S3"]),
                                    exclusive=excl,
                                )
                            )
                elif isinstance(raw_anchors, dict):
                    for aname, adesc in raw_anchors.items():
                        desc_str = str(adesc)
                        excl = "[exclusive]" in desc_str
                        clean_desc = desc_str.replace("[exclusive]", "").strip()
                        anchors.append(
                            AnchorDecl(
                                name=str(aname),
                                description=_prov_str(clean_desc, sp, cfg, blocks=["S3"]),
                                exclusive=excl,
                            )
                        )
                ir.locations.append(
                    LocationIR(
                        id=bid,
                        name=_prov_str(data.get("name"), fspans.get("name") or sp, cfg, blocks=["S3"]),
                        int_ext=str(data.get("int_ext", "")),
                        description=_prov_str(data.get("description"), fspans.get("description"), cfg, blocks=["S3"]),
                        anchors=anchors,
                    )
                )
            elif bk == "object":
                ir.objects.append(
                    ObjectIR(
                        id=bid,
                        name=_prov_str(data.get("name"), fspans.get("name") or sp, cfg, blocks=["S3"]),
                        category=str(data.get("category", "prop")),
                        description=_prov_str(data.get("description"), fspans.get("description"), cfg, blocks=["S3"]),
                        location_id=data.get("location"),
                    )
                )
            elif bk == "shot":
                sc_ref = str(data.get("scene") or current_scene_id or "")
                current_shot_id = bid
                cam_raw: dict[str, Any] = data.get("camera") if isinstance(data.get("camera"), dict) else {}
                na_raw: dict[str, str] = (
                    {str(k): str(v) for k, v in data.get("named_anchors", {}).items()}
                    if isinstance(data.get("named_anchors"), dict)
                    else {}
                )
                rels: list[RelationIR] = []
                if isinstance(data.get("relations"), list):
                    for r in data["relations"]:
                        if isinstance(r, dict):
                            rels.append(
                                RelationIR(
                                    subject=str(r.get("subject", "")),
                                    relation=str(r.get("relation", "")),
                                    object=str(r.get("object", "")),
                                    frame=str(r.get("frame", "")),
                                    src=sp,
                                )
                            )
                ir.shots.append(
                    ShotAuthoredIR(
                        id=bid,
                        scene_id=sc_ref,
                        location_id=_prov_str(data.get("location") or data.get("location_uid"), fspans.get("location"), cfg, blocks=["S5"]),
                        storyboard=_prov_str(data.get("storyboard"), fspans.get("storyboard"), cfg, blocks=["S5"]),
                        named_anchors=na_raw,
                        relations=rels,
                        camera=CameraIR(
                            size=_prov_str(cam_raw.get("size"), fspans.get("camera.size"), cfg, "camera.size", blocks=["S5"]),
                            angle=_prov_str(cam_raw.get("angle"), fspans.get("camera.angle"), cfg, "camera.angle", blocks=["S5"]),
                            movement=_prov_str(cam_raw.get("movement"), fspans.get("camera.movement"), cfg, "camera.movement", blocks=["S5"]),
                            lens_mm=_prov_int(cam_raw.get("lens_mm"), fspans.get("camera.lens_mm"), cfg, "camera.lens_mm", blocks=["S5"]),
                            framing_note=_prov_str(cam_raw.get("framing_note"), fspans.get("camera.framing_note"), cfg),
                        ),
                        lighting=_prov_str(data.get("lighting"), fspans.get("lighting"), cfg),
                        duration_ms=_prov_int(data.get("duration_ms"), fspans.get("duration_ms"), cfg, "shot.duration_ms"),
                        transition_out=_prov_str(data.get("transition_out"), fspans.get("transition_out"), cfg, "transition_out"),
                        src=sp,
                    )
                )
            elif bk == "note":
                ir.notes.append(str(data.get("text", tok.text)))
            continue

        if tok.kind == "scene_heading":
            scene_counter += 1
            current_scene_id = f"SC{scene_counter:03d}"
            current_shot_id = None
            current_speaker = None
            current_delivery = None
            ir.scenes.append(
                SceneIR(
                    id=current_scene_id,
                    number=scene_counter,
                    heading=Prov[str](value=tok.text, prov="DIRECTOR", src=sp),
                )
            )
            continue

        if tok.kind == "character":
            current_speaker = tok.text.split("(")[0].strip().upper()
            current_delivery = None
            continue

        if tok.kind == "parenthetical":
            current_delivery = tok.text.strip()
            continue

        if tok.kind == "dialogue":
            dlg_counter += 1
            sc_id = current_scene_id or "SC000"
            if current_shot_id is None:
                ir.unassigned_elements.append(
                    UnassignedElementIR(kind="dialogue", text=tok.text, scene_id=sc_id, span=sp)
                )
            ir.dialogue.append(
                DialogueIR(
                    id=f"DLG_{dlg_counter:04d}",
                    speaker=current_speaker or "",
                    text=tok.text,
                    delivery=current_delivery,
                    scene_id=sc_id,
                    shot_id=current_shot_id,
                    span=sp,
                )
            )
            current_delivery = None
            continue

        if tok.kind == "action":
            act_counter += 1
            sc_id = current_scene_id or "SC000"
            if current_shot_id is None:
                ir.unassigned_elements.append(
                    UnassignedElementIR(kind="action", text=tok.text, scene_id=sc_id, span=sp)
                )
            ir.actions.append(
                ActionIR(
                    id=f"ACT_{act_counter:04d}",
                    text=tok.text,
                    scene_id=sc_id,
                    shot_id=current_shot_id,
                    span=sp,
                )
            )
            current_speaker = None
            current_delivery = None
            continue

        if tok.kind == "note":
            ir.notes.append(tok.text)

    return ir
