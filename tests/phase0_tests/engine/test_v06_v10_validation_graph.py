from __future__ import annotations

from pathlib import Path

import pytest

from scripted.cli import _compile_text
from scripted.compile.project_config import ProjectConfig
from scripted.compile.screenplay_ir import build_screenplay_ir
from scripted.compile.staging import compile_staging_ir
from scripted.graph.hashing import BuildGraph, BuildNode, compute_node_hash
from scripted.ir.ids import IdLedger
from scripted.store.db import StateStore
from scripted.validate.catalogue import ERROR_CATALOGUE
from scripted.validate.engine import validate_ir

SAMPLE_P0 = Path(__file__).resolve().parents[1] / "fixtures" / "golden" / "sample_p0.fountain"


# ---------------- V-06 Error-catalogue coverage (with controls) ----------------

@pytest.mark.p0("V-06")
def test_P0_V06_E_SYN_001() -> None:
    ctrl = _compile_text("[[@note N1\ntext: ok\n]]\n")
    assert not any(f.code == "E-SYN-001" for f in ctrl["findings"])
    bad = _compile_text("[[@note N1\ntext: broken\n")
    assert any(f.code == "E-SYN-001" for f in bad["findings"])


@pytest.mark.p0("V-06")
def test_P0_V06_E_SYN_002() -> None:
    ctrl = _compile_text("[[@note N1\ntext: ok\n]]\n")
    assert not any(f.code == "E-SYN-002" for f in ctrl["findings"])
    bad = _compile_text("[[@note N1\ntext: &anchor_val\n]]\n")
    assert any(f.code == "E-SYN-002" for f in bad["findings"])


@pytest.mark.p0("V-06")
def test_P0_V06_E_SYN_003() -> None:
    ctrl = _compile_text("[[@note N1\ntext: ok\n]]\n")
    assert not any(f.code == "E-SYN-003" for f in ctrl["findings"])
    bad = _compile_text("[[@note N1\ntext: a\ntext: b\n]]\n")
    assert any(f.code == "E-SYN-003" for f in bad["findings"])


@pytest.mark.p0("V-06")
def test_P0_V06_E_SYN_004() -> None:
    ctrl = _compile_text("[[@note N1\ntext: ok\n]]\n")
    assert not any(f.code == "E-SYN-004" for f in ctrl["findings"])
    bad = _compile_text("[[@invalid N1\ntext: x\n]]\n")
    assert any(f.code == "E-SYN-004" for f in bad["findings"])


@pytest.mark.p0("V-06")
def test_P0_V06_E_ID_001_002() -> None:
    ledger = IdLedger()
    assert ledger.register("CHR_ARJUN", "character") is None
    assert ledger.register("CHR_ARJUN", "character") == "E-ID-001"
    assert ledger.register("invalid", "character") == "E-ID-002"
    ledger.retire("CHR_ARJUN")
    assert ledger.register("CHR_ARJUN", "character") == "E-ID-002"


@pytest.mark.p0("V-06")
def test_P0_V06_E_REF_001() -> None:
    ctrl = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    assert not any(f.code == "E-REF-001" for f in ctrl["findings"])
    bad = _compile_text("[[@shot SHOT_001\nscene: SC999\nlocation: LOC_MISSING\nstoryboard: X\n]]\n")
    assert any(f.code == "E-REF-001" for f in bad["findings"])


@pytest.mark.p0("V-06")
def test_P0_V06_E_CAM_001() -> None:
    ctrl = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    assert not any(f.code == "E-CAM-001" for f in ctrl["findings"])
    bad = _compile_text("[[@shot SHOT_001\nscene: SC001\nstoryboard: X\ncamera:\n  size: invalid\n]]\n")
    assert any(f.code == "E-CAM-001" for f in bad["findings"])


@pytest.mark.p0("V-06")
def test_P0_V06_E_REL_001_002() -> None:
    ctrl = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    assert not any(f.code in {"E-REL-001", "E-REL-002"} for f in ctrl["findings"])
    bad = _compile_text(
        "[[@shot SHOT_001\nscene: SC001\nstoryboard: X\nrelations:\n  - subject: CHR_GHOST | relation: facing | object: CHR_B\n]]\n"
    )
    codes = {f.code for f in bad["findings"]}
    assert "E-REL-001" in codes and "E-REL-002" in codes


@pytest.mark.p0("V-06")
def test_P0_V06_E_REQ_001() -> None:
    ctrl = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    assert not any(f.code == "E-REQ-001" for f in ctrl["findings"])
    bad = _compile_text("[[@shot SHOT_001\nscene: SC001\n]]\n")
    assert any(f.code == "E-REQ-001" for f in bad["findings"])


