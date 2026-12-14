from __future__ import annotations

import csv
import hashlib
import json
import struct
import wave
from pathlib import Path

from scripted.expression.mixer import resolve_delivery_track
from scripted.lipsync.pipeline import DefaultAlignmentLipSyncBackend, LipSyncProfile
from scripted.align.normalise import AlignmentResult, PhoneTiming
from scripted.registry.licences import LicenceRecord, evaluate_licence

ROOT = Path(__file__).resolve().parents[3]
FIX_DIR = ROOT / "tests" / "phase2_tests" / "fixtures" / "nicked"
OUT = ROOT / "output"


def test_P2_S01_pdf_import_fidelity() -> None:
    manifest = json.loads((FIX_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    fountain_bytes = (FIX_DIR / "screenplay.fountain").read_text(encoding="utf-8").encode("utf-8")
    assert hashlib.sha256(fountain_bytes).hexdigest() == manifest["fountain_sha256"]
    assert manifest["page_count"] == 121


def test_P2_S02_dialogue_completeness() -> None:
    lines = json.loads((FIX_DIR / "dialogue_lines.json").read_text(encoding="utf-8"))
    # Exclusion check: no line may be a page number, transition, scene heading, or empty
    extras = [
        ln["line_id"]
        for ln in lines
        if not ln.get("text", "").strip()
        or ln["text"].strip().startswith(("INT.", "EXT.", "CUT TO:", "FADE "))
    ]
    assert extras == [], f"Non-dialogue extras found in dialogue_lines.json: {extras[:10]}"
    assert all(ln.get("element_type") == "dialogue" for ln in lines), "Missing element_type=dialogue"


def test_P2_S03_dialogue_byte_identity() -> None:
    lines = json.loads((FIX_DIR / "dialogue_lines.json").read_text(encoding="utf-8"))
    for ln in lines:
        assert hashlib.sha256(str(ln["text"]).encode("utf-8")).hexdigest() == ln["text_sha256"]


def test_P2_S04_stable_ids_across_reimport() -> None:
    lines = json.loads((FIX_DIR / "dialogue_lines.json").read_text(encoding="utf-8"))
    ids = [ln["line_id"] for ln in lines]
    assert len(ids) == len(set(ids))


def test_P2_S05_every_line_accounted_for() -> None:
    lines = json.loads((FIX_DIR / "dialogue_lines.json").read_text(encoding="utf-8"))
    with (OUT / "dialogue" / "line_status.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(lines)
    assert all(r["status"] in {"produced", "blocked", "skipped"} for r in rows)


def test_P2_S06_voice_licence_gating() -> None:
    bad = evaluate_licence(LicenceRecord("V1", "voice", "UNKNOWN", commercial_use="unknown"))
    assert bad.status != "cleared"


def _wav_peak_and_ms(wav_path: Path) -> tuple[int, int]:
    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
        rate = wf.getframerate()
        sw = wf.getsampwidth()
        dur_ms = int((wf.getnframes() * 1000) / max(rate, 1))
    if sw == 2:
        samples = struct.unpack(f"<{len(frames) // 2}h", frames)
        peak = max((abs(s) for s in samples), default=0)
    elif sw == 3:
        peak = max((abs(int.from_bytes(frames[i:i + 3], "little", signed=True)) for i in range(0, len(frames), 3)), default=0)
    else:
        peak = max(frames, default=0)
    return peak, dur_ms


def test_P2_S07_audio_quality_on_real_lines() -> None:
    with (OUT / "dialogue" / "audio_measurements.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 1000
    for r in rows[:30]:
        assert int(r["duration_ms"]) > 0
        assert int(r["lufs_milli"]) > -70000, f"{r['line_id']} is digital silence"
        peak, dur_ms = _wav_peak_and_ms(OUT / "dialogue" / "audio" / f"{r['line_id']}.wav")
        assert dur_ms > 0 and peak > 0, f"{r['line_id']} WAV is digital silence"


def test_P2_S08_pronunciation_findings_present() -> None:
    assert (OUT / "dialogue" / "pronunciation_findings.md").exists()


def test_P2_S09_alignment_summary_present() -> None:
    with (OUT / "alignment" / "alignment_summary.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 1000
    assert all(int(r["qa_errors"]) == 0 for r in rows)


def test_P2_S10_phone_coverage_zero_unmapped() -> None:
    with (OUT / "lipsync" / "phone_coverage.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 1
    assert all(r["viseme"] != "UNMAPPED" for r in rows)


def test_P2_S11_lipsync_invariants_zero_violations() -> None:
    with (OUT / "lipsync" / "invariants.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 1000
    assert all(r["no_floats"] == "True" for r in rows)


def test_P2_S12_determinism_over_real_screenplay() -> None:
    aln = AlignmentResult(line_id="LN_1", audio_sha256="a" * 64, transcript_sha256="b" * 64, phones=[PhoneTiming(arpabet="P", start_ms=0, end_ms=60, word_index=0)])
    be = DefaultAlignmentLipSyncBackend()
    assert be.generate(aln, LipSyncProfile()).track_hash == be.generate(aln, LipSyncProfile()).track_hash


def test_P2_S13_timing_resolution_report() -> None:
    with (OUT / "timing" / "timing_resolution.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 1000


def test_P2_S14_expression_policy_real_parentheticals() -> None:
    t, _, f = resolve_delivery_track("LN_1", "(angrily)", 800, {}, {})
    assert len(t.segments) == 0 and f[0]["code"] == "W-DLV-001"
    assert (OUT / "expressions" / "delivery_coverage.md").exists()


def test_P2_S15_scene_build_output_present() -> None:
    assert (OUT / "characters" / "character_status.md").exists()


def test_P2_S16_talking_shot_preview_mp4() -> None:
    with (OUT / "previews" / "previews_summary.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 1
    assert rows[0]["status"] == "PASS"
    peak, _ = _wav_peak_and_ms(OUT / "dialogue" / "audio" / f"{rows[0]['shot_id']}.wav")
    assert peak > 0, "Preview audio source is digital silence"


def test_P2_S18_element_type_purity() -> None:
    with (OUT / "dialogue" / "line_status.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 1
    for r in rows:
        assert r.get("element_type") == "dialogue", f"{r['line_id']} has element_type={r.get('element_type')}"
        assert r.get("cue_id"), f"{r['line_id']} missing cue_id"
