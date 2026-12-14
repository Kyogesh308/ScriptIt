from __future__ import annotations

from pathlib import Path

from hypothesis import given, strategies as st

from scripted.cli import _compile_text, handle_rpc_request
from scripted.compile.project_config import ProjectConfig
from scripted.compile.screenplay_ir import build_screenplay_ir
from scripted.compile.staging import compile_staging_ir
from scripted.graph.hashing import BuildGraph, BuildNode, compute_node_hash, sha256_canonical
from scripted.ir.ids import IdLedger
from scripted.registry.licences import LicenceRecord, evaluate_licence, export_attribution
from scripted.report.roundtrip import render_roundtrip_html, render_roundtrip_markdown
from scripted.store.db import StateStore
from scripted.syntax.fountain import tokenize_fountain
from scripted.validate.engine import validate_ir


SAMPLE_PATH = Path(__file__).resolve().parents[1] / "projects" / "sample_p0" / "screenplay.fountain"
NICKED_PATH = Path(__file__).resolve().parents[2] / "exports" / "screenplay.fountain"


@given(st.text(max_size=400))
def test_lossless_tokenizer_property(source: str) -> None:
    tokens, _ = tokenize_fountain(source, "prop.fountain")
    assert "".join(t.raw for t in tokens) == source


def test_golden_sample_p0_compiles_with_zero_blocking_findings() -> None:
    text = SAMPLE_PATH.read_text(encoding="utf-8")
    res = _compile_text(text, file_name="sample_p0.fountain")
    assert res["blocking_count"] == 0

    st_ir = res["staging_ir"]
    assert len(st_ir.shots) == 3
    shot2 = next(s for s in st_ir.shots if s.id == "SHOT_002")
    inherited = {p.entity: p for p in shot2.placements if p.inherited_from == "SHOT_001"}
    assert "CHR_RAVI" in inherited
    assert inherited["CHR_RAVI"].prov.prov == "DERIVED"
    assert inherited["CHR_RAVI"].prov.rule == "INHERIT-PLACEMENT"

    codes = {f.code for f in res["findings"]}
    assert "W-TIM-001" in codes

    md = render_roundtrip_markdown(res["screenplay_ir"], st_ir)
    assert "You are late again." in md
    html_out = render_roundtrip_html(res["screenplay_ir"], st_ir, res["findings"])
    assert "SHOT_001" in html_out


def test_conformance_nicked_export_compiles_cleanly() -> None:
    if not NICKED_PATH.exists():
        return
    text = NICKED_PATH.read_text(encoding="utf-8")
    res = _compile_text(text, file_name="nicked.fountain")
    assert res["blocking_count"] == 0


