from __future__ import annotations

import ast
from pathlib import Path

import yaml

from screenplay_interpreter.errors import TSI_ERRORS
from screenplay_interpreter.orchestration.doctor import VOCAB_PATH, export_engine_vocab, run_doctor, sync_vocab

ROOT = Path(__file__).resolve().parents[2]


def test_phase_a_doctor_and_vocab_sync(tmp_path: Path) -> None:
    rep = run_doctor()
    assert rep["engine_import"] is True
    assert "E-ING-003" in TSI_ERRORS
    out = sync_vocab(tmp_path / "vocab.yaml")
    loaded = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert loaded == export_engine_vocab()
    if VOCAB_PATH.exists():
        committed = yaml.safe_load(VOCAB_PATH.read_text(encoding="utf-8"))
        assert committed == export_engine_vocab()


def test_phase_a_engine_never_imports_tsi() -> None:
    engine_src = ROOT / "engine" / "src" / "scripted"
    for pyf in engine_src.rglob("*.py"):
        tree = ast.parse(pyf.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("screenplay_interpreter")
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith("screenplay_interpreter")
