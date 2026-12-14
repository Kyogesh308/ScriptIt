from __future__ import annotations

import html

from scripted.ir.screenplay import IRFinding, ScreenplayIR
from scripted.ir.staging import StagingIR


def render_roundtrip_markdown(screenplay_ir: ScreenplayIR, staging_ir: StagingIR) -> str:
    dlg_map = {d.id: d for d in screenplay_ir.dialogue}
    act_map = {a.id: a for a in screenplay_ir.actions}
    lines = [
        f"# Round-Trip Staging Report — {screenplay_ir.project_title}",
        "",
        f"- **Source SHA-256:** `{staging_ir.source.sha256}`",
        f"- **Shots:** {len(staging_ir.shots)}",
        "",
    ]
    for shot in staging_ir.shots:
        lines.append(f"## {shot.id} ({shot.scene_id})")
        lines.append(f"- **Location:** {shot.location_id.value or 'UNRESOLVED'} (`{shot.location_id.prov}`)")
        lines.append(f"- **Storyboard:** {shot.storyboard.value or 'UNRESOLVED'} (`{shot.storyboard.prov}`)")
        lines.append(
            f"- **Camera:** size={shot.camera.size.value or 'UNRESOLVED'}, "
            f"angle={shot.camera.angle.value or 'UNRESOLVED'}, "
            f"movement={shot.camera.movement.value or 'UNRESOLVED'}, "
            f"lens={shot.camera.lens_mm.value or 'UNRESOLVED'}mm"
        )
        if shot.placements:
            lines.append("- **Placements:**")
            for p in shot.placements:
                inh = f" (inherited from {p.inherited_from})" if p.inherited_from else ""
                lines.append(f"  - `{p.entity}` → `{p.anchor_qualified}` [`{p.prov.prov}`]{inh}")
        for aid in shot.action_ids:
            act = act_map.get(aid)
            if act:
                lines.append(f"- **Action ({aid}):** {act.text}")
        for did in shot.dialogue_ids:
            dlg = dlg_map.get(did)
            if dlg:
                deliv = f" {dlg.delivery}" if dlg.delivery else ""
                lines.append(f"- **Dialogue ({dlg.speaker}{deliv}):** {dlg.text}")
        lines.append("")
    return "\n".join(lines)


def render_roundtrip_html(screenplay_ir: ScreenplayIR, staging_ir: StagingIR, findings: list[IRFinding]) -> str:
    md_esc = html.escape(render_roundtrip_markdown(screenplay_ir, staging_ir))
    f_rows = "".join(
        f"<li><code>{html.escape(f.code)}</code> [{html.escape(f.severity)}] {html.escape(f.message)}</li>"
        for f in findings
    )
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>Round-Trip Report — {html.escape(screenplay_ir.project_title)}</title>"
        "<style>body{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;background:#121315;color:#E6E7E9;padding:0 1rem}"
        "pre{background:#1A1C1F;border:1px solid #2C3038;padding:1rem;white-space:pre-wrap;font-family:monospace}</style>"
        f"</head><body><h1>Round-Trip Report</h1><h2>Findings ({len(findings)})</h2><ul>{f_rows}</ul>"
        f"<h2>Staging IR</h2><pre>{md_esc}</pre></body></html>"
    )


def render_ambiguity_report(findings: list[IRFinding]) -> str:
    lines = ["# Ambiguity & Validation Report", ""]
    for sev, label in [("E", "Errors (Blocking)"), ("W", "Warnings"), ("I", "Informational")]:
        subset = [f for f in findings if f.severity == sev]
        lines.append(f"## {label} ({len(subset)})")
        for f in subset:
            loc = f" (line {f.span.line})" if f.span else ""
            lines.append(f"- `{f.code}`{loc}: {f.message}")
        lines.append("")
    return "\n".join(lines)


def render_defaults_report(staging_ir: StagingIR) -> str:
    lines = ["# Defaults Used Report", ""]
    if not staging_ir.defaults_used:
        lines.append("No defaults applied.")
    for d in staging_ir.defaults_used:
        lines.append(f"- `{d['shot']}.{d['field']}` ← `{d['default_id']}`")
    return "\n".join(lines) + "\n"


def render_requirements_report(staging_ir: StagingIR) -> str:
    lines = ["# Asset Requirements Report", ""]
    for req in staging_ir.asset_requirements:
        lines.append(f"- `{req.id}` ({req.kind}, licence: {req.licence_required}): {req.description}")
    return "\n".join(lines) + "\n"
