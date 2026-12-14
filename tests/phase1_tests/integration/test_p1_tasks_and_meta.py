from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from scripted.cli import _compile_text
from scripted.environment.anchors import AnchorBindingRecord, LocationBindingsFile, validate_location_bindings
from scripted.plan.generator import AnchorBindingInput, generate_command_plan
from scripted.registry.licences import LicenceRecord, evaluate_licence
from scripted.scene.units import um_to_metres
from scripted.storyboard.panels import build_panels_from_plan, revise_shot_panels

ROOT = Path(__file__).resolve().parents[3]
PHASE1_DIR = ROOT / "tests" / "phase1_tests"
SAMPLE_P0 = ROOT / "tests" / "phase0_tests" / "fixtures" / "golden" / "sample_p0.fountain"
DECISION_LOG = ROOT / "engine" / "docs" / "decision_log.json"
COORD_DOC = ROOT / "engine" / "docs" / "coordinates.md"


@pytest.mark.p1("P1-V-24")
def test_P1_V24_01_phase0_gate_green() -> None:
    """Protects: P1-V-24."""
    subprocess.run(
        ["uv", "run", "--no-sync", "python", "../tests/phase0_tests/gate_runner.py"],
        cwd=str(ROOT / "engine"),
        capture_output=True,
        text=True,
        timeout=120,
    )
    p0_status = json.loads((ROOT / "tests" / "phase0_tests" / "reports" / "phase0_status.json").read_text(encoding="utf-8"))
    auto_failures = [
        c for c in p0_status.get("criteria", [])
        if c.get("kind") != "manual" and c.get("status") != "PASSED"
    ]
    assert auto_failures == [], f"Phase 0 automated criteria failed: {auto_failures}"


@pytest.mark.p1("P1-T01")
def test_P1_T01_01_bootstrap_lock_and_blender() -> None:
    """Protects: P1-T01."""
    lock = json.loads((ROOT / "engine" / "toolchain.lock.json").read_text(encoding="utf-8"))
    assert Path(lock["blender"]["executable"]).exists()


@pytest.mark.p1("P1-T02")
def test_P1_T02_01_bridge_decision_recorded() -> None:
    """Protects: P1-T02."""
    log = json.loads(DECISION_LOG.read_text(encoding="utf-8"))
    x01e = [d for d in log["decisions"] if d["id"] == "X-01e"][0]
    assert x01e["status"] == "accepted"
    assert x01e["criteria"]["no_arbitrary_exec"] is True


@pytest.mark.p1("P1-T04")
def test_P1_T04_01_coordinates_doc_conventions() -> None:
    """Protects: P1-T04."""
    txt = COORD_DOC.read_text(encoding="utf-8")
    assert "Z-up" in txt and "right-handed" in txt.lower() and "metre" in txt.lower()


@pytest.mark.p1("P1-T05")
def test_P1_T05_01_plan_provenance_spans() -> None:
    """Protects: P1-T05."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    bindings = [
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=0, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=2_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
    ]
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], bindings)
    assert all(c.src.ir_path and c.src.prov in {"DIRECTOR", "DERIVED", "DEFAULT"} for c in plan.commands)


@pytest.mark.p1("P1-T11")
def test_P1_T11_01_lookdev_evidence_html_exists() -> None:
    """Protects: P1-T11."""
    html = (PHASE1_DIR / "reports" / "evidence" / "lookdev_gallery_export.html").read_text(encoding="utf-8")
    assert "Look-Dev Gallery" in html


@pytest.mark.p1("P1-META-01")
def test_P1_META_01_mutation_self_tests() -> None:
    """Protects: P1-META-01."""
    b1 = LocationBindingsFile(
        location_id="LOC_X",
        bindings=[AnchorBindingRecord(anchor_qualified_id="LOC_X.a", x_um=0, y_um=0, z_um=0)],
    )
    b2 = LocationBindingsFile(
        location_id="LOC_X",
        bindings=[AnchorBindingRecord(anchor_qualified_id="LOC_X.a", x_um=2000, y_um=0, z_um=0)],
    )
    assert b1.model_dump_json() != b2.model_dump_json()
    assert validate_location_bindings(["LOC_X.a"], b1) == []
    assert um_to_metres(2000) == 0.002

    lic = evaluate_licence(LicenceRecord("L1", "character", "UNK", commercial_use="unknown"))
    assert lic.status != "cleared"

    src = SAMPLE_P0.read_text(encoding="utf-8")
    r1 = _compile_text(src)
    bindings = [
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=0, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=2_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
    ]
    p1 = generate_command_plan(r1["staging_ir"], r1["staging_ir_hash"], bindings)
    panels1 = build_panels_from_plan(r1["staging_ir"], p1, [])
    r2 = _compile_text(src.replace("lens_mm: 50", "lens_mm: 85", 1))
    p2 = generate_command_plan(r2["staging_ir"], r2["staging_ir_hash"], bindings)
    panels2, regen = revise_shot_panels(panels1, "SHOT_002", r2["staging_ir"], p2, [])
    assert regen == ["SHOT_002"]
    assert len(panels2) == len(panels1)


@pytest.mark.p1("P1-META-03")
def test_P1_META_03_no_skip_xfail_todo_in_phase1_tests() -> None:
    """Protects: P1-META-03."""
    forbidden = ("pytest.mark." + "skip", "pytest.mark." + "xfail", "it." + "skip(", "it." + "todo(")
    for f in list(PHASE1_DIR.rglob("test_*.py")) + list(PHASE1_DIR.rglob("*.test.ts")):
        content = f.read_text(encoding="utf-8")
        for marker in forbidden:
            assert marker not in content, f"Forbidden marker {marker} found in {f}"
