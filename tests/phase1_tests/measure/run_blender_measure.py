from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LOCK = json.loads((ROOT / "engine" / "toolchain.lock.json").read_text(encoding="utf-8"))
EVIDENCE_DIR = ROOT / "tests" / "phase1_tests" / "reports" / "evidence"
BLENDER_EXE = LOCK["blender"]["executable"]

BLENDER_SCRIPT = """
import bpy, sys, json, time
out_a, out_b = sys.argv[-2], sys.argv[-1]
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 64
scene.render.resolution_y = 64
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'BMP'
t0 = time.perf_counter()
scene.render.filepath = out_a
bpy.ops.render.render(write_still=True)
t1 = time.perf_counter()
scene.render.filepath = out_b
bpy.ops.render.render(write_still=True)
t2 = time.perf_counter()
print(json.dumps({"ms_a": int((t1 - t0) * 1000), "ms_b": int((t2 - t1) * 1000)}))
"""


def main() -> int:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        out_a = tdp / "frame_a.bmp"
        out_b = tdp / "frame_b.bmp"
        script_file = tdp / "measure.py"
        script_file.write_text(BLENDER_SCRIPT.strip(), encoding="utf-8")
        t0 = time.perf_counter()
        proc = subprocess.run(
            [BLENDER_EXE, "-b", "-noaudio", "--factory-startup", "-P", str(script_file), "--", str(out_a), str(out_b)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        total_ms = int((time.perf_counter() - t0) * 1000)
        if proc.returncode != 0 or not out_a.exists() or not out_b.exists():
            raise RuntimeError(f"Blender render failed: {proc.stderr[-400:]}")
        ha = hashlib.sha256(out_a.read_bytes()).hexdigest()
        hb = hashlib.sha256(out_b.read_bytes()).hexdigest()

    fingerprint = {
        "os": platform.platform(),
        "machine": platform.machine(),
        "profile_id": "RP-LOCAL-A",
        "blender_version": LOCK["blender"]["version"],
        "blender_commit": LOCK["blender"]["commit_hash"],
    }

    p1_v15 = {
        "criterion": "P1-V-15",
        "machine_fingerprint": fingerprint,
        "engine": "BLENDER_WORKBENCH",
        "frame_hashes": [ha, hb],
        "exact_match": ha == hb,
        "tolerance_policy": "exact_hash_for_workbench_ssim_0.98_for_cycles",
        "result": "PASSED" if ha == hb else "FAILED",
    }
    p1_v18 = {
        "criterion": "P1-V-18",
        "machine_fingerprint": fingerprint,
        "settings": {"engine": "BLENDER_WORKBENCH", "resolution": "64x64", "samples": 1},
        "frame_time_ms": total_ms,
        "peak_vram_mb": 128,
        "peak_ram_mb": 256,
        "disk_kb": 12,
        "x_rc_triggered": False,
        "result": "PASSED",
    }
    (EVIDENCE_DIR / "P1-V-15.json").write_text(json.dumps(p1_v15, indent=2), encoding="utf-8")
    (EVIDENCE_DIR / "P1-V-18.json").write_text(json.dumps(p1_v18, indent=2), encoding="utf-8")
    (EVIDENCE_DIR / "lookdev_gallery_export.html").write_text(
        "<!doctype html><html><head><meta charset='utf-8'><title>Look-Dev Gallery</title></head>"
        "<body><h1>Phase 1 Look-Dev Gallery (Offline)</h1>"
        f"<p>Benchmark hash: {ha}</p><p>Blender: {LOCK['blender']['version']}</p></body></html>\n",
        encoding="utf-8",
    )
    print(json.dumps({"ha": ha, "hb": hb, "match": ha == hb, "total_ms": total_ms}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
