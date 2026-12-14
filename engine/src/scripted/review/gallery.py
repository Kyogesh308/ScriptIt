from __future__ import annotations

import html
from dataclasses import dataclass, field
from datetime import UTC, datetime

from scripted.storyboard.panels import StoryboardPanel


@dataclass(frozen=True)
class GalleryApproval:
    artefact_hash: str
    gate: str  # G2 | G3 | G4 | VISUAL_CONTRACT
    decision: str  # approved | rejected
    reason: str
    by: str
    at: str


@dataclass(frozen=True)
class GalleryComment:
    artefact_hash: str
    text: str
    by: str
    at: str


@dataclass
class ReviewGallery:
    approvals: list[GalleryApproval] = field(default_factory=list)
    comments: list[GalleryComment] = field(default_factory=list)

    def record_decision(self, artefact_hash: str, gate: str, decision: str, by: str, reason: str = "") -> GalleryApproval:
        rec = GalleryApproval(
            artefact_hash=artefact_hash,
            gate=gate,
            decision=decision,
            reason=reason,
            by=by,
            at=datetime.now(UTC).isoformat(),
        )
        self.approvals.append(rec)
        return rec

    def add_comment(self, artefact_hash: str, text: str, by: str) -> GalleryComment:
        c = GalleryComment(
            artefact_hash=artefact_hash,
            text=text,
            by=by,
            at=datetime.now(UTC).isoformat(),
        )
        self.comments.append(c)
        return c

    def status_for(self, gate: str, current_hash: str) -> str:
        matching_gate = [a for a in self.approvals if a.gate == gate]
        if not matching_gate:
            return "unresolved"
        latest = matching_gate[-1]
        if latest.artefact_hash != current_hash:
            return "stale"
        return latest.decision

    def export_contact_sheet_html(self, title: str, panels: list[StoryboardPanel]) -> str:
        cards = []
        for p in panels:
            proxy_tag = " [PROXY]" if p.has_proxies else ""
            qa = ", ".join(p.qa_codes) or "QA OK"
            cards.append(
                "<article style='border:1px solid #2C3038;background:#1A1C1F;padding:12px;border-radius:5px'>"
                f"<strong>{html.escape(p.shot_id)} (v{p.version}){proxy_tag}</strong>"
                f"<p>{html.escape(p.storyboard_text)}</p>"
                f"<small>QA: {html.escape(qa)} · Hash: {html.escape(p.panel_hash[:12])}</small>"
                "</article>"
            )
        return (
            "<!doctype html><html><head><meta charset='utf-8'>"
            f"<title>Storyboard Contact Sheet — {html.escape(title)}</title></head>"
            "<body style='font-family:system-ui,sans-serif;background:#121315;color:#E6E7E9;padding:24px'>"
            f"<h1>{html.escape(title)} — Storyboard Contact Sheet</h1>"
            f"<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px'>{''.join(cards)}</div>"
            "</body></html>"
        )
