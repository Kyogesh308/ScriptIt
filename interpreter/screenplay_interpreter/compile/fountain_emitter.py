from __future__ import annotations

import yaml

from screenplay_interpreter.ir.production_ir import CPIRBundle


def _sanitise_block_val(val: str) -> str:
    return val.replace("[[", "(").replace("]]", ")").replace("\n", " ").strip()


def emit_fountain(bundle: CPIRBundle) -> str:
    """Pure deterministic Fountain emitter (D-02, §18 edge-case rules)."""
    out: list[str] = [
        f"Title: {_sanitise_block_val(bundle.title)}",
        f"Author: {_sanitise_block_val(bundle.author)}",
        "",
        "[[@meta",
        "syntax_version: 1",
        "generated_by: tsi",
        "]]",
        "",
    ]

    for ch in bundle.characters:
        out.append(f"[[@character {ch.id}")
        out.append(f"name: {_sanitise_block_val(ch.name)}")
        if ch.cues:
            out.append(f"cues: {', '.join(_sanitise_block_val(c) for c in ch.cues)}")
        if ch.appearance:
            out.append(f"appearance: {_sanitise_block_val(ch.appearance)}")
        out.extend(["]]", ""])

    for loc in bundle.locations:
        out.append(f"[[@location {loc.id}")
        out.append(f"name: {_sanitise_block_val(loc.name)}")
        out.append(f"int_ext: {loc.int_ext}")
        if loc.description:
            out.append(f"description: {_sanitise_block_val(loc.description)}")
        out.append("anchors:")
        for anc in loc.anchors:
            out.append(f"  - name: {anc['name']}")
            out.append(f"    description: {_sanitise_block_val(anc.get('description', anc['name']))}")
        out.extend(["]]", ""])

    for sc in bundle.scenes:
        out.extend([sc.heading, ""])
        for sh in sc.shots:
            out.append(f"[[@shot {sh.id}")
            out.append(f"scene: {sh.scene_id}")
            out.append(f"location: {sh.location_id}")
            out.append(f"storyboard: {_sanitise_block_val(sh.storyboard)}")
            if sh.named_anchors:
                out.append("named_anchors:")
                for k, v in sh.named_anchors.items():
                    out.append(f"  {k}: {v}")
            out.append("camera:")
            out.append(f"  size: {sh.camera_size}")
            out.append(f"  angle: {sh.camera_angle}")
            out.append(f"  movement: {sh.camera_movement}")
            out.extend(["]]", ""])

            for el in sh.elements:
                if el.kind == "transition":
                    out.extend([f"> {el.text.lstrip('> ').strip()}", ""])
                elif el.kind == "action":
                    txt = f"!{el.text}" if el.text.isupper() else el.text
                    out.extend([txt, ""])
                elif el.kind == "character_cue":
                    out.append(el.text)
                elif el.kind == "parenthetical":
                    out.append(el.text)
                elif el.kind == "dialogue":
                    out.extend([el.text, ""])

    return "\n".join(out).rstrip() + "\n"


def emit_project_yaml(bundle: CPIRBundle, strict_mode: bool = True) -> str:
    cfg = {
        "title": bundle.title,
        "author": bundle.author,
        "reference_frame": "camera",
        "strict_mode": strict_mode,
        "default_table_version": "1.0",
        "defaults": {},
    }
    return yaml.safe_dump(cfg, sort_keys=False)
