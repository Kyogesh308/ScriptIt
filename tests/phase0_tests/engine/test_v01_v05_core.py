from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given, strategies as st

from scripted.cli import _compile_text
from scripted.compile.project_config import ProjectConfig
from scripted.compile.screenplay_ir import build_screenplay_ir
from scripted.compile.staging import compile_staging_ir
from scripted.graph.hashing import canonical_json
from scripted.ir.provenance import Prov
from scripted.syntax.fountain import tokenize_fountain
from scripted.validate.engine import validate_ir

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SAMPLE_P0 = FIXTURES / "golden" / "sample_p0.fountain"
REAL_SCENE = FIXTURES / "golden" / "real_scene_01.fountain"


# ---------------- V-01 Lossless parsing ----------------

@pytest.mark.p0("V-01")
def test_P0_V01_01_golden_corpus_lossless() -> None:
    """Protects: V-01, D-015."""
    for path in (SAMPLE_P0, REAL_SCENE):
        src = path.read_text(encoding="utf-8")
        tokens, _ = tokenize_fountain(src, path.name)
        assert "".join(t.raw for t in tokens) == src


@pytest.mark.p0("V-01")
@given(st.text(max_size=300))
def test_P0_V01_02_hypothesis_lossless_roundtrip(src: str) -> None:
    """Protects: V-01."""
    tokens, _ = tokenize_fountain(src, "gen.fountain")
    assert "".join(t.raw for t in tokens) == src


@pytest.mark.p0("V-01")
def test_P0_V01_03_crlf_lf_no_newline_utf8_multibyte() -> None:
    """Protects: V-01."""
    variants = [
        "INT. ROOM - DAY\r\n\r\nARJUN\r\nHello.\r\n",
        "INT. ROOM - DAY\n\nARJUN\nNo trailing newline",
        "INT. ROOM - NIGHT\n\nARJUN\nनमस्ते — smart “quotes” 🎬\n",
    ]
    for v in variants:
        tokens, _ = tokenize_fountain(v, "var.fountain")
        assert "".join(t.raw for t in tokens) == v


@pytest.mark.p0("V-01")
def test_P0_V01_04_token_spans_match_source_bytes() -> None:
    """Protects: V-01, REQ-CC-06."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    raw_bytes = src.encode("utf-8")
    tokens, _ = tokenize_fountain(src, "sample_p0.fountain")
    for tok in tokens:
        sliced = raw_bytes[tok.span.start_byte : tok.span.end_byte].decode("utf-8")
        assert sliced == tok.raw
        assert tok.span.line >= 1
        assert tok.span.col >= 1


# ---------------- V-02 Dialogue fidelity ----------------

@pytest.mark.p0("V-02")
def test_P0_V02_01_dialogue_byte_equals_source_span() -> None:
    """Protects: V-02, D-008."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    res = _compile_text(src)
    assert not any(f.code == "E-DLG-002" for f in res["findings"])
    assert len(res["screenplay_ir"].dialogue) == 2


@pytest.mark.p0("V-02")
def test_P0_V02_02_mutated_dialogue_triggers_E_DLG_002() -> None:
    """Protects: V-02."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    sp_ir = build_screenplay_ir(src)
    st_ir = compile_staging_ir(sp_ir)
    # Control: untouched passes
    assert not any(f.code == "E-DLG-002" for f in validate_ir(src.encode("utf-8"), sp_ir, st_ir))
    # Mutate 1 byte
    sp_ir.dialogue[0].text = sp_ir.dialogue[0].text + "!"
    findings = validate_ir(src.encode("utf-8"), sp_ir, st_ir)
    assert any(f.code == "E-DLG-002" for f in findings)


@pytest.mark.p0("V-02")
def test_P0_V02_03_unusual_characters_preserved() -> None:
    """Protects: V-02."""
    line = "Smart “quotes”, नमस्ते, emoji 🎥, trailing   "
    src = f"INT. ROOM - DAY\n\nARJUN\n{line}\n"
    sp_ir = build_screenplay_ir(src)
    assert sp_ir.dialogue[0].text == line


@pytest.mark.p0("V-02")
def test_P0_V02_04_parenthetical_stored_verbatim_as_delivery() -> None:
    """Protects: V-02, R-4."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    sp_ir = build_screenplay_ir(src)
    assert sp_ir.dialogue[0].delivery == "(angrily)"
    assert sp_ir.dialogue[1].delivery == "(nervously)"


# ---------------- V-03 No silent omission ----------------