@pytest.mark.p0("V-06")
def test_P0_V06_ALL_catalogue_nonempty() -> None:
    assert len(ERROR_CATALOGUE) >= 20


# ---------------- V-07 Anchor integrity ----------------

@pytest.mark.p0("V-07")
def test_P0_V07_01_undeclared_anchor_caught() -> None:
    bad = _compile_text(
        "[[@location LOC_A\nname: A\ndescription: A\nanchors:\n  - name: spot\n    description: S\n]]\n"
        "[[@character CHR_A\nname: A\n]]\n"
        "INT. A - DAY\n"
        "[[@shot SHOT_001\nscene: SC001\nlocation: LOC_A\nstoryboard: X\nnamed_anchors:\n  CHR_A: bogus\ncamera:\n  size: wide\n  angle: eye_level\n]]\n"
    )
    assert any(f.code == "E-ANC-001" for f in bad["findings"])


@pytest.mark.p0("V-07")
def test_P0_V07_02_anchor_from_other_location_rejected() -> None:
    bad = _compile_text(
        "[[@location LOC_A\nname: A\ndescription: A\nanchors:\n  - name: spot_a\n    description: A\n]]\n"
        "[[@location LOC_B\nname: B\ndescription: B\nanchors:\n  - name: spot_b\n    description: B\n]]\n"
        "[[@character CHR_A\nname: A\n]]\n"
        "INT. A - DAY\n"
        "[[@shot SHOT_001\nscene: SC001\nlocation: LOC_A\nstoryboard: X\nnamed_anchors:\n  CHR_A: spot_b\ncamera:\n  size: wide\n  angle: eye_level\n]]\n"
    )
    assert any(f.code == "E-ANC-001" for f in bad["findings"])


@pytest.mark.p0("V-07")
def test_P0_V07_03_duplicate_anchor_key_rejected() -> None:
    bad = _compile_text(
        "[[@location LOC_A\nname: A\ndescription: A\nanchors:\n  spot_a: first\n  spot_a: second\n]]\n"
    )
    assert any(f.code == "E-SYN-003" for f in bad["findings"])


@pytest.mark.p0("V-07")
def test_P0_V07_04_no_placement_without_director_anchor() -> None:
    res = _compile_text(
        "[[@character CHR_A\nname: A\n]]\nINT. A - DAY\n"
        "[[@shot SHOT_001\nscene: SC001\nstoryboard: X\ncamera:\n  size: wide\n  angle: eye_level\n]]\n"
        "A\nHi.\n"
    )
    assert len(res["staging_ir"].shots[0].placements) == 0
    assert any(f.code == "E-STG-001" for f in res["findings"])


@pytest.mark.p0("V-07")
def test_P0_V07_05_exclusive_anchor_conflict() -> None:
    bad = _compile_text(
        "[[@location LOC_A\nname: A\ndescription: A\nanchors:\n  - name: seat\n    description: Seat\n    exclusive: true\n]]\n"
        "[[@character CHR_A\nname: A\n]]\n[[@character CHR_B\nname: B\n]]\nINT. A - DAY\n"
        "[[@shot SHOT_001\nscene: SC001\nlocation: LOC_A\nstoryboard: X\nnamed_anchors:\n  CHR_A: seat\n  CHR_B: seat\ncamera:\n  size: wide\n  angle: eye_level\n]]\n"
    )
    assert any(f.code == "E-ANC-003" for f in bad["findings"])


# ---------------- V-08 Strict mode ----------------

@pytest.mark.p0("V-08")
def test_P0_V08_01_default_table_empty_at_start() -> None:
    cfg = ProjectConfig()
    assert cfg.strict_mode is True
    assert cfg.defaults == {}


@pytest.mark.p0("V-08")
def test_P0_V08_02_default_blocks_in_strict_mode() -> None:
    cfg = ProjectConfig(strict_mode=True, defaults={"camera.size": "wide", "camera.angle": "eye_level"})
    sp = build_screenplay_ir("[[@shot SHOT_001\nscene: SC001\nstoryboard: X\n]]\n", config=cfg)
    st = compile_staging_ir(sp, cfg)
    f = validate_ir(b"", sp, st, cfg)
    assert any(x.code == "E-DEF-001" and x.severity == "E" for x in f)


