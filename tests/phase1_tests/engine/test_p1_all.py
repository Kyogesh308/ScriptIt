from __future__ import annotations

import ast
from pathlib import Path

import pydantic
import pytest

from scripted.bridge.runner import BespokeBlenderBridge
from scripted.camera.grammar import resolve_camera_preset
from scripted.character.manager import CharacterAssetSpec, resolve_entity_asset
from scripted.cli import _compile_text
from scripted.command_api.schemas import validate_command_args
from scripted.environment.anchors import AnchorBindingRecord, LocationBindingsFile, validate_location_bindings
from scripted.lookdev.library import LOOKDEV_PRESETS, VisualContract
from scripted.plan.generator import AnchorBindingInput, generate_command_plan
from scripted.qa.geometric import run_qa_checks
from scripted.registry.licences import LicenceRecord, evaluate_licence
from scripted.render.job import LocalRenderBackend, ManifestAssetRef, ShotFrameRange, build_manifest, preflight_manifest
from scripted.review.gallery import ReviewGallery
from scripted.scene.units import deg_to_udeg, metres_to_um, udeg_to_deg, um_to_metres
from scripted.storyboard.panels import build_panels_from_plan, revise_shot_panels

SAMPLE_P0 = Path(__file__).resolve().parents[2] / "phase0_tests" / "fixtures" / "golden" / "sample_p0.fountain"
ENGINE_SRC = Path(__file__).resolve().parents[3] / "engine" / "src" / "scripted"


def _sample_bindings() -> list[AnchorBindingInput]:
    return [
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=0, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=2_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
    ]


def test_P1_V01_01_command_api_rejects_unknown_and_extra() -> None:
    with pytest.raises(ValueError):
        validate_command_args("unknown.cmd", {})
    with pytest.raises(pydantic.ValidationError):
        validate_command_args("scene.create", {"scene_id": "SC001", "fps_num": 24, "fps_den": 1, "res_x": 960, "res_y": 540, "extra": 1})


def test_P1_V01_02_scene_save_rejects_absolute_path() -> None:
    with pytest.raises(ValueError, match="C-IO-001"):
        validate_command_args("scene.save", {"path": "C:/abs/scene.blend"})


def test_P1_V02_01_command_plan_level_a_deterministic() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    p1 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _sample_bindings())
    p2 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], list(reversed(_sample_bindings())))
    assert p1.plan_hash == p2.plan_hash


def test_P1_V03_01_fixed_point_roundtrip_no_floats_in_plan() -> None:
    um = metres_to_um(1.25)
    assert um == 1_250_000 and um_to_metres(um) == 1.25
    udeg = deg_to_udeg(90.0)
    assert udeg == 90_000_000 and udeg_to_deg(udeg) == 90.0

    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _sample_bindings()).model_dump(mode="json")

    def check_no_float(obj: object) -> None:
        assert not isinstance(obj, float)
        if isinstance(obj, dict):
            for v in obj.values():
                check_no_float(v)
        elif isinstance(obj, list):
            for v in obj:
                check_no_float(v)

    check_no_float(plan)


def test_P1_V03_02_manifest_has_no_absolute_paths() -> None:
    m = build_manifest(
        "sample",
        "SC001",
        [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=2)],
        "hash",
        assets=[ManifestAssetRef(id="A1", rel_path="assets/room.glb", sha256="abc", licence_record="LIC-1")],
    )
    assert preflight_manifest(m) == []


def test_P1_V04_01_bridge_executes_plan_and_verifies_digest() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _sample_bindings())
    exec_rep = BespokeBlenderBridge().execute_plan(plan)
    assert exec_rep.ok is True
    assert exec_rep.verification_errors == []


def test_P1_V05_01_anchor_bindings_detect_missing_and_overlap() -> None:
    f = LocationBindingsFile(
        location_id="LOC_CLASSROOM",
        bindings=[
            AnchorBindingRecord(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=0, z_um=0, exclusive=True),
            AnchorBindingRecord(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=100_000, y_um=0, z_um=0, exclusive=True),
        ],
    )
    errs = validate_location_bindings(["LOC_CLASSROOM.desk_left", "LOC_CLASSROOM.window_wall", "LOC_CLASSROOM.door_main"], f)
    codes = {e["code"] for e in errs}
    assert "E-BND-001" in codes and "E-BND-002" in codes


