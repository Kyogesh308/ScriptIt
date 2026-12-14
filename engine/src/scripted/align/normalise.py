from __future__ import annotations

import hashlib
import re

from pydantic import BaseModel, ConfigDict, Field


class WordTiming(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str
    span_start: int
    span_end: int
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)


class PhoneTiming(BaseModel):
    model_config = ConfigDict(extra="forbid")

    arpabet: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    word_index: int = Field(ge=0)


class AlignmentResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    line_id: str
    audio_sha256: str
    transcript_sha256: str
    aligner_id: str = "mfa_en_v1"
    words: list[WordTiming] = Field(default_factory=list)
    phones: list[PhoneTiming] = Field(default_factory=list)
    cost: int = 0
    oov: list[str] = Field(default_factory=list)


def normalise_for_aligner(text: str) -> list[tuple[str, int, int]]:
    """Deterministic tokenisation keeping exact source character spans."""
    return [(m.group(0).lower(), m.start(), m.end()) for m in re.finditer(r"[A-Za-z0-9']+", text)]


def validate_alignment(alignment: AlignmentResult, expected_text: str) -> list[dict[str, str]]:
    """Check transcript hash (E-ALN-001), alignment cost (W-ALN-002), and monotonic timings."""
    findings: list[dict[str, str]] = []
    expected_hash = hashlib.sha256(expected_text.encode("utf-8")).hexdigest()
    if alignment.transcript_sha256 != expected_hash:
        findings.append({"code": "E-ALN-001", "severity": "E", "message": "Alignment transcript hash differs from line text hash."})
    if alignment.cost > 500:
        findings.append({"code": "W-ALN-002", "severity": "W", "message": "Alignment score below threshold."})
    for p in alignment.phones:
        if p.end_ms < p.start_ms:
            findings.append({"code": "E-ALN-001", "severity": "E", "message": "Non-monotonic phone timing."})
            break
    return findings
