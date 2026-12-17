from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from screenplay_interpreter.ir.source_schema import PageUnit

ElementKind = Literal["scene_heading", "action", "character_cue", "parenthetical", "dialogue", "transition", "page_number"]

SCENE_RE = re.compile(r"^(INT\.|EXT\.|INT/EXT\.|I/E\.)", re.IGNORECASE)
TRANS_RE = re.compile(r"^(CUT TO:|FADE IN:|FADE OUT\.|DISSOLVE TO:|SMASH CUT TO:|MATCH CUT TO:)", re.IGNORECASE)
PAGE_NUM_RE = re.compile(r"^\d{1,3}\.?$")


class ElementItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    elem_id: str
    kind: ElementKind
    text: str
    line_ids: list[str] = Field(default_factory=list)
    page: int
    confidence_per_mille: int = 1000


class SceneUnit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scene_id: str
    heading: str
    pages: list[int] = Field(default_factory=list)
    elements: list[ElementItem] = Field(default_factory=list)


def classify_pages_to_elements(pages: list[PageUnit]) -> tuple[list[ElementItem], list[str]]:
    """Deterministic layout + rule classifier (D-08) with dialogue-wrap stitching."""
    raw_items: list[ElementItem] = []
    repair_queue: list[str] = []
    idx = 0
    prev_kind: ElementKind | None = None

    for p in pages:
        for ln in p.lines:
            txt = ln.text.strip()
            if not txt:
                continue
            if PAGE_NUM_RE.match(txt) and (ln.x_pt >= 450 or ln.y_pt <= 60):
                continue  # Strip page numbers

            kind: ElementKind
            conf = 1000
            if SCENE_RE.match(txt):
                kind = "scene_heading"
            elif TRANS_RE.match(txt) or ln.x_pt >= 400:
                kind = "transition"
            elif txt.startswith("(") and txt.endswith(")") and prev_kind in {"character_cue", "dialogue"}:
                kind = "parenthetical"
            elif (190 <= ln.x_pt <= 280 or (ln.x_pt == 0 and txt.isupper() and len(txt) <= 32)) and not txt.endswith((".", "!", "?")):
                kind = "character_cue"
            elif (120 <= ln.x_pt <= 185 or (ln.x_pt == 0 and prev_kind in {"character_cue", "parenthetical", "dialogue"})) and prev_kind in {"character_cue", "parenthetical", "dialogue"}:
                kind = "dialogue"
            else:
                kind = "action"
                if ln.x_pt == 0 and txt.isupper():
                    conf = 650
                    repair_queue.append(ln.line_id)

            # Stitch wrapped dialogue lines within the same speech
            if kind == "dialogue" and raw_items and raw_items[-1].kind == "dialogue":
                raw_items[-1].text = f"{raw_items[-1].text} {txt}"
                raw_items[-1].line_ids.append(ln.line_id)
            else:
                idx += 1
                raw_items.append(ElementItem(elem_id=f"E{idx:05d}", kind=kind, text=txt, line_ids=[ln.line_id], page=p.page, confidence_per_mille=conf))
            prev_kind = kind

    return raw_items, repair_queue


def segment_scenes(elements: list[ElementItem]) -> list[SceneUnit]:
    """Segment ElementStream into SceneUnits; raises ValueError(E-STR-001) if 0 scenes."""
    scenes: list[SceneUnit] = []
    cur: SceneUnit | None = None
    for el in elements:
        if el.kind == "scene_heading":
            sc_id = f"SC{len(scenes) + 1:03d}"
            cur = SceneUnit(scene_id=sc_id, heading=el.text, pages=[el.page], elements=[])
            scenes.append(cur)
        elif cur is not None:
            if el.page not in cur.pages:
                cur.pages.append(el.page)
            cur.elements.append(el)
    if not scenes:
        raise ValueError("E-STR-001: No scene headings found.")
    return scenes