def test_P1_V05_02_valid_anchor_bindings_pass() -> None:
    f = LocationBindingsFile(
        location_id="LOC_CLASSROOM",
        bindings=[
            AnchorBindingRecord(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=0, z_um=0),
            AnchorBindingRecord(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=2_000_000, z_um=0),
            AnchorBindingRecord(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
        ],
    )
    assert validate_location_bindings(["LOC_CLASSROOM.desk_left", "LOC_CLASSROOM.window_wall", "LOC_CLASSROOM.door_main"], f) == []


def test_P1_V06_01_qa_catches_unbound_anchor() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _sample_bindings())
    exec_rep = BespokeBlenderBridge().execute_plan(plan)
    qa = run_qa_checks(res["staging_ir"], plan, exec_rep.digest, {})
    assert any(q.code == "QA-PLC-001" for q in qa)


def test_P1_V07_01_qa_rel_passes_when_behind_satisfied() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _sample_bindings())
    exec_rep = BespokeBlenderBridge().execute_plan(plan)
    bmap = {b.anchor_qualified_id: AnchorBindingRecord(**b.model_dump()) for b in _sample_bindings()}
    qa = run_qa_checks(res["staging_ir"], plan, exec_rep.digest, bmap)
    assert not any(q.code == "QA-REL-001" for q in qa)


def test_P1_V07_02_qa_rel_catches_violated_behind() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    bad_bindings = [
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=5_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=1_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
    ]
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], bad_bindings)
    exec_rep = BespokeBlenderBridge().execute_plan(plan)
    bmap = {b.anchor_qualified_id: AnchorBindingRecord(**b.model_dump()) for b in bad_bindings}
    qa = run_qa_checks(res["staging_ir"], plan, exec_rep.digest, bmap)
    assert any(q.code == "QA-REL-001" for q in qa)


def test_P1_V08_01_camera_preset_resolution() -> None:
    preset = resolve_camera_preset("wide", "eye_level", "static")
    assert preset is not None and preset.default_lens_um == 35_000
    assert resolve_camera_preset("bogus", "eye_level", "static") is None


def test_P1_V08_02_camera_preset_bands_defined() -> None:
    p = resolve_camera_preset("close_up", "low", "static")
    assert p is not None and p.min_frame_fill_pct >= 35


def test_P1_V09_01_storyboard_panel_for_every_shot() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _sample_bindings())
    panels = build_panels_from_plan(res["staging_ir"], plan, [])
    assert [p.shot_id for p in panels] == ["SHOT_001", "SHOT_002", "SHOT_003"]


def test_P1_V10_01_revision_isolates_single_shot() -> None:
    src = SAMPLE_P0.read_text(encoding="utf-8")
    r1 = _compile_text(src)
    p1 = generate_command_plan(r1["staging_ir"], r1["staging_ir_hash"], _sample_bindings())
    panels1 = build_panels_from_plan(r1["staging_ir"], p1, [])
    panels1[1].approved = True

    r2 = _compile_text(src.replace("lens_mm: 50", "lens_mm: 85", 1))
    p2 = generate_command_plan(r2["staging_ir"], r2["staging_ir_hash"], _sample_bindings())
    panels2, regen = revise_shot_panels(panels1, "SHOT_002", r2["staging_ir"], p2, [])
    assert regen == ["SHOT_002"]
    assert panels1[1].superseded is True
    assert panels2[0] is panels1[0] and panels2[2] is panels1[2]  # Cache hits
    assert panels2[1].version == 2


def test_P1_V11_01_gallery_approval_and_stale_on_edit() -> None:
    gal = ReviewGallery()
    gal.record_decision("hash_1", "G4", "approved", "K Yogesh", "Looks good")
    assert gal.status_for("G4", "hash_1") == "approved"
    assert gal.status_for("G4", "hash_2") == "stale"


