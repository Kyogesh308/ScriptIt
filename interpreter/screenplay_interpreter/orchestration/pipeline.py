from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from scripted.cli import _compile_text

from screenplay_interpreter.compile.fountain_emitter import (
    emit_fountain,
    emit_project_yaml,
)
from screenplay_interpreter.ingestion.document_reader import ingest_document
from screenplay_interpreter.ir.production_ir import (
    CPIRBundle,
    CPIRCharacter,
    CPIRElementRef,
    CPIRLocation,
    CPIRScene,
    CPIRShot,
)
from screenplay_interpreter.registry.id_ledger import IDLedger
from screenplay_interpreter.structure.layout_classifier import (
    classify_pages_to_elements,
    segment_scenes,
)


def run_tsi_pipeline(
    input_path: Path,
    out_dir: Path,
    from_scene: int = 1,
    to_scene: int = 5,
    strict_mode: bool = True,
) -> dict[str, Any]:
    """Run deterministic TSI pipeline S0-S13 on scenes [from_scene..to_scene] and verify with engine oracle."""
    out_dir.mkdir(parents=True, exist_ok=True)
    pages, ingest_rep = ingest_document(input_path)
    elements, repair_q = classify_pages_to_elements(pages)
    all_scenes = segment_scenes(elements)
    selected = all_scenes[max(0, from_scene - 1) : to_scene]

    ledger = IDLedger()
    chars_map: dict[str, CPIRCharacter] = {}
    locs_map: dict[str, CPIRLocation] = {}
    cpir_scenes: list[CPIRScene] = []
    sidecar: list[dict[str, Any]] = []

    for idx, sc in enumerate(selected, start=1):
        sc_id = f"SC{idx:03d}"
        loc_id = ledger.get_or_create_loc(sc.heading)
        if loc_id not in locs_map:
            int_ext = "EXT." if sc.heading.upper().startswith("EXT") else "INT."
            locs_map[loc_id] = CPIRLocation(
                id=loc_id,
                name=loc_id.replace("LOC_", "").replace("_", " ").title(),
                int_ext=int_ext,
                anchors=[
                    {"name": "center", "description": "Default scene center anchor."},
                    {"name": "offscreen", "description": "Off-screen position; voice only."},
                ],
            )

        shot_id = ledger.next_shot_id()
        named_anchors: dict[str, str] = {}
        cpir_elems: list[CPIRElementRef] = []
        for el in sc.elements:
            if el.kind == "character_cue":
                # Strip parenthetical extensions for speaker ID, keep cue clean
                clean_cue = re.sub(r"\s*\([^)]*\)\s*", "", el.text).strip().upper()
                if not clean_cue or "," in clean_cue:
                    continue
                chr_id = ledger.get_or_create_chr(clean_cue)
                if chr_id not in chars_map:
                    chars_map[chr_id] = CPIRCharacter(id=chr_id, name=clean_cue.title(), cues=[clean_cue])
                is_vo = any(tag in el.text.upper() for tag in ("(V.O.)", "(O.S.)"))
                named_anchors[chr_id] = "offscreen" if is_vo else "center"
                cpir_elems.append(CPIRElementRef(kind="character_cue", text=clean_cue, line_ids=el.line_ids))
            else:
                cpir_elems.append(CPIRElementRef(kind=el.kind, text=el.text, line_ids=el.line_ids))

        cpir_scenes.append(
            CPIRScene(
                id=sc_id,
                heading=sc.heading,
                shots=[
                    CPIRShot(
                        id=shot_id,
                        scene_id=sc_id,
                        location_id=loc_id,
                        storyboard=f"Scene {sc_id}: {sc.heading}",
                        named_anchors=named_anchors,
                        camera_size="wide",
                        camera_angle="eye_level",
                        camera_movement="static",
                        elements=cpir_elems,
                    )
                ],
            )
        )
        sidecar.append({"block_kind": "shot", "block_id": shot_id, "field": "camera", "class": "Suggested", "confidence": 800})

    bundle = CPIRBundle(
        title=input_path.stem,
        author="Author",
        characters=list(chars_map.values()),
        locations=list(locs_map.values()),
        scenes=cpir_scenes,
    )
    fountain_txt = emit_fountain(bundle)
    yaml_txt = emit_project_yaml(bundle, strict_mode=strict_mode)

    (out_dir / "screenplay.fountain").write_text(fountain_txt, encoding="utf-8")
    (out_dir / "scripted.project.yaml").write_text(yaml_txt, encoding="utf-8")
    (out_dir / "provenance_sidecar.json").write_text(json.dumps(sidecar, indent=2), encoding="utf-8")

    oracle = _compile_text(fountain_txt, yaml_txt, "screenplay.fountain")
    blocking = [{"code": f.code, "message": f.message} for f in oracle["findings"] if f.severity == "E"]
    (out_dir / "engine_oracle.json").write_text(
        json.dumps({"scenes": len(oracle["screenplay_ir"].scenes), "blocking": blocking}, indent=2),
        encoding="utf-8",
    )
    (out_dir / "review.md").write_text(
        f"# TSI Review Report (`{input_path.name}`)\n\n"
        f"- **Scenes compiled:** {len(oracle['screenplay_ir'].scenes)}\n"
        f"- **Blocking findings:** {len(blocking)}\n"
        f"- **Repair queue lines:** {len(repair_q)}\n"
        f"- **Ingest pages:** {ingest_rep.page_count}\n",
        encoding="utf-8",
    )
    return {"scenes": len(oracle["screenplay_ir"].scenes), "blocking": blocking, "out_dir": str(out_dir)}
