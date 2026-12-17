from __future__ import annotations

from pathlib import Path

import pytest

from screenplay_interpreter.ingestion.document_reader import ingest_document
from screenplay_interpreter.ir.source_schema import LineRecord, PageUnit
from screenplay_interpreter.structure.layout_classifier import classify_pages_to_elements, segment_scenes

ROOT = Path(__file__).resolve().parents[2]
NICKED_PDF = ROOT / "NICKED-refined.pdf"


def test_phase_c_structure_nicked_pdf() -> None:
    pages, _ = ingest_document(NICKED_PDF)
    elems, _ = classify_pages_to_elements(pages[:5])
    scenes = segment_scenes(elems)
    assert len(scenes) >= 3
    assert any(e.kind == "dialogue" for s in scenes for e in s.elements)


def test_phase_c_zero_scenes_raises_e_str_001() -> None:
    p = [PageUnit(page=1, lines=[LineRecord(line_id="L00001", page=1, line_in_page=1, raw_text="Just action.", text="Just action.")])]
    elems, _ = classify_pages_to_elements(p)
    with pytest.raises(ValueError, match="E-STR-001"):
        segment_scenes(elems)
