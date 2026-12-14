from __future__ import annotations

import ast
import hashlib
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

from scripted.align.normalise import AlignmentResult, PhoneTiming, normalise_for_aligner, validate_alignment
from scripted.audio_qa.measure import AudioMetrics, check_audio_qa
from scripted.cli import _compile_text
from scripted.command_api.schemas import validate_command_args
from scripted.dialogue.lines import extract_dialogue_lines
from scripted.expression.mixer import DeliveryRule, resolve_delivery_track
from scripted.lipsync.pipeline import DefaultAlignmentLipSyncBackend, LipSyncProfile
from scripted.rig.channels import ARPABET_TO_VISEME, RigContractSpec, VISEME_CHANNELS
from scripted.timing.resolve import ms_to_frame, resolve_shot_timing
from scripted.voice.profiles import apply_pronunciation_overrides, freeze_audio_asset

ROOT = Path(__file__).resolve().parents[3]
SAMPLE_P0 = ROOT / "tests" / "phase0_tests" / "fixtures" / "golden" / "sample_p0.fountain"


def test_P2_V01_01_dialogue_fidelity_sha256() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    lines = extract_dialogue_lines(res["staging_ir"])
    for ln in lines:
        assert ln.text_sha256 == hashlib.sha256(ln.text.encode("utf-8")).hexdigest()


def test_P2_V02_01_lipsync_level_a_deterministic() -> None:
    aln = AlignmentResult(
        line_id="LN_1",
        audio_sha256="a" * 64,
        transcript_sha256="b" * 64,
        phones=[PhoneTiming(arpabet="P", start_ms=0, end_ms=80, word_index=0), PhoneTiming(arpabet="AA1", start_ms=80, end_ms=200, word_index=0)],
    )
    be = DefaultAlignmentLipSyncBackend()
    prof = LipSyncProfile()
    t1 = be.generate(aln, prof)
    t2 = be.generate(aln, prof)
    assert t1.track_hash == t2.track_hash


@given(st.integers(min_value=0, max_value=600_000))
@settings(max_examples=100)
def test_P2_V03_01_ms_to_frame_integer_rule(ms: int) -> None:
    f = ms_to_frame(ms, 24, 1)
    assert isinstance(f, int) and f >= 0


def test_P2_V04_01_viseme_contract_16_states() -> None:
    spec = RigContractSpec()
    assert len(spec.viseme_channels) == 15
    assert "VIS_SIL" in VISEME_CHANNELS


def test_P2_V05_01_arpabet_coverage() -> None:
    for ph in ("P", "B", "M", "F", "V", "TH", "T", "K", "S", "N", "R", "AA", "EH", "IH", "AO", "UW"):
        assert ph in ARPABET_TO_VISEME


def test_P2_V07_01_silence_handling() -> None:
    aln = AlignmentResult(
        line_id="LN_1",
        audio_sha256="a" * 64,
        transcript_sha256="b" * 64,
        phones=[PhoneTiming(arpabet="P", start_ms=200, end_ms=280, word_index=0)],
    )
    t = DefaultAlignmentLipSyncBackend().generate(aln, LipSyncProfile(silence_threshold_ms=120))
    assert t.segments[0].viseme == "VIS_SIL" and t.segments[0].weight_ppm == 0


def test_P2_V09_01_bilabial_closure_and_ff_min_weight() -> None:
    aln = AlignmentResult(
        line_id="LN_1",
        audio_sha256="a" * 64,
        transcript_sha256="b" * 64,
        phones=[
            PhoneTiming(arpabet="P", start_ms=0, end_ms=80, word_index=0),
            PhoneTiming(arpabet="F", start_ms=80, end_ms=160, word_index=0),
        ],
    )
    t = DefaultAlignmentLipSyncBackend().generate(aln, LipSyncProfile())
    assert t.segments[0].viseme == "VIS_PP" and t.segments[0].weight_ppm == 1_000_000
    assert t.segments[1].viseme == "VIS_FF" and t.segments[1].weight_ppm >= 650_000


