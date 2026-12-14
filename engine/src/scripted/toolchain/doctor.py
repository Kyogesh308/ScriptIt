from __future__ import annotations

import hashlib
import locale
import platform
import shutil
import subprocess
import sys
from typing import Any


def _tool_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=5)
        return out.strip().splitlines()[0] if out.strip() else exe
    except (subprocess.SubprocessError, OSError):
        return exe


def collect_fingerprint() -> dict[str, Any]:
    blender_path = shutil.which("blender")
    blender_sha = None
    if blender_path:
        try:
            with open(blender_path, "rb") as f:
                blender_sha = hashlib.sha256(f.read()).hexdigest()
        except OSError:
            blender_sha = None

    return {
        "os": platform.platform(),
        "machine": platform.machine(),
        "python": sys.version.split()[0],
        "locale": locale.getpreferredencoding(False),
        "blender": _tool_version(["blender", "--version"]),
        "blender_sha256": blender_sha,
        "ffmpeg": _tool_version(["ffmpeg", "-version"]),
    }


def generate_x00a_blender_script() -> str:
    return '''"""Procedural X-00a Blender determinism baseline scene."""
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
bpy.ops.light.light_add(type='SUN', location=(4, -4, 6))
bpy.ops.camera.camera_add(location=(0, -6, 2), rotation=(1.35, 0, 0))
bpy.context.scene.camera = bpy.context.active_object
bpy.context.scene.render.resolution_x = 640
bpy.context.scene.render.resolution_y = 360
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 3
'''
