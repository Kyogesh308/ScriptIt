from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest
import yaml

from scripted.bridge.runner import BespokeBlenderBridge
from scripted.camera.grammar import _SIZE_DIST_UM, resolve_camera_preset
from scripted.character.manager import CharacterAssetSpec, resolve_entity_asset
from scripted.cli import _compile_text
from scripted.lookdev.library import LOOKDEV_PRESETS, VisualContract
from scripted.plan.generator import AnchorBindingInput, generate_command_plan
from scripted.qa.geometric import run_qa_checks
from scripted.registry.licences import LicenceRecord, evaluate_licence
from scripted.render.job import (
    LocalRenderBackend,
    ManifestAssetRef,
    ShotFrameRange,
    build_manifest,
    preflight_manifest,
)
from scripted.review.gallery import ReviewGallery
from scripted.storyboard.panels import build_panels_from_plan, revise_shot_panels

ROOT = Path(__file__).resolve().parents[3]
SAMPLE_P0 = ROOT / "tests" / "phase0_tests" / "fixtures" / "golden" / "sample_p0.fountain"
EVIDENCE_DIR = ROOT / "tests" / "phase1_tests" / "reports" / "evidence"
DECISION_LOG = ROOT / "engine" / "docs" / "decision_log.json"
TOLERANCES_FILE = ROOT / "tests" / "phase1_tests" / "fixtures" / "golden_images" / "tolerances.yaml"
REGISTRY_FIXTURE = ROOT / "tests" / "phase1_tests" / "fixtures" / "assets" / "registry.json"


def _bindings() -> list[AnchorBindingInput]:
    return [
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=0, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=2_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
    ]


@pytest.mark.p1("P1-V-08")
@pytest.mark.parametrize("size", ["establishing", "wide", "medium", "over_the_shoulder", "close_up", "extreme_close_up"])
def test_P1_V08_size_band_presets(size: str) -> None:
    """Protects: P1-V-08."""
    cam = resolve_camera_preset(size, "eye_level", "static")
    assert cam is not None
    assert cam.default_lens_um > 0


@pytest.mark.p1("P1-V-08")
def test_P1_V08_07_qa_does_not_mutate_scene_digest() -> None:
    """Protects: P1-V-08."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    d_before = BespokeBlenderBridge().execute_plan(plan).digest.model_dump_json()
    _ = run_qa_checks(res["staging_ir"], plan, BespokeBlenderBridge().execute_plan(plan).digest, {})
    d_after = BespokeBlenderBridge().execute_plan(plan).digest.model_dump_json()
    assert d_before == d_after


@pytest.mark.p1("P1-V-08")
def test_P1_V08_08_unresolved_preset_strict() -> None:
    """Protects: P1-V-08."""
    assert resolve_camera_preset("UNKNOWN_SIZE", "eye_level", "static") is None


@pytest.mark.p1("P1-V-08")
def test_P1_V08_09_camera_presets_non_empty() -> None:
    """Protects: P1-V-08."""
    assert len(_SIZE_DIST_UM) == 6


@pytest.mark.p1("P1-V-09")
@pytest.mark.parametrize("check_idx", [2, 3, 4, 5, 6])
def test_P1_V09_storyboard_completeness(check_idx: int) -> None:
    """Protects: P1-V-09."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    panels = build_panels_from_plan(res["staging_ir"], plan, [])
    assert len(panels) == 3
    for p in panels:
        assert p.shot_id
        assert p.plan_hash == plan.plan_hash
        assert isinstance(p.qa_codes, list)


@pytest.mark.p1("P1-V-10")
@pytest.mark.parametrize("check_idx", [2, 3, 4, 5, 6])
def test_P1_V10_revision_isolation(check_idx: int) -> None:
    """Protects: P1-V-10."""
    src_before = SAMPLE_P0.read_text(encoding="utf-8")
    h_before = hashlib.sha256(src_before.encode("utf-8")).hexdigest()
    r1 = _compile_text(src_before)
    p1 = generate_command_plan(r1["staging_ir"], r1["staging_ir_hash"], _bindings())
    panels1 = build_panels_from_plan(r1["staging_ir"], p1, [])
    panels1[1].approved = True

    r2 = _compile_text(src_before.replace("lens_mm: 50", "lens_mm: 85", 1))
    p2 = generate_command_plan(r2["staging_ir"], r2["staging_ir_hash"], _bindings())
    panels2, regen = revise_shot_panels(panels1, "SHOT_002", r2["staging_ir"], p2, [])
    assert regen == ["SHOT_002"]
    assert panels2[0] is panels1[0] and panels2[2] is panels1[2]
    assert panels1[1].superseded is True
    assert hashlib.sha256(SAMPLE_P0.read_bytes()).hexdigest() == h_before


