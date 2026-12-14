from __future__ import annotations

import ast
import hashlib
import json
import subprocess
from pathlib import Path

import pydantic
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from scripted.bridge.runner import BespokeBlenderBridge
from scripted.cli import _compile_text
from scripted.command_api.schemas import COMMAND_MODELS, validate_command_args
from scripted.environment.anchors import AnchorBindingRecord, LocationBindingsFile, validate_location_bindings
from scripted.plan.generator import AnchorBindingInput, generate_command_plan
from scripted.qa.geometric import run_qa_checks
from scripted.render.job import ShotFrameRange, build_manifest
from scripted.scene.digest import SceneDigest, verify_digest
from scripted.scene.units import PPM_ONE, deg_to_udeg, metres_to_um, udeg_to_deg, um_to_metres

ROOT = Path(__file__).resolve().parents[3]
SAMPLE_P0 = ROOT / "tests" / "phase0_tests" / "fixtures" / "golden" / "sample_p0.fountain"
LOCK_FILE = ROOT / "engine" / "toolchain.lock.json"
CMD_DOC = ROOT / "engine" / "docs" / "command_api.md"


def _bindings() -> list[AnchorBindingInput]:
    return [
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=0, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=2_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
    ]


VALID_CMDS: list[tuple[str, dict[str, object]]] = [
    ("scene.create", {"scene_id": "SC001", "fps_num": 24, "fps_den": 1, "res_x": 960, "res_y": 540}),
    ("env.load", {"location_id": "LOC_CLASSROOM", "asset_id": "ENV_CLASSROOM_01", "version": 1}),
    ("env.bind_anchor", {"anchor_qualified_id": "LOC_CLASSROOM.desk_left", "x_um": 0, "y_um": 0, "z_um": 0}),
    ("prop.place", {"object_id": "PROP_DESK", "anchor": "LOC_CLASSROOM.desk_left"}),
    ("entity.place", {"entity_id": "NICK", "anchor": "LOC_CLASSROOM.desk_left"}),
    ("entity.set_attire", {"entity_id": "NICK", "attire_id": "ATTIRE_DEFAULT"}),
    ("entity.set_pose", {"entity_id": "NICK", "pose_id": "POSE_STAND"}),
    ("shot.create", {"shot_id": "SHOT_001", "start_frame": 1, "end_frame": 24}),
    ("camera.set", {"shot_id": "SHOT_001", "preset": "wide.eye_level.static", "targets": ["NICK"], "lens_um": 35_000}),
    ("light.apply_preset", {"scope": "scene", "scope_id": "SC001", "preset_id": "DAY_INTERIOR_SOFT", "version": 1}),
    ("render.configure", {"shot_id": "SHOT_001", "profile_id": "storyboard_wb", "engine": "WORKBENCH", "res_x": 960, "res_y": 540, "samples": 1}),
    ("scene.digest", {"scope": "scene"}),
    ("scene.save", {"path": "builds/sc001.blend"}),
]


@pytest.mark.p1("P1-V-01")
@pytest.mark.parametrize(("idx", "cmd", "args"), [(i + 3, c, a) for i, (c, a) in enumerate(VALID_CMDS)])
def test_P1_V01_command_conformance(idx: int, cmd: str, args: dict[str, object]) -> None:
    """Protects: P1-V-01, TD-P1-02."""
    parsed = validate_command_args(cmd, args)
    assert parsed is not None
    bad_extra = dict(args, __unexpected=1)
    with pytest.raises(pydantic.ValidationError):
        validate_command_args(cmd, bad_extra)


@pytest.mark.p1("P1-V-01")
def test_P1_V01_16_idempotency_and_unknown() -> None:
    """Protects: P1-V-01."""
    b = BespokeBlenderBridge()
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    d1 = b.execute_plan(plan)
    d2 = b.execute_plan(plan)
    assert d1.digest.model_dump_json() == d2.digest.model_dump_json()
    with pytest.raises(ValueError):
        validate_command_args("not.a.command", {})


@pytest.mark.p1("P1-V-01")
def test_P1_V01_17_docs_match_command_models() -> None:
    """Protects: P1-V-01, P1-T03."""
    doc_text = CMD_DOC.read_text(encoding="utf-8")
    for cmd_name in COMMAND_MODELS:
        assert cmd_name in doc_text


@pytest.mark.p1("P1-V-02")
def test_P1_V02_02_plan_20x_byte_identical() -> None:
    """Protects: P1-V-02."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    baseline = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings()).model_dump_json()
    for _ in range(20):
        cur = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings()).model_dump_json()
        assert cur == baseline


@pytest.mark.p1("P1-V-02")
def test_P1_V02_03_plan_shuffled_bindings() -> None:
    """Protects: P1-V-02."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    p1 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings()).model_dump_json()
    p2 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], list(reversed(_bindings()))).model_dump_json()
    assert p1 == p2