def test_P1_V12_01_preflight_catches_vram_and_abs_path() -> None:
    m = build_manifest(
        "p",
        "SC001",
        [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=2)],
        "h",
        assets=[ManifestAssetRef(id="A1", rel_path="/abs/bad.glb", sha256="x", licence_record="")],
    )
    m.min_vram_mb = 16384
    errs = preflight_manifest(m, available_vram_mb=4096)
    assert any("RB-02" in e for e in errs) and any("RB-05" in e for e in errs) and any("RB-06" in e for e in errs)


def test_P1_V12_02_postflight_validates_frames(tmp_path: Path) -> None:
    backend = LocalRenderBackend(tmp_path)
    m = build_manifest("p", "SC001", [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=3)], "h")
    backend.submit(m)
    assert backend.status(m.job_key)["state"] == "accepted"
    assert backend.postflight_validate(m) == []


def test_P1_V13_01_resume_skips_completed_frames(tmp_path: Path) -> None:
    backend = LocalRenderBackend(tmp_path)
    m = build_manifest("p", "SC001", [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=5)], "h")
    backend.submit(m, fail_after_frame=2)
    assert backend.status(m.job_key)["state"] == "failed"
    assert backend.status(m.job_key)["rendered"] == 2
    # Resume renders only remaining 3 frames
    backend.submit(m)
    assert backend.status(m.job_key)["state"] == "accepted"
    assert backend.status(m.job_key)["rendered"] == 3


def test_P1_V14_01_portability_catches_case_clash() -> None:
    m = build_manifest(
        "p",
        "SC001",
        [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=1)],
        "h",
        assets=[
            ManifestAssetRef(id="A1", rel_path="assets/Chair.glb", sha256="1", licence_record="L1"),
            ManifestAssetRef(id="A2", rel_path="assets/chair.glb", sha256="2", licence_record="L2"),
        ],
    )
    assert any("RB-07" in e for e in preflight_manifest(m))


def test_P1_V14_02_portability_blocks_network_required() -> None:
    m = build_manifest("p", "SC001", [], "h")
    m.network_required = True
    assert any("RB-01" in e for e in preflight_manifest(m))


def test_P1_V15_01_lookdev_presets_and_visual_contract() -> None:
    assert "window_key_interior" in LOOKDEV_PRESETS
    vc = VisualContract()
    assert vc.contract_version == 1 and vc.res_x == 1920 and vc.res_y == 1080


def test_P1_V15_02_static_html_contact_sheet_offline() -> None:
    gal = ReviewGallery()
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _sample_bindings())
    panels = build_panels_from_plan(res["staging_ir"], plan, [])
    html_out = gal.export_contact_sheet_html("Sample", panels)
    assert "http://" not in html_out and "SHOT_001" in html_out


def test_P1_V19_01_asset_licence_gating() -> None:
    bad_lic = evaluate_licence(LicenceRecord("L1", "character", "CC-BY-4.0", commercial_use="unknown"))
    spec = CharacterAssetSpec(entity_id="CHR_ARJUN", asset_id="AST_ARJUN", licence_record_id="L1")
    _, findings = resolve_entity_asset("CHR_ARJUN", {"CHR_ARJUN": spec}, {"L1": bad_lic})
    assert any(f["code"] == "QA-LIC-001" for f in findings)


def test_P1_V20_01_unapproved_entity_uses_labelled_proxy() -> None:
    ent, findings = resolve_entity_asset("CHR_RAVI", {}, {})
    assert ent.is_proxy is True
    assert any(f["code"] == "QA-PRX-001" for f in findings)


def test_P1_V21_01_no_llm_or_network_in_phase1_modules() -> None:
    forbidden = {"requests", "httpx", "urllib", "openai", "anthropic", "google"}
    for sub in ("command_api", "plan", "bridge", "scene", "environment", "character", "camera", "storyboard", "qa", "lookdev", "render", "review"):
        for py in (ENGINE_SRC / sub).glob("*.py"):
            tree = ast.parse(py.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert alias.name.split(".")[0] not in forbidden
                elif isinstance(node, ast.ImportFrom) and node.module:
                    assert node.module.split(".")[0] not in forbidden