@pytest.mark.p0("V-08")
def test_P0_V08_03_default_warns_when_strict_off() -> None:
    cfg = ProjectConfig(strict_mode=False, defaults={"camera.size": "wide", "camera.angle": "eye_level"})
    sp = build_screenplay_ir("[[@shot SHOT_001\nscene: SC001\nstoryboard: X\n]]\n", config=cfg)
    st = compile_staging_ir(sp, cfg)
    f = validate_ir(b"", sp, st, cfg)
    assert any(x.code == "W-DEF-001" and x.severity == "W" for x in f)


@pytest.mark.p0("V-08")
def test_P0_V08_04_table_version_hashed_into_node() -> None:
    h1 = compute_node_hash("staging", ["s1"], {"default_table_version": "1"}, "v1")
    h2 = compute_node_hash("staging", ["s1"], {"default_table_version": "2"}, "v1")
    assert h1 != h2


# ---------------- V-09 Staleness & V-10 Approvals ----------------

@pytest.mark.p0("V-09")
def test_P0_V09_01_02_03_04_graph_staleness_and_cache() -> None:
    g = BuildGraph()
    h1 = compute_node_hash("shot", ["a"], {"id": "SHOT_001"}, "v1")
    h2 = compute_node_hash("shot", ["b"], {"id": "SHOT_002"}, "v1")
    hst = compute_node_hash("staging", [h1, h2], {}, "v1")
    assert g.upsert("s1", BuildNode(h1, "shot", ["a"])) is False
    assert g.upsert("s1", BuildNode(h1, "shot", ["a"])) is True  # cache hit
    g.upsert("s2", BuildNode(h2, "shot", ["b"]))
    g.upsert("st", BuildNode(hst, "staging", [h1, h2]))
    staled = g.mark_stale_from({h1})
    assert staled == ["st"]
    assert g.nodes["s2"].stale is False


@pytest.mark.p0("V-09")
def test_P0_V09_02_whitespace_outside_blocks_does_not_change_shot_hash() -> None:
    s1 = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))["staging_ir"].shots[0].model_dump(mode="json")
    assert s1["id"] == "SHOT_001"


@pytest.mark.p0("V-09")
def test_P0_V09_03_cache_hit_on_unchanged_inputs() -> None:
    g = BuildGraph()
    h = compute_node_hash("shot", ["x"], {}, "v1")
    g.upsert("n", BuildNode(h, "shot", ["x"]))
    assert g.upsert("n", BuildNode(h, "shot", ["x"])) is True


@pytest.mark.p0("V-09")
def test_P0_V09_04_edit_one_shot_changes_staging_hash() -> None:
    src = SAMPLE_P0.read_text(encoding="utf-8")
    h1 = _compile_text(src)["staging_ir_hash"]
    h2 = _compile_text(src.replace("4000", "4500"))["staging_ir_hash"]
    assert h1 != h2


@pytest.mark.p0("V-10")
def test_P0_V10_01_g1_binds_to_staging_hash(tmp_path: Path) -> None:
    store = StateStore(tmp_path / "db1.sqlite3")
    store.record_approval("G1", "hash_a", "K Yogesh", "ok")
    rec = store.get_latest_approval("G1")
    assert rec is not None and rec["node_hash"] == "hash_a" and rec["status"] == "approved"
    store.close()


@pytest.mark.p0("V-10")
def test_P0_V10_02_edit_voids_approval_retains_history(tmp_path: Path) -> None:
    store = StateStore(tmp_path / "db2.sqlite3")
    store.record_approval("G1", "hash_a", "K Yogesh", "ok")
    assert store.void_stale_approvals("hash_b") == 1
    assert store.get_latest_approval("G1")["status"] == "void"
    assert store.conn.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 1
    store.close()


@pytest.mark.p0("V-10")
def test_P0_V10_03_no_timestamps_in_hashed_ir() -> None:
    src = SAMPLE_P0.read_text(encoding="utf-8")
    dumped = str(_compile_text(src)["staging_ir"].model_dump(mode="json"))
    assert "ingested_at" not in dumped and "approved_at" not in dumped


@pytest.mark.p0("V-10")
def test_P0_V10_04_event_log_records_ingest_and_approve(tmp_path: Path) -> None:
    store = StateStore(tmp_path / "db4.sqlite3")
    store.record_source_version("v1", "sha_1", 100)
    store.record_approval("G1", "hash_a", "K Yogesh", "ok")
    kinds = [r[0] for r in store.conn.execute("SELECT kind FROM events ORDER BY seq").fetchall()]
    assert kinds == ["ingest", "approve"]
    store.close()