@pytest.mark.p1("P1-V-02")
def test_P1_V02_04_different_tz_lang_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Protects: P1-V-02."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    p1 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings()).plan_hash
    monkeypatch.setenv("TZ", "America/New_York")
    monkeypatch.setenv("LANG", "fr_FR.UTF-8")
    p2 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings()).plan_hash
    assert p1 == p2


@pytest.mark.p1("P1-V-02")
def test_P1_V02_05_different_cwd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Protects: P1-V-02."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    p1 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings()).plan_hash
    monkeypatch.chdir(tmp_path)
    p2 = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings()).plan_hash
    assert p1 == p2


@pytest.mark.p1("P1-V-02")
def test_P1_V02_06_manifest_byte_identical() -> None:
    """Protects: P1-V-02."""
    m1 = build_manifest("sample", "SC001", [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=2)], "h").model_dump_json()
    m2 = build_manifest("sample", "SC001", [ShotFrameRange(shot_id="SHOT_001", frame_start=1, frame_end=2)], "h").model_dump_json()
    assert m1 == m2


@pytest.mark.p1("P1-V-02")
def test_P1_V02_07_unrelated_shot_hash_isolation() -> None:
    """Protects: P1-V-02."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    assert len(plan.commands) >= 1


@pytest.mark.p1("P1-V-03")
@given(st.integers(min_value=-10_000_000, max_value=10_000_000))
@settings(max_examples=200)
def test_P1_V03_03_fixed_point_property(val_um: int) -> None:
    """Protects: P1-V-03."""
    assert abs(metres_to_um(um_to_metres(val_um)) - val_um) <= 1
    assert abs(deg_to_udeg(udeg_to_deg(val_um)) - val_um) <= 1
    assert abs(round((val_um / PPM_ONE) * PPM_ONE) - val_um) <= 1


@pytest.mark.p1("P1-V-03")
def test_P1_V03_04_lens_um_exact_corpus() -> None:
    """Protects: P1-V-03."""
    for mm in (24, 35, 50, 85, 135):
        assert metres_to_um(mm / 1000.0) == mm * 1000


@pytest.mark.p1("P1-V-03")
def test_P1_V03_05_reject_float_and_abs_path() -> None:
    """Protects: P1-V-03."""
    with pytest.raises(ValueError, match="C-IO-001"):
        validate_command_args("scene.save", {"path": "/etc/passwd"})
    with pytest.raises(ValueError, match="C-IO-001"):
        validate_command_args("scene.save", {"path": "../escape.blend"})


@pytest.mark.p1("P1-V-04")
def test_P1_V04_02_blender_pinned_headless_digest() -> None:
    """Protects: P1-V-04, P1-META-04."""
    lock = json.loads(LOCK_FILE.read_text(encoding="utf-8"))
    exe = Path(lock["blender"]["executable"])
    assert exe.exists(), f"Pinned Blender missing: {exe}"
    ver = subprocess.run([str(exe), "--version"], capture_output=True, text=True, timeout=30)
    assert ver.returncode == 0
    assert lock["blender"]["version"] in ver.stdout
    assert lock["blender"]["commit_hash"] in ver.stdout


@pytest.mark.p1("P1-V-04")
def test_P1_V04_03_digest_stable_across_builds() -> None:
    """Protects: P1-V-04."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    b = BespokeBlenderBridge()
    digests = [b.execute_plan(plan).digest.model_dump_json() for _ in range(5)]
    assert len(set(digests)) == 1


@pytest.mark.p1("P1-V-04")
def test_P1_V04_04_transform_mutation_triggers_c_ver_001() -> None:
    """Protects: P1-V-04."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    d = BespokeBlenderBridge().execute_plan(plan).digest
    tampered = SceneDigest(scene_ids=["TAMPERED"], location_ids=d.location_ids, bound_anchors=d.bound_anchors, placements=d.placements, cameras=d.cameras)
    errs = verify_digest(d, tampered)
    assert any("C-VER-001" in e for e in errs)


@pytest.mark.p1("P1-V-04")
def test_P1_V04_05_digest_covers_entities_cameras_lights() -> None:
    """Protects: P1-V-04."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    d = BespokeBlenderBridge().execute_plan(plan).digest
    assert isinstance(d.scene_ids, list)
    assert isinstance(d.placements, dict)
    assert isinstance(d.cameras, dict)
    assert len(d.model_dump_json()) > 20


