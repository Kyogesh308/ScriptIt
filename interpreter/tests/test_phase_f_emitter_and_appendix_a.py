from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st
from scripted.cli import _compile_text

from screenplay_interpreter.compile.fountain_emitter import emit_fountain, emit_project_yaml
from screenplay_interpreter.ir.production_ir import (
    CPIRBundle,
    CPIRCharacter,
    CPIRElementRef,
    CPIRLocation,
    CPIRScene,
    CPIRShot,
)


def _appendix_a_bundle() -> CPIRBundle:
    return CPIRBundle(
        title="Example - The Storage Unit",
        author="Writer",
        characters=[
            CPIRCharacter(id="CHR_NICK", name="Nick", cues=["NICK"], appearance="28 years old."),
            CPIRCharacter(id="CHR_VICTOR", name="Victor", cues=["VICTOR"]),
        ],
        locations=[
            CPIRLocation(
                id="LOC_STORAGE_FACILITY",
                name="Storage Facility",
                int_ext="INT.",
                description="Storage facility at night; rain on the roof.",
                anchors=[
                    {"name": "door_main", "description": "Main door."},
                    {"name": "offscreen", "description": "Off-screen position; voice only."},
                ],
            )
        ],
        scenes=[
            CPIRScene(
                id="SC001",
                heading="INT. STORAGE FACILITY - NIGHT",
                shots=[
                    CPIRShot(
                        id="SHOT_001",
                        scene_id="SC001",
                        location_id="LOC_STORAGE_FACILITY",
                        storyboard="Wide view of the facility interior; Nick leans against the closed door.",
                        named_anchors={"CHR_NICK": "door_main"},
                        camera_size="wide",
                        elements=[
                            CPIRElementRef(kind="action", text="Rain hammers the roof. NICK (28) shoves the door shut.", line_ids=["L00001"])
                        ],
                    ),
                    CPIRShot(
                        id="SHOT_002",
                        scene_id="SC001",
                        location_id="LOC_STORAGE_FACILITY",
                        storyboard="Medium shot of Nick at the door, frightened, calling out.",
                        named_anchors={"CHR_NICK": "door_main", "CHR_VICTOR": "offscreen"},
                        camera_size="medium",
                        elements=[
                            CPIRElementRef(kind="character_cue", text="NICK", line_ids=["L00002"]),
                            CPIRElementRef(kind="parenthetical", text="(terrified)", line_ids=["L00003"]),
                            CPIRElementRef(kind="dialogue", text="Hello? Is anyone here?", line_ids=["L00004"]),
                            CPIRElementRef(kind="character_cue", text="VICTOR (O.S.)", line_ids=["L00005"]),
                            CPIRElementRef(kind="dialogue", text="Stay where you are.", line_ids=["L00006"]),
                            CPIRElementRef(kind="transition", text="CUT TO:", line_ids=["L00007"]),
                        ],
                    ),
                ],
            )
        ],
    )


def test_phase_f_appendix_a_compiles_zero_blocking_in_engine() -> None:
    bundle = _appendix_a_bundle()
    fountain = emit_fountain(bundle)
    yml = emit_project_yaml(bundle, strict_mode=True)
    res = _compile_text(fountain, yml, "example.fountain")
    blocking = [f for f in res["findings"] if f.severity == "E"]
    assert blocking == [], f"Unexpected blocking findings: {blocking}"
    assert len(res["screenplay_ir"].scenes) == 1
    assert len(res["screenplay_ir"].dialogue) == 2


@given(st.text(min_size=1, max_size=40))
@settings(max_examples=30)
def test_phase_f_emitter_pure_function(title: str) -> None:
    b = CPIRBundle(title=title)
    assert emit_fountain(b) == emit_fountain(b)
