from __future__ import annotations

from pathlib import Path

from screenplay_interpreter.orchestration.pipeline import run_tsi_pipeline

ROOT = Path(__file__).resolve().parents[2]
NICKED_PDF = ROOT / "NICKED-refined.pdf"


def test_phase_g_h_nicked_scenes_1_to_5_zero_blocking(tmp_path: Path) -> None:
    res = run_tsi_pipeline(NICKED_PDF, tmp_path / "nicked_1_5", from_scene=1, to_scene=5, strict_mode=True)
    assert res["scenes"] == 5
    assert res["blocking"] == [], f"Blocking findings on NICKED 1-5: {res['blocking']}"
    assert (tmp_path / "nicked_1_5" / "review.md").exists()
    assert (tmp_path / "nicked_1_5" / "provenance_sidecar.json").exists()