def test_negative_corpus_error_codes() -> None:
    # E-SYN-001, E-SYN-002, E-SYN-003, E-SYN-004
    bad_syntax = (
        "[[@unknown_kind X\n"
        "a: 1\n"
        "a: 2\n"
        "b: &anchor_bad\n"
        "]]\n\n"
        "[[@note N1\n"
        "text: unterminated\n"
    )
    sp = build_screenplay_ir(bad_syntax)
    codes = {f.code for f in sp.findings}
    assert {"E-SYN-001", "E-SYN-002", "E-SYN-003", "E-SYN-004"}.issubset(codes)

    # E-ID-001, E-ID-002
    ledger = IdLedger()
    assert ledger.register("CHR_ARJUN", "character") is None
    assert ledger.register("CHR_ARJUN", "character") == "E-ID-001"
    assert ledger.register("bad_id", "character") == "E-ID-002"
    ledger.retire("CHR_ARJUN")
    assert ledger.register("CHR_ARJUN", "character") == "E-ID-002"

    # E-ANC-001, E-ANC-003, E-REL-001, E-CAM-001, E-STG-001, W-UNA-001, I-ANC-001
    bad_stage = (
        "[[@location LOC_ROOM\n"
        "name: Room\n"
        "description: Small room\n"
        "anchors:\n"
        "  - name: chair_a\n"
        "    description: Chair A\n"
        "    exclusive: true\n"
        "  - name: unused_corner\n"
        "    description: Corner\n"
        "]]\n\n"
        "[[@character CHR_A\n"
        "name: Alice\n"
        "]]\n\n"
        "[[@character CHR_B\n"
        "name: Bob\n"
        "]]\n\n"
        "INT. ROOM - DAY\n\n"
        "Unassigned action before shot.\n\n"
        "[[@shot SHOT_001\n"
        "scene: SC001\n"
        "location: LOC_ROOM\n"
        "storyboard: Test\n"
        "named_anchors:\n"
        "  CHR_A: chair_a\n"
        "  CHR_B: nonexistent_anchor\n"
        "relations:\n"
        "  - subject: CHR_A\n"
        "    relation: facing\n"
        "    object: CHR_B\n"
        "camera:\n"
        "  size: bogus_size\n"
        "]]\n\n"
        "BOB\n"
        "Hello.\n"
    )
    res = _compile_text(bad_stage)
    fcodes = {f.code for f in res["findings"]}
    assert "E-ANC-001" in fcodes
    assert "E-REL-001" in fcodes
    assert "E-CAM-001" in fcodes
    assert "W-UNA-001" in fcodes
    assert "I-ANC-001" in fcodes

    # E-DEF-001 in strict mode
    cfg = ProjectConfig(strict_mode=True, defaults={"camera.size": "wide", "camera.angle": "eye_level"})
    sp2 = build_screenplay_ir(
        "[[@shot SHOT_001\nscene: SC001\nstoryboard: Test\n]]\n",
        config=cfg,
    )
    st2 = compile_staging_ir(sp2, cfg)
    f2 = validate_ir(b"", sp2, st2, cfg)
    assert any(f.code == "E-DEF-001" for f in f2)


def test_determinism_graph_and_sqlite_store(tmp_path: Path) -> None:
    text = SAMPLE_PATH.read_text(encoding="utf-8")
    r1 = _compile_text(text)
    r2 = _compile_text(text)
    assert r1["screenplay_ir_hash"] == r2["screenplay_ir_hash"]
    assert r1["staging_ir_hash"] == r2["staging_ir_hash"]

    graph = BuildGraph()
    n1_hash = compute_node_hash("shot", ["src1"], {"id": "SHOT_001"}, "v1")
    n2_hash = compute_node_hash("staging_ir", [n1_hash], {}, "v1")
    assert graph.upsert("shot1", BuildNode(n1_hash, "shot", ["src1"])) is False
    assert graph.upsert("shot1", BuildNode(n1_hash, "shot", ["src1"])) is True  # cache hit
    graph.upsert("staging", BuildNode(n2_hash, "staging_ir", [n1_hash]))
    staled = graph.mark_stale_from({n1_hash})
    assert "staging" in staled

    store = StateStore(tmp_path / "state.sqlite3")
    store.record_source_version("v1", r1["screenplay_ir"].source.sha256, 100)
    store.record_approval("G1", r1["staging_ir_hash"], "K Yogesh", "Initial sign-off")
    assert store.get_latest_approval("G1")["status"] == "approved"
    voided = store.void_stale_approvals("new_different_hash")
    assert voided == 1
    assert store.get_latest_approval("G1")["status"] == "void"
    store.close()


def test_licence_registry_and_rpc() -> None:
    unknown = evaluate_licence(LicenceRecord("asset_1", "model", "CC-BY-4.0", commercial_use="unknown"))
    assert unknown.status == "blocked"
    cleared = evaluate_licence(
        LicenceRecord("font_1", "font", "SIL-OFL-1.1", author="Sorkin Type", commercial_use="yes")
    )
    assert cleared.status == "cleared"
    attr = export_attribution([unknown, cleared])
    assert "font_1" in attr
    assert "asset_1" not in attr

    v_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "engine.version"})
    assert v_resp["result"]["schema_version"] == "staging_ir.v1"

    val_resp = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "validate",
            "params": {"fountain": SAMPLE_PATH.read_text(encoding="utf-8")},
        }
    )
    assert val_resp["result"]["blocking_count"] == 0