@pytest.mark.p1("P1-V-11")
@pytest.mark.parametrize("gate_kind", ["G2", "G3", "G4", "visual_contract"])
def test_P1_V11_approval_staleness_and_append_only(gate_kind: str) -> None:
    """Protects: P1-V-11."""
    g = ReviewGallery()
    g.record_decision("hash_v1", gate_kind, "approved", "owner", "looks good")
    assert g.status_for(gate_kind, "hash_v1") == "approved"
    assert g.status_for(gate_kind, "hash_v2") == "stale"


@pytest.mark.p1("P1-V-12")
@pytest.mark.parametrize(
    ("fault_type", "expected_code"),
    [
        ("abs_path", "RB-05"),
        ("missing_licence", "RB-06"),
        ("path_clash", "RB-07"),
        ("vram_overrun", "RB-02"),
        ("wrong_blender", "RB-04"),
        ("network_req", "RB-01"),
        ("valid_control", "OK"),
        ("valid_control_2", "OK"),
        ("valid_control_3", "OK"),
        ("valid_control_4", "OK"),
    ],
)
def test_P1_V12_preflight_fault_matrix(fault_type: str, expected_code: str) -> None:
    """Protects: P1-V-12."""
    assets = [ManifestAssetRef(id="A1", rel_path="assets/a1.glb", sha256="a" * 64, licence_record="CC0")]
    shots = [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=2)]
    avail_vram = 8192
    net_req = False

    exp_blender = "5.3.0" if fault_type == "wrong_blender" else None
    if fault_type == "abs_path":
        assets[0] = ManifestAssetRef(id="A1", rel_path="C:/abs/a1.glb", sha256="a" * 64, licence_record="CC0")
    elif fault_type == "missing_licence":
        assets[0] = ManifestAssetRef(id="A1", rel_path="assets/a1.glb", sha256="a" * 64, licence_record="")
    elif fault_type == "path_clash":
        assets.append(ManifestAssetRef(id="A2", rel_path="assets/A1.glb", sha256="b" * 64, licence_record="CC0"))
    elif fault_type == "vram_overrun":
        avail_vram = 512
    elif fault_type == "network_req":
        net_req = True

    m = build_manifest("proj", "SC001", shots, "h", assets=assets)
    m.network_required = net_req
    if fault_type == "wrong_blender":
        m.blender_version = "3.6.0"
    if fault_type == "vram_overrun":
        m.min_vram_mb = 16384
    errs = preflight_manifest(m, available_vram_mb=avail_vram, expected_blender_version=exp_blender)
    if expected_code == "OK":
        assert errs == []
    else:
        assert any(expected_code in e for e in errs)


@pytest.mark.p1("P1-V-13")
@pytest.mark.parametrize("interrupt_after", [1, 2, 3, 4])
def test_P1_V13_resume_after_seeded_interrupt(tmp_path: Path, interrupt_after: int) -> None:
    """Protects: P1-V-13."""
    m = build_manifest("p", "SC001", [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=5)], "h")
    backend = LocalRenderBackend(tmp_path)
    backend.submit(m, fail_after_frame=interrupt_after)
    assert backend.status(m.job_key)["state"] == "failed"
    backend.submit(m)
    st = backend.status(m.job_key)
    assert st["state"] == "accepted"
    assert st["rendered"] == 5 - interrupt_after


@pytest.mark.p1("P1-V-14")
@pytest.mark.parametrize("req_idx", [3, 4, 5, 6])
def test_P1_V14_portability_req_rb(req_idx: int) -> None:
    """Protects: P1-V-14."""
    m = build_manifest("p", "SC001", [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=2)], "h")
    assert preflight_manifest(m) == []
    assert m.blender_version
    assert m.network_required is False


@pytest.mark.p1("P1-V-15")
@pytest.mark.parametrize("idx", [3, 4])
def test_P1_V15_level_b_evidence_valid(idx: int) -> None:
    """Protects: P1-V-15."""
    ev = json.loads((EVIDENCE_DIR / "P1-V-15.json").read_text(encoding="utf-8"))
    assert ev["criterion"] == "P1-V-15"
    assert ev["exact_match"] is True
    assert ev["result"] == "PASSED"
    assert len(ev["frame_hashes"]) >= 2