@pytest.mark.p0("V-03")
def test_P0_V03_01_all_elements_accounted_for() -> None:
    """Protects: V-03."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    sp_ir = build_screenplay_ir(src)
    assert len(sp_ir.scenes) == 1
    assert len(sp_ir.shots) == 3
    assert len(sp_ir.actions) == 1
    assert len(sp_ir.dialogue) == 2


@pytest.mark.p0("V-03")
def test_P0_V03_02_pre_shot_elements_reported_unassigned() -> None:
    """Protects: V-03."""
    src = "INT. ROOM - DAY\n\nUnassigned action.\n\n[[@shot SHOT_001\nscene: SC001\nstoryboard: Test\n]]\n"
    res = _compile_text(src)
    assert len(res["screenplay_ir"].unassigned_elements) == 1
    assert any(f.code == "W-UNA-001" for f in res["findings"])


@pytest.mark.p0("V-03")
def test_P0_V03_03_unknown_block_kind_reported() -> None:
    """Protects: V-03."""
    src = "[[@bogus X\nfoo: bar\n]]\n"
    res = _compile_text(src)
    assert any(f.code == "E-SYN-004" for f in res["findings"])


# ---------------- V-04 Level A determinism ----------------

@pytest.mark.p0("V-04")
def test_P0_V04_01_repeat_runs_byte_identical() -> None:
    """Protects: V-04, P-16."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    hashes = {_compile_text(src)["staging_ir_hash"] for _ in range(20)}
    assert len(hashes) == 1


@pytest.mark.p0("V-04")
def test_P0_V04_02_clean_subprocess_identical() -> None:
    """Protects: V-04."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    expected = _compile_text(src)["staging_ir_hash"]
    code = (
        "from pathlib import Path; from scripted.cli import _compile_text; "
        f"print(_compile_text(Path(r'{SAMPLE_P0}').read_text(encoding='utf-8'))['staging_ir_hash'])"
    )
    out = subprocess.check_output([sys.executable, "-c", code], text=True).strip()
    assert out == expected


@pytest.mark.p0("V-04")
def test_P0_V04_03_shuffled_dict_order_canonical() -> None:
    """Protects: V-04, TD-07."""
    a = canonical_json({"z": 1, "a": {"d": 4, "c": 3}})
    b = canonical_json({"a": {"c": 3, "d": 4}, "z": 1})
    assert a == b


@pytest.mark.p0("V-04")
def test_P0_V04_04_different_cwd_identical(tmp_path: Path) -> None:
    """Protects: V-04."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    expected = _compile_text(src)["staging_ir_hash"]
    code = (
        "from pathlib import Path; from scripted.cli import _compile_text; "
        f"print(_compile_text(Path(r'{SAMPLE_P0}').read_text(encoding='utf-8'))['staging_ir_hash'])"
    )
    out = subprocess.check_output([sys.executable, "-c", code], cwd=str(tmp_path), text=True).strip()
    assert out == expected


@pytest.mark.p0("V-04")
def test_P0_V04_05_different_tz_lang_identical() -> None:
    """Protects: V-04."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    expected = _compile_text(src)["staging_ir_hash"]
    env = dict(os.environ, TZ="America/New_York", LANG="C.UTF-8")
    code = (
        "from pathlib import Path; from scripted.cli import _compile_text; "
        f"print(_compile_text(Path(r'{SAMPLE_P0}').read_text(encoding='utf-8'))['staging_ir_hash'])"
    )
    out = subprocess.check_output([sys.executable, "-c", code], env=env, text=True).strip()
    assert out == expected


@pytest.mark.p0("V-04")
def test_P0_V04_06_no_floats_in_ir() -> None:
    """Protects: V-04, TD-06."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    st_ir = _compile_text(src)["staging_ir"].model_dump(mode="json")

    def walk(obj: object) -> None:
        assert not isinstance(obj, float)
        if isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(st_ir)


# ---------------- V-05 Provenance completeness ----------------

@pytest.mark.p0("V-05")
def test_P0_V05_01_semantic_fields_are_prov() -> None:
    """Protects: V-05."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    sp_ir = _compile_text(src)["screenplay_ir"]
    assert isinstance(sp_ir.shots[0].storyboard, Prov)
    assert sp_ir.shots[0].storyboard.prov == "DIRECTOR"
    assert sp_ir.shots[0].storyboard.src is not None


@pytest.mark.p0("V-05")
def test_P0_V05_02_derived_and_default_cite_rules() -> None:
    """Protects: V-05."""
    src = SAMPLE_P0.read_text(encoding="utf-8")
    st_ir = _compile_text(src)["staging_ir"]
    shot2 = next(s for s in st_ir.shots if s.id == "SHOT_002")
    derived = [p for p in shot2.placements if p.prov.prov == "DERIVED"]
    assert derived and derived[0].prov.rule == "INHERIT-PLACEMENT"


@pytest.mark.p0("V-05")
def test_P0_V05_03_default_cites_default_id_and_version() -> None:
    """Protects: V-05."""
    cfg = ProjectConfig(strict_mode=False, default_table_version="2", defaults={"camera.size": "wide", "camera.angle": "eye_level"})
    sp = build_screenplay_ir("[[@shot SHOT_001\nscene: SC001\nstoryboard: S\n]]\n", config=cfg)
    assert sp.shots[0].camera.size.prov == "DEFAULT"
    assert sp.shots[0].camera.size.default_id == "camera.size"
    assert sp.shots[0].camera.size.default_table_version == "2"