def test_P2_V11_01_alignment_checks() -> None:
    tokens = normalise_for_aligner("Hello, Arjun!")
    assert tokens[0][0] == "hello" and tokens[1][0] == "arjun"
    aln = AlignmentResult(line_id="LN_1", audio_sha256="a" * 64, transcript_sha256="wrong", cost=600)
    codes = {f["code"] for f in validate_alignment(aln, "Hello, Arjun!")}
    assert "E-ALN-001" in codes and "W-ALN-002" in codes


def test_P2_V12_01_audio_qa_checks() -> None:
    bad = AudioMetrics(sample_rate=44100, bit_depth=16, channels=2, duration_ms=1000, integrated_lufs_milli=-30000, true_peak_milli_db=0, noise_floor_milli_db=-40000, clipping_count=2)
    codes = {f["code"] for f in check_audio_qa(bad, alignment_cost=600)}
    assert {"E-AUD-002", "E-AUD-003", "E-AUD-004", "W-AUD-005", "W-AUD-006"} <= codes


def test_P2_V13_01_level_c_freeze_content_addressed() -> None:
    a1 = freeze_audio_asset("LN_1", "V1", "tts", "assets/voices/ln1.wav", b"RIFFDATA", 1000)
    a2 = freeze_audio_asset("LN_1", "V1", "tts", "assets/voices/ln1.wav", b"RIFFDATA", 1000)
    assert a1.sha256 == a2.sha256 and a1.frozen is True


def test_P2_V15_01_pronunciation_override() -> None:
    assert apply_pronunciation_overrides("Arjun is here", {"Arjun": "AA1 R JH UH0 N"}) == "AA1 R JH UH0 N is here"


def test_P2_V16_01_expression_policy_and_unmapped() -> None:
    vocab = {"angry": {"brow_down_ppm": 700_000}}
    dmap = {"(angrily)": DeliveryRule(emotion="angry", weight_ppm=800_000)}
    t_ok, _, f_ok = resolve_delivery_track("LN_1", "(angrily)", 1000, vocab, dmap)
    assert len(t_ok.segments) == 1 and f_ok == []
    t_un, _, f_un = resolve_delivery_track("LN_2", "(softly)", 1000, vocab, dmap)
    assert len(t_un.segments) == 0 and f_un[0]["code"] == "W-DLV-001"


def test_P2_V18_01_timing_rules() -> None:
    derived = resolve_shot_timing("S1", [1000], [500])
    assert derived.provenance == "DERIVE-SHOT-DUR" and derived.duration_ms == 1500 and derived.errors == []
    too_short = resolve_shot_timing("S1", [1000], [500], declared_duration_ms=1000, has_overlapping_speech=True)
    assert any("E-TIM-001" in e for e in too_short.errors)
    assert any("E-TIM-003" in e for e in too_short.errors)


def test_P2_V20_01_command_api_v2_schemas() -> None:
    assert validate_command_args("audio.attach", {"shot_id": "S1", "line_id": "LN_1", "audio_asset_id": "AUD_1", "start_ms": 0})
    assert validate_command_args("face.apply_viseme_track", {"entity_id": "NICK", "track_hash": "h"})
    assert validate_command_args("face.apply_expression_track", {"entity_id": "NICK", "track_hash": "h"})
    assert validate_command_args("face.set_rest", {"entity_id": "NICK"})
    assert validate_command_args("rig.verify", {"entity_id": "NICK", "rig_version": "hero_rig_v1"})


def test_P2_V24_01_no_llm_or_network_in_phase2_modules() -> None:
    forbidden = {"requests", "httpx", "urllib", "openai", "anthropic", "google"}
    src_root = ROOT / "engine" / "src" / "scripted"
    for sub in ("dialogue", "voice", "audio_qa", "align", "lipsync", "expression", "timing", "rig"):
        for py in (src_root / sub).glob("*.py"):
            tree = ast.parse(py.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert alias.name.split(".")[0] not in forbidden
                elif isinstance(node, ast.ImportFrom) and node.module:
                    assert node.module.split(".")[0] not in forbidden
