from __future__ import annotations

from pathlib import Path

import pytest

from screenplay_interpreter.ingestion.document_reader import IngestionError, ingest_document

ROOT = Path(__file__).resolve().parents[2]
NICKED_PDF = ROOT / "NICKED-refined.pdf"
SAMPLE_P0 = ROOT / "tests" / "phase0_tests" / "fixtures" / "golden" / "sample_p0.fountain"


def test_phase_b_ingest_nicked_pdf_121_pages() -> None:
    pages, rep = ingest_document(NICKED_PDF)
    assert rep.page_count == 121
    assert rep.line_count > 1000
    assert pages[0].lines[0].line_id == "L00001"


def test_phase_b_ingest_fountain_and_errors(tmp_path: Path) -> None:
    pages, rep = ingest_document(SAMPLE_P0)
    assert rep.format == "fountain"
    assert rep.line_count > 10
    bad = tmp_path / "bad.xyz"
    bad.write_text("hi", encoding="utf-8")
    with pytest.raises(IngestionError, match="E-ING-002"):
        ingest_document(bad)
