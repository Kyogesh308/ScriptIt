from __future__ import annotations

from dataclasses import dataclass, field

ALLOWED_SPDX = frozenset({
    "CC0-1.0",
    "CC-BY-4.0",
    "MIT",
    "Apache-2.0",
    "BSD-3-Clause",
    "BSD-2-Clause",
    "SIL-OFL-1.1",
})

KNOWN_RESTRICTION_PRESETS: dict[str, list[str]] = {
    "mixamo": ["no_redistribution", "no_ml_training"],
    "xtts-v2": ["non_commercial"],
    "piper": ["gpl3_tool_process_only"],
}


@dataclass
class LicenceRecord:
    asset_id: str
    kind: str
    spdx: str
    author: str = ""
    source_url: str = ""
    attribution_text: str = ""
    commercial_use: str = "unknown"  # yes | no | unknown
    restrictions: list[str] = field(default_factory=list)
    status: str = "pending"  # pending | cleared | blocked


def evaluate_licence(rec: LicenceRecord) -> LicenceRecord:
    if rec.commercial_use != "yes" or rec.spdx not in ALLOWED_SPDX or "non_commercial" in rec.restrictions:
        rec.status = "blocked"
    else:
        rec.status = "cleared"
    return rec


def export_attribution(records: list[LicenceRecord]) -> str:
    lines = ["# Third-Party Asset & Font Attributions", ""]
    for r in sorted(records, key=lambda x: x.asset_id):
        if r.status == "cleared":
            attr = r.attribution_text or f"{r.asset_id} by {r.author or 'Unknown'} ({r.spdx})"
            lines.append(f"- **{r.asset_id}** [{r.spdx}]: {attr}")
    return "\n".join(lines) + "\n"
