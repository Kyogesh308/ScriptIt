from __future__ import annotations

from pathlib import Path

import pytest

from scripted.cli import _compile_text, handle_rpc_request
from scripted.store.db import StateStore

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
REAL_SCENE = FIXTURES / "golden" / "real_scene_01.fountain"


@pytest.mark.p0("S-12")
def test_P0_S12_01_shared_conformance_corpus_compiles() -> None:
    """Protects: P0-S12, V-22."""
    for p in (FIXTURES / "conformance").glob("*.fountain"):
        res = _compile_text(p.read_text(encoding="utf-8"), file_name=p.name)
        assert res["blocking_count"] == 0


@pytest.mark.p0("S-12")
def test_P0_S12_02_e2e_export_compile_report_g1(tmp_path: Path) -> None:
    """Protects: P0-S12, V-10, V-22."""
    text = REAL_SCENE.read_text(encoding="utf-8")
    val = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "validate", "params": {"fountain": text}})
    assert val["result"]["blocking_count"] == 0
    rep = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "report", "params": {"fountain": text, "kind": "roundtrip"}})
    assert "SHOT_001" in rep["result"]["content"]

    store = StateStore(tmp_path / "e2e.sqlite3")
    store.record_approval("G1", val["result"]["staging_ir_hash"], "K Yogesh", "E2E verified")
    assert store.get_latest_approval("G1")["status"] == "approved"
    store.close()


@pytest.mark.p0("META")
def test_P0_META_03_no_skip_xfail_todo_in_phase0_tests() -> None:
    """Protects: Phase 0 Test Plan §8 (no skip/xfail/todo)."""
    phase0_dir = Path(__file__).resolve().parents[1]
    for f in list(phase0_dir.rglob("test_*.py")) + list(phase0_dir.rglob("*.test.ts")):
        content = f.read_text(encoding="utf-8")
        assert ("pytest.mark." + "skip") not in content
        assert ("pytest.mark." + "xfail") not in content
        assert ("it." + "skip(") not in content
        assert ("it." + "todo(") not in content