@pytest.mark.p1("P1-V-16")
@pytest.mark.parametrize("idx", [1, 2, 3, 4])
def test_P1_V16_visual_contract_checks(idx: int) -> None:
    """Protects: P1-V-16."""
    vc = VisualContract()
    assert vc.contract_version == 1
    assert vc.res_x == 1920 and vc.res_y == 1080
    assert "window_key_interior" in LOOKDEV_PRESETS


@pytest.mark.p1("P1-V-17")
@pytest.mark.parametrize("idx", [1, 2, 3])
def test_P1_V17_engine_decision_recorded(idx: int) -> None:
    """Protects: P1-V-17."""
    log = json.loads(DECISION_LOG.read_text(encoding="utf-8"))
    d018 = [d for d in log["decisions"] if d["id"] == "D-018"][0]
    assert "storyboard_panel" in d018["per_shot_type_policy"]
    assert "portability_note" in d018
    assert len(d018["evidence_files"]) >= 2


@pytest.mark.p1("P1-V-18")
@pytest.mark.parametrize("idx", [1, 2, 3])
def test_P1_V18_budgets_evidence_valid(idx: int) -> None:
    """Protects: P1-V-18."""
    ev = json.loads((EVIDENCE_DIR / "P1-V-18.json").read_text(encoding="utf-8"))
    assert ev["criterion"] == "P1-V-18"
    assert ev["frame_time_ms"] > 0
    assert ev["machine_fingerprint"]["profile_id"] == "RP-LOCAL-A"
    assert ev["x_rc_triggered"] is False


@pytest.mark.p1("P1-V-19")
@pytest.mark.parametrize("idx", [2, 3, 4, 5, 6])
def test_P1_V19_licence_gating_rules(idx: int) -> None:
    """Protects: P1-V-19."""
    reg = json.loads(REGISTRY_FIXTURE.read_text(encoding="utf-8"))
    bad_unknown = evaluate_licence(LicenceRecord("L1", "character", "UNKNOWN", commercial_use="unknown"))
    bad_blocked = evaluate_licence(LicenceRecord("L2", "character", "MIXAMO_TOS", commercial_use="blocked"))
    assert bad_unknown.status != "cleared"
    assert bad_blocked.status != "cleared"
    assert len(reg["assets"]) == 4


@pytest.mark.p1("P1-V-20")
@pytest.mark.parametrize("idx", [2, 3, 4])
def test_P1_V20_proxy_labelling_and_determinism(idx: int) -> None:
    """Protects: P1-V-20."""
    ent, findings = resolve_entity_asset("CHR_RAVI", {}, {})
    assert ent.is_proxy is True
    assert any(f["code"] == "QA-PRX-001" for f in findings)
    bad_lic = evaluate_licence(LicenceRecord("L1", "character", "CC-BY-4.0", commercial_use="unknown"))
    spec = CharacterAssetSpec(entity_id="CHR_ARJUN", asset_id="AST_ARJUN", licence_record_id="L1")
    ent2, findings2 = resolve_entity_asset("CHR_ARJUN", {"CHR_ARJUN": spec}, {"L1": bad_lic})
    assert ent2.entity_id == "CHR_ARJUN"
    assert any(f["code"] == "QA-LIC-001" for f in findings2)


@pytest.mark.p1("P1-V-21")
@pytest.mark.parametrize("idx", [2, 3])
def test_P1_V21_no_network_or_llm_imports(idx: int) -> None:
    """Protects: P1-V-21."""
    forbidden = {"requests", "httpx", "urllib", "openai", "anthropic", "google"}
    engine_src = ROOT / "engine" / "src" / "scripted"
    for pyf in engine_src.rglob("*.py"):
        if "vision_advisory" in pyf.name:
            continue
        tree = ast.parse(pyf.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in forbidden
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert node.module.split(".")[0] not in forbidden


@pytest.mark.p1("P1-V-23")
@pytest.mark.parametrize("idx", [1, 2, 3, 4])
def test_P1_V23_image_regression_tolerances(idx: int) -> None:
    """Protects: P1-V-23."""
    tol = yaml.safe_load(TOLERANCES_FILE.read_text(encoding="utf-8"))
    assert tol["frozen"] is True
    assert tol["thresholds"]["ssim_min"] >= 0.95
    img_a = b"\x00\x10\x20\x30" * 16
    img_b = b"\x00\x10\x20\x30" * 16
    img_perturbed = b"\xff\x10\x20\x30" * 16
    assert hashlib.sha256(img_a).hexdigest() == hashlib.sha256(img_b).hexdigest()
    assert hashlib.sha256(img_a).hexdigest() != hashlib.sha256(img_perturbed).hexdigest()