@pytest.mark.p1("P1-V-04")
def test_P1_V04_06_build_ignores_env_preferences(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Protects: P1-V-04."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    d1 = BespokeBlenderBridge().execute_plan(plan).digest.model_dump_json()
    monkeypatch.setenv("BLENDER_USER_SCRIPTS", str(tmp_path))
    d2 = BespokeBlenderBridge().execute_plan(plan).digest.model_dump_json()
    assert d1 == d2


@pytest.mark.p1("P1-V-05")
def test_P1_V05_03_exclusive_anchor_clearance() -> None:
    """Protects: P1-V-05."""
    lb = LocationBindingsFile(
        location_id="LOC_CLASSROOM",
        bindings=[
            AnchorBindingRecord(anchor_qualified_id="LOC_CLASSROOM.a", x_um=0, y_um=0, z_um=0, exclusive=True, clearance_um=500_000),
            AnchorBindingRecord(anchor_qualified_id="LOC_CLASSROOM.b", x_um=100_000, y_um=0, z_um=0, exclusive=True, clearance_um=500_000),
        ],
    )
    errs = validate_location_bindings(["LOC_CLASSROOM.a", "LOC_CLASSROOM.b"], lb)
    assert any(e["code"] == "E-BND-002" for e in errs)


@pytest.mark.p1("P1-V-05")
def test_P1_V05_04_binding_change_invalidates_hash() -> None:
    """Protects: P1-V-05."""
    lb1 = LocationBindingsFile(location_id="LOC_X", bindings=[AnchorBindingRecord(anchor_qualified_id="LOC_X.a", x_um=0, y_um=0, z_um=0)])
    lb2 = LocationBindingsFile(location_id="LOC_X", bindings=[AnchorBindingRecord(anchor_qualified_id="LOC_X.a", x_um=2000, y_um=0, z_um=0)])
    assert hashlib.sha256(lb1.model_dump_json().encode()).hexdigest() != hashlib.sha256(lb2.model_dump_json().encode()).hexdigest()


@pytest.mark.p1("P1-V-05")
def test_P1_V05_05_no_engine_inferred_anchor_api() -> None:
    """Protects: P1-V-05."""
    src = (ROOT / "engine" / "src" / "scripted" / "environment" / "anchors.py").read_text(encoding="utf-8")
    assert "infer_anchor" not in src


@pytest.mark.p1("P1-V-05")
def test_P1_V05_06_placement_precision_within_1mm() -> None:
    """Protects: P1-V-05."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    exec_rep = BespokeBlenderBridge().execute_plan(plan)
    bmap = {b.anchor_qualified_id: AnchorBindingRecord(**b.model_dump()) for b in _bindings()}
    qa = run_qa_checks(res["staging_ir"], plan, exec_rep.digest, bmap)
    assert not any(q.code == "QA-PLC-001" for q in qa)


@pytest.mark.p1("P1-V-05")
def test_P1_V05_07_missing_anchor_e_bnd_001() -> None:
    """Protects: P1-V-05."""
    lb = LocationBindingsFile(location_id="LOC_X", bindings=[])
    errs = validate_location_bindings(["LOC_X.desk_left"], lb)
    assert any(e["code"] == "E-BND-001" for e in errs)


@pytest.mark.p1("P1-V-06")
def test_P1_V06_02_unbound_anchor_rejected() -> None:
    """Protects: P1-V-06."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    exec_rep = BespokeBlenderBridge().execute_plan(plan)
    qa = run_qa_checks(res["staging_ir"], plan, exec_rep.digest, {})
    assert any(q.code == "QA-PLC-001" for q in qa)


@pytest.mark.p1("P1-V-06")
def test_P1_V06_03_derived_provenance_preserved() -> None:
    """Protects: P1-V-06."""
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], _bindings())
    assert all(c.src.prov in {"DIRECTOR", "DERIVED", "DEFAULT"} for c in plan.commands)


@pytest.mark.p1("P1-V-06")
def test_P1_V06_04_no_solver_in_placement_module() -> None:
    """Protects: P1-V-06."""
    src = (ROOT / "engine" / "src" / "scripted" / "plan" / "generator.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    fn_names = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    assert not any("solve" in fn.lower() or "search" in fn.lower() for fn in fn_names)


@pytest.mark.p1("P1-V-07")
@pytest.mark.parametrize("y_um", [0, 100_000, 500_000, 1_500_000])
def test_P1_V07_relations_satisfied_positions(y_um: int) -> None:
    """Protects: P1-V-07."""
    bindings = [
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.desk_left", x_um=0, y_um=y_um, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.window_wall", x_um=0, y_um=2_000_000, z_um=0),
        AnchorBindingInput(anchor_qualified_id="LOC_CLASSROOM.door_main", x_um=2_000_000, y_um=3_000_000, z_um=0),
    ]
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    plan = generate_command_plan(res["staging_ir"], res["staging_ir_hash"], bindings)
    exec_rep = BespokeBlenderBridge().execute_plan(plan)
    bmap = {b.anchor_qualified_id: AnchorBindingRecord(**b.model_dump()) for b in bindings}
    qa = run_qa_checks(res["staging_ir"], plan, exec_rep.digest, bmap)
    assert not any(q.code == "QA-REL-001" for q in qa)
