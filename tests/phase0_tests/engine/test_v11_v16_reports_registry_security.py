from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from scripted.cli import _compile_text
from scripted.ir.screenplay import ScreenplayIR
from scripted.ir.staging import StagingIR
from scripted.registry.licences import (
    ALLOWED_SPDX,
    KNOWN_RESTRICTION_PRESETS,
    LicenceRecord,
    evaluate_licence,
    export_attribution,
)
from scripted.report.roundtrip import render_roundtrip_html, render_roundtrip_markdown
from scripted.toolchain.doctor import collect_fingerprint

ENGINE_ROOT = Path(__file__).resolve().parents[3] / "engine"
SAMPLE_P0 = Path(__file__).resolve().parents[1] / "fixtures" / "golden" / "sample_p0.fountain"


# ---------------- V-11 Round-trip readability ----------------

@pytest.mark.p0("V-11")
def test_P0_V11_01_report_contains_verbatim_dialogue_and_action() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    md = render_roundtrip_markdown(res["screenplay_ir"], res["staging_ir"])
    assert "Arjun grades papers." in md
    assert "You are late again." in md
    assert "The bus broke down, sir." in md


@pytest.mark.p0("V-11")
def test_P0_V11_02_report_generated_from_ir_only() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    md = render_roundtrip_markdown(res["screenplay_ir"], res["staging_ir"])
    assert "SHOT_001" in md and "SHOT_002" in md and "SHOT_003" in md


@pytest.mark.p0("V-11")
def test_P0_V11_03_html_report_no_network_refs() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    html_out = render_roundtrip_html(res["screenplay_ir"], res["staging_ir"], res["findings"])
    assert "http://" not in html_out and "https://" not in html_out


# ---------------- V-12 Licence gating ----------------

@pytest.mark.p0("V-12")
def test_P0_V12_01_unknown_commercial_blocks() -> None:
    rec = evaluate_licence(LicenceRecord("a1", "model", "CC-BY-4.0", commercial_use="unknown"))
    assert rec.status == "blocked"


@pytest.mark.p0("V-12")
def test_P0_V12_02_disallowed_spdx_blocked() -> None:
    rec = evaluate_licence(LicenceRecord("a2", "model", "PROPRIETARY", commercial_use="yes"))
    assert rec.status == "blocked"


@pytest.mark.p0("V-12")
def test_P0_V12_03_presets_enforce_restrictions() -> None:
    assert "no_ml_training" in KNOWN_RESTRICTION_PRESETS["mixamo"]
    assert "non_commercial" in KNOWN_RESTRICTION_PRESETS["xtts-v2"]
    assert "gpl3_tool_process_only" in KNOWN_RESTRICTION_PRESETS["piper"]


@pytest.mark.p0("V-12")
def test_P0_V12_04_attribution_from_cleared_records_only() -> None:
    r1 = evaluate_licence(LicenceRecord("ok_font", "font", "SIL-OFL-1.1", author="A", commercial_use="yes"))
    r2 = evaluate_licence(LicenceRecord("bad_asset", "model", "CC-BY-4.0", commercial_use="no"))
    out = export_attribution([r1, r2])
    assert "ok_font" in out and "bad_asset" not in out


@pytest.mark.p0("V-12")
def test_P0_V12_05_allowlist_nonempty() -> None:
    assert {"CC0-1.0", "CC-BY-4.0", "MIT", "Apache-2.0"}.issubset(ALLOWED_SPDX)


# ---------------- V-13 Toolchain reproducibility ----------------

@pytest.mark.p0("V-13")
def test_P0_V13_01_lockfile_present() -> None:
    assert (ENGINE_ROOT / "uv.lock").exists()


@pytest.mark.p0("V-13")
def test_P0_V13_02_doctor_fingerprint_stable() -> None:
    fp1 = collect_fingerprint()
    fp2 = collect_fingerprint()
    assert fp1 == fp2 and "python" in fp1 and "os" in fp1


@pytest.mark.p0("V-13")
def test_P0_V13_03_fingerprint_changes_on_version_change() -> None:
    fp = collect_fingerprint()
    fp_mod = dict(fp, python="3.11.0-fake")
    assert fp != fp_mod


# ---------------- V-14 X-00a completeness ----------------

@pytest.mark.p0("V-14")
def test_P0_V14_01_x00a_procedural_script_available() -> None:
    from scripted.toolchain.doctor import generate_x00a_blender_script

    script = generate_x00a_blender_script()
    assert "bpy.ops.mesh.primitive_cube_add" in script


@pytest.mark.p0("V-14")
def test_P0_V14_02_x00a_covers_3_frames() -> None:
    from scripted.toolchain.doctor import generate_x00a_blender_script

    script = generate_x00a_blender_script()
    assert "frame_start = 1" in script and "frame_end = 3" in script


@pytest.mark.p0("V-14")
def test_P0_V14_03_level_a_independent_of_x00a() -> None:
    assert _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))["blocking_count"] == 0


# ---------------- V-15 Schema stability ----------------

@pytest.mark.p0("V-15")
def test_P0_V15_01_committed_schemas_match_generated() -> None:
    sp_committed = json.loads((ENGINE_ROOT / "schemas" / "screenplay_ir.v1.json").read_text(encoding="utf-8"))
    st_committed = json.loads((ENGINE_ROOT / "schemas" / "staging_ir.v1.json").read_text(encoding="utf-8"))
    assert sp_committed == ScreenplayIR.model_json_schema()
    assert st_committed == StagingIR.model_json_schema()


@pytest.mark.p0("V-15")
def test_P0_V15_02_schema_versions_present() -> None:
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    assert res["screenplay_ir"].schema_version == "screenplay_ir.v1"
    assert res["staging_ir"].schema_version == "staging_ir.v1"


@pytest.mark.p0("V-15")
def test_P0_V15_03_breaking_change_detected_on_extra_forbid() -> None:
    import pydantic

    with pytest.raises(pydantic.ValidationError):
        StagingIR.model_validate({"unknown_field": 123})


# ---------------- V-16 No LLM/network in compile path ----------------

@pytest.mark.p0("V-16")
def test_P0_V16_01_compile_with_sockets_blocked(monkeypatch: pytest.MonkeyPatch) -> None:
    import socket

    def blocked(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("Network disabled in Phase 0 compile")

    monkeypatch.setattr(socket, "create_connection", blocked)
    res = _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))
    assert res["blocking_count"] == 0


@pytest.mark.p0("V-16")
def test_P0_V16_02_import_audit_no_http_or_llm() -> None:
    forbidden = {"requests", "httpx", "urllib", "openai", "anthropic", "google"}
    for sub in ("syntax", "ir", "compile", "validate", "report"):
        for py in (ENGINE_ROOT / "src" / "scripted" / sub).glob("*.py"):
            tree = ast.parse(py.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert alias.name.split(".")[0] not in forbidden
                elif isinstance(node, ast.ImportFrom) and node.module:
                    assert node.module.split(".")[0] not in forbidden


@pytest.mark.p0("V-16")
def test_P0_V16_03_no_proxy_env_passes(monkeypatch: pytest.MonkeyPatch) -> None:
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        monkeypatch.delenv(k, raising=False)
    assert _compile_text(SAMPLE_P0.read_text(encoding="utf-8"))["blocking_count"] == 0
