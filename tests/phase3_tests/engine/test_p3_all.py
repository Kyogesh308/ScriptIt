from __future__ import annotations

import ast
from pathlib import Path

from scripted.camera.moves import build_camera_move
from scripted.command_api.schemas import validate_command_args
from scripted.continuity.state import EntityShotState, ShotBoundaryState, validate_continuity
from scripted.interaction.targets import evaluate_interaction
from scripted.invalidation.impact import compute_impact
from scripted.locomotion.synth import synthesise_locomotion
from scripted.motion_kit.schema import CORE_MOTION_CLIPS
from scripted.pathing.astar import plan_integer_astar
from scripted.rig.conventions import RigConventionsSpec
from scripted.timeline.compose import TimelineEvent, compose_shot_timeline
from scripted.walkmap.build import WalkableGrid

ROOT = Path(__file__).resolve().parents[3]


def test_P3_V01_01_motion_kit_and_rig_conventions() -> None:
    assert len(CORE_MOTION_CLIPS) == 10
    assert all(c.licence_record == "LIC-0201" for c in CORE_MOTION_CLIPS.values())
    rig = RigConventionsSpec()
    assert rig.retargeting_ready and "pelvis" in rig.required_bones


def test_P3_V02_01_astar_deterministic_and_obstacles() -> None:
    grid = WalkableGrid(width_cells=10, height_cells=10, blocked_cells={(2, 2), (2, 3)})
    p1 = plan_integer_astar(grid, (0, 0), (5, 5))
    p2 = plan_integer_astar(grid, (0, 0), (5, 5))
    assert p1.path_hash == p2.path_hash and len(p1.waypoints_um) >= 2
    blocked = plan_integer_astar(grid, (0, 0), (2, 2))
    assert any("E-PTH-001" in e for e in blocked.errors)


def test_P3_V03_01_locomotion_speed_limit_and_non_vacuity() -> None:
    grid = WalkableGrid(width_cells=6, height_cells=6)
    path = plan_integer_astar(grid, (0, 0), (4, 0))
    ok = synthesise_locomotion("NICK", path, speed_ppm=1_000_000)
    assert ok.errors == [] and ok.duration_ms > 0
    bad = synthesise_locomotion("NICK", path, speed_ppm=1_500_000)
    assert any("E-LOC-001" in e for e in bad.errors)


def test_P3_V05_01_interaction_contact_and_penetration() -> None:
    ok = evaluate_interaction("sit", "NICK", "ANC_CHAIR", contact_error_um=2_000, penetration_um=0)
    assert ok.errors == []
    bad = evaluate_interaction("pick_up", "NICK", "PROP_CUP", contact_error_um=25_000, penetration_um=500)
    assert any("MOT-003" in e for e in bad.errors) and any("MOT-002" in e for e in bad.errors)


def test_P3_V10_01_camera_moves_deterministic_and_faults() -> None:
    c1 = build_camera_move("S1", "dolly", 2000)
    c2 = build_camera_move("S1", "dolly", 2000)
    assert c1.track_hash == c2.track_hash and c1.errors == []
    bad = build_camera_move("S1", "pan", 2000, framing_ok=False, clearance_ok=False)
    assert any("CAM-004" in e for e in bad.errors) and any("CAM-005" in e for e in bad.errors)


def test_P3_V11_01_timeline_composition() -> None:
    ok = compose_shot_timeline("S1", 2000, [TimelineEvent(layer="body", start_ms=0, end_ms=1500, ref_id="TR_1")])
    assert ok.errors == []
    bad = compose_shot_timeline("S1", 1000, [TimelineEvent(layer="body", start_ms=0, end_ms=1500, ref_id="TR_1")])
    assert any("TML-001" in e for e in bad.errors)


def test_P3_V12_01_continuity_catches_seeded_faults() -> None:
    s1 = ShotBoundaryState(shot_id="S1", entities={"NICK": EntityShotState(entity_id="NICK", pos_um=(0, 0, 0), posture="sit", left_hand_prop="CUP")}, doors_open_ppm={"DOOR_1": 0})
    s2 = ShotBoundaryState(shot_id="S2", entities={"NICK": EntityShotState(entity_id="NICK", pos_um=(1_000_000, 0, 0), posture="stand", left_hand_prop="", attire_id="ALT")}, doors_open_ppm={"DOOR_1": 1_000_000})
    codes = {f["code"] for f in validate_continuity(s1, s2)}
    assert {"CON-001", "CON-002", "CON-003", "CON-004", "CON-005"} <= codes


def test_P3_V13_01_revision_invalidation_exact_sets() -> None:
    imp = compute_impact("dialogue_line", "LN_001")
    assert imp.voided_approvals == ["G5"]
    assert "LN_001.audio" in imp.invalidated_artefacts


def test_P3_V15_01_command_api_v3_schemas() -> None:
    assert validate_command_args("motion.play_clip", {"entity_id": "NICK", "clip_id": "MK_WALK_FWD_NORMAL_V1", "start_ms": 0})
    assert validate_command_args("motion.walk_path", {"entity_id": "NICK", "path_hash": "h", "start_ms": 0})
    assert validate_command_args("interact.sit", {"entity_id": "NICK", "anchor_id": "ANC_1", "start_ms": 0})
    assert validate_command_args("interact.pick_up", {"entity_id": "NICK", "prop_id": "P1", "socket": "hand_R", "target_id": "ANC_1", "start_ms": 0})
    assert validate_command_args("interact.door", {"entity_id": "NICK", "door_id": "D1", "state": "open", "start_ms": 0})
    assert validate_command_args("camera.move", {"shot_id": "S1", "preset": "dolly", "start_ms": 0, "duration_ms": 1000})
    assert validate_command_args("timeline.verify", {"shot_id": "S1"})


def test_P3_V23_01_no_llm_or_network_in_phase3_modules() -> None:
    forbidden = {"requests", "httpx", "urllib", "openai", "anthropic", "google"}
    src_root = ROOT / "engine" / "src" / "scripted"
    for sub in ("motion_kit", "walkmap", "pathing", "locomotion", "interaction", "timeline", "continuity", "invalidation"):
        for py in (src_root / sub).glob("*.py"):
            tree = ast.parse(py.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert alias.name.split(".")[0] not in forbidden
                elif isinstance(node, ast.ImportFrom) and node.module:
                    assert node.module.split(".")[0] not in forbidden
