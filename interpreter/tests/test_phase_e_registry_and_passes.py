from __future__ import annotations

from screenplay_interpreter.continuity.ledger import ContinuityLedger
from screenplay_interpreter.ir.pass_schemas import Pass1Result, Pass2Result, Pass2ShotSpec
from screenplay_interpreter.registry.id_ledger import IDLedger


def test_phase_e_id_ledger_and_continuity_ledger() -> None:
    ledger = IDLedger()
    c1 = ledger.get_or_create_chr("NICK (V.O.)")
    c2 = ledger.get_or_create_chr("NICK")
    assert c1 == c2 == "CHR_NICK"
    assert ledger.get_or_create_loc("INT. STORAGE FACILITY - NIGHT") == "LOC_STORAGE_FACILITY"
    assert ledger.next_shot_id() == "SHOT_001"

    cont = ContinuityLedger()
    cont.update_entity("CHR_NICK", "LOC_STORAGE_FACILITY", held_props=["OBJ_FLASHLIGHT"])
    assert cont.entities["CHR_NICK"].held_props == ["OBJ_FLASHLIGHT"]


def test_phase_e_pass_schemas() -> None:
    p1 = Pass1Result(scene_id="SC001", location_id="LOC_STORAGE_FACILITY", present_characters=["CHR_NICK"], offscreen_characters=["CHR_VICTOR"])
    p2 = Pass2Result(
        scene_id="SC001",
        shots=[Pass2ShotSpec(shot_id="SHOT_001", storyboard="Wide view.", line_ids=["L00001"], named_anchors={"CHR_NICK": "door_main"}, camera_size="wide")],
    )
    assert p1.scene_id == p2.scene_id == "SC001"
