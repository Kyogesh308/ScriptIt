from __future__ import annotations

import hashlib
from pathlib import Path

import docx
import pdfplumber

from screenplay_interpreter.ir.source_schema import IngestReport, LineRecord, PageUnit


class IngestionError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code


def _normalise_line(s: str) -> str:
    return s.replace("\u00a0", " ").rstrip()


def ingest_document(path: Path) -> tuple[list[PageUnit], IngestReport]:
    """Deterministic ingestion of PDF/DOCX/TXT/Fountain into PageUnit[] + LineRecord[]."""
    if not path.exists() or not path.is_file():
        raise IngestionError("E-ING-001", f"Unreadable file: {path}")

    ext = path.suffix.lower()
    if ext not in {".pdf", ".docx", ".txt", ".fountain"}:
        raise IngestionError("E-ING-002", f"Unsupported format: {ext}")

    raw_bytes = path.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    pages: list[PageUnit] = []
    line_idx = 0

    if ext == ".pdf":
        try:
            with pdfplumber.open(path) as pdf:
                for p_no, page in enumerate(pdf.pages, start=1):
                    words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
                    # Group words into visual lines by integer top coordinate (2pt bucket)
                    buckets: dict[int, list[dict[str, object]]] = {}
                    for w in words:
                        y_key = round(float(w["top"]) / 2.0) * 2
                        buckets.setdefault(y_key, []).append(w)
                    p_lines: list[LineRecord] = []
                    for l_no, y_key in enumerate(sorted(buckets.keys()), start=1):
                        row_words = sorted(buckets[y_key], key=lambda item: float(item["x0"]))
                        raw_txt = " ".join(str(w["text"]) for w in row_words)
                        norm_txt = _normalise_line(raw_txt)
                        if not norm_txt.strip():
                            continue
                        line_idx += 1
                        p_lines.append(
                            LineRecord(
                                line_id=f"L{line_idx:05d}",
                                page=p_no,
                                line_in_page=l_no,
                                raw_text=raw_txt,
                                text=norm_txt,
                                x_pt=round(float(row_words[0]["x0"])),
                                y_pt=round(float(row_words[0]["top"])),
                            )
                        )
                    pages.append(
                        PageUnit(
                            page=p_no,
                            width_pt=round(float(page.width)),
                            height_pt=round(float(page.height)),
                            lines=p_lines,
                        )
                    )
        except Exception as exc:
            msg = str(exc).lower()
            if "password" in msg or "encrypt" in msg:
                raise IngestionError("E-ING-004", f"Encrypted PDF: {path}") from exc
            raise IngestionError("E-ING-001", f"Failed to read PDF: {exc}") from exc

        if sum(len(p.lines) for p in pages) == 0:
            raise IngestionError("E-ING-003", "Scanned PDF / no text layer detected.")

    elif ext == ".docx":
        doc = docx.Document(str(path))
        p_lines = []
        for l_no, para in enumerate(doc.paragraphs, start=1):
            norm_txt = _normalise_line(para.text)
            if not norm_txt.strip():
                continue
            line_idx += 1
            p_lines.append(LineRecord(line_id=f"L{line_idx:05d}", page=1, line_in_page=l_no, raw_text=para.text, text=norm_txt))
        pages.append(PageUnit(page=1, lines=p_lines))

    else:
        text = raw_bytes.decode("utf-8")
        p_lines = []
        for l_no, raw_txt in enumerate(text.splitlines(), start=1):
            norm_txt = _normalise_line(raw_txt)
            line_idx += 1
            p_lines.append(LineRecord(line_id=f"L{line_idx:05d}", page=1, line_in_page=l_no, raw_text=raw_txt, text=norm_txt))
        pages.append(PageUnit(page=1, lines=p_lines))

    total_lines = sum(len(p.lines) for p in pages)
    if total_lines == 0 or all(not ln.text.strip() for p in pages for ln in p.lines):
        raise IngestionError("E-ING-005", "Empty after extraction.")

    return pages, IngestReport(
        source_path=path.name,
        source_sha256=sha,
        format=ext.lstrip("."),
        page_count=len(pages),
        line_count=total_lines,
    )
