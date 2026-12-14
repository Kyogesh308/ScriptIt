from __future__ import annotations

import hashlib
import json
import re
import zlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PDF_PATH = ROOT / "NICKED-refined.pdf"
FIX_DIR = ROOT / "tests" / "phase2_tests" / "fixtures" / "nicked"

SCENE_RE = re.compile(r"^(INT\.|EXT\.|INT/EXT\.|I/E\.)", re.IGNORECASE)
TRANS_RE = re.compile(r"^(CUT TO:|FADE IN:|FADE OUT\.|DISSOLVE TO:|SMASH CUT TO:)", re.IGNORECASE)
PAGE_NUM_RE = re.compile(r"^\d{1,3}\.?$")
CUE_RE = re.compile(r"^[A-Z][A-Z0-9 .'\-()]{1,30}$")


def extract_pdf_pages_and_lines(pdf_bytes: bytes) -> tuple[int, list[tuple[int, str]]]:
    page_count = len(re.findall(rb"/Type\s*/Page\b(?!s)", pdf_bytes))
    lines_with_page: list[tuple[int, str]] = []
    stream_idx = 0
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf_bytes, re.DOTALL):
        raw = m.group(1)
        try:
            dec = zlib.decompress(raw)
        except zlib.error:
            dec = raw
        text_bytes = dec.decode("latin-1", errors="ignore")
        if "BT" not in text_bytes:
            continue
        stream_idx += 1
        est_page = min(max(1, stream_idx), max(page_count, 1))
        for tj in re.findall(r"\(([^()]*)\)\s*Tj", text_bytes):
            s = tj.replace(r"\(", "(").replace(r"\)", ")").replace(r"\\", "\\").strip()
            if s:
                lines_with_page.append((est_page, s))
        for arr in re.findall(r"\[(.*?)\]\s*TJ", text_bytes, re.DOTALL):
            parts = re.findall(r"\(([^()]*)\)", arr)
            s = "".join(parts).replace(r"\(", "(").replace(r"\)", ")").strip()
            if s:
                lines_with_page.append((est_page, s))
    return max(page_count, 1), lines_with_page


def is_character_cue(ln: str) -> bool:
    if not CUE_RE.match(ln):
        return False
    if SCENE_RE.match(ln) or TRANS_RE.match(ln) or PAGE_NUM_RE.match(ln):
        return False
    if ln.endswith((".", "!", "?", ":", ",")):
        return False
    return True


def main() -> int:
    FIX_DIR.mkdir(parents=True, exist_ok=True)
    pdf_bytes = PDF_PATH.read_bytes()
    pdf_sha = hashlib.sha256(pdf_bytes).hexdigest()
    (FIX_DIR / "source.pdf.sha256").write_text(pdf_sha + "\n", encoding="utf-8")

    page_count, raw_lines = extract_pdf_pages_and_lines(pdf_bytes)
    fountain_out: list[str] = []
    scenes: list[dict[str, object]] = []
    dialogue_lines: list[dict[str, object]] = []
    char_counts: Counter[str] = Counter()
    paren_counts: Counter[str] = Counter()

    cur_scene = "SCENE_001"
    cue_idx = 0
    i = 0
    while i < len(raw_lines):
        pg, ln = raw_lines[i]
        if PAGE_NUM_RE.match(ln):
            i += 1
            continue
        if SCENE_RE.match(ln):
            cur_scene = f"SCENE_{len(scenes) + 1:03d}"
            scenes.append({"scene_id": cur_scene, "heading": ln.upper(), "source_page": pg})
            fountain_out.extend(["", ln.upper(), ""])
            i += 1
            continue
        if TRANS_RE.match(ln):
            fountain_out.extend(["", ln.upper(), ""])
            i += 1
            continue
        if is_character_cue(ln):
            cue_idx += 1
            cue_id = f"CUE_{cur_scene}_{cue_idx:04d}"
            speaker = ln
            fountain_out.append(speaker)
            i += 1
            paren = ""
            if i < len(raw_lines) and raw_lines[i][1].startswith("(") and raw_lines[i][1].endswith(")"):
                paren = raw_lines[i][1]
                paren_counts[paren] += 1
                fountain_out.append(paren)
                i += 1
            # Join wrapped PDF lines belonging to this single speech
            speech_parts: list[str] = []
            while i < len(raw_lines):
                _, nxt = raw_lines[i]
                if PAGE_NUM_RE.match(nxt) or SCENE_RE.match(nxt) or TRANS_RE.match(nxt) or is_character_cue(nxt):
                    break
                if nxt.startswith("(") and nxt.endswith(")"):
                    break
                speech_parts.append(nxt)
                i += 1
                # Heuristic: stop joining if line ends sentence and next looks like new action/paragraph
                if len(speech_parts) >= 4:
                    break
            speech_text = " ".join(speech_parts).strip()
            if speech_text:
                char_counts[speaker] += 1
                fountain_out.append(speech_text)
                fountain_out.append("")
                dialogue_lines.append({
                    "line_id": f"LN_{cur_scene}_{len(dialogue_lines) + 1:04d}",
                    "element_type": "dialogue",
                    "cue_id": cue_id,
                    "source_page": pg,
                    "scene_id": cur_scene,
                    "speaker": speaker,
                    "parenthetical": paren,
                    "text": speech_text,
                    "text_sha256": hashlib.sha256(speech_text.encode("utf-8")).hexdigest(),
                })
            continue
        fountain_out.append(ln)
        i += 1

    fountain_text = "\n".join(fountain_out).strip() + "\n"
    (FIX_DIR / "screenplay.fountain").write_text(fountain_text, encoding="utf-8")
    (FIX_DIR / "import_report.json").write_text(
        json.dumps(
            {
                "page_count": page_count,
                "scenes": len(scenes),
                "dialogue_lines": len(dialogue_lines),
                "lossy_note": "Pure-Python stdlib PDF stream extractor; wrapped speech lines joined per cue; page numbers/transitions/headings excluded.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (FIX_DIR / "dialogue_lines.json").write_text(json.dumps(dialogue_lines, indent=2), encoding="utf-8")
    (FIX_DIR / "characters.json").write_text(json.dumps(dict(char_counts.most_common()), indent=2), encoding="utf-8")
    char_tbl = ["# Per-Speaker Line Counts", "", "| Speaker | Dialogue Lines |", "|---|---|"]
    for spk, cnt in char_counts.most_common():
        char_tbl.append(f"| {spk} | {cnt} |")
    (FIX_DIR / "characters_line_counts.md").write_text("\n".join(char_tbl) + "\n", encoding="utf-8")
    (FIX_DIR / "scenes.json").write_text(json.dumps(scenes, indent=2), encoding="utf-8")
    (FIX_DIR / "parentheticals.json").write_text(json.dumps(dict(paren_counts.most_common()), indent=2), encoding="utf-8")
    (FIX_DIR / "MANIFEST.json").write_text(
        json.dumps(
            {
                "command": "uv run --no-sync python ../tests/phase2_tests/derive_nicked_fixtures.py",
                "source_pdf_sha256": pdf_sha,
                "fountain_sha256": hashlib.sha256(fountain_text.encode("utf-8")).hexdigest(),
                "page_count": page_count,
                "scenes": len(scenes),
                "characters": len(char_counts),
                "dialogue_lines": len(dialogue_lines),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Derived clean fixtures: pages={page_count}, scenes={len(scenes)}, chars={len(char_counts)}, lines={len(dialogue_lines)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
