from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical

JobState = Literal[
    "created",
    "packaged",
    "preflighted",
    "submitted",
    "running",
    "output-ready",
    "fetched",
    "validated",
    "accepted",
    "failed",
    "cancelled",
]


class ShotFrameRange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    shot_id: str
    frame_start: int = Field(ge=1)
    frame_end: int = Field(ge=1)


class ManifestAssetRef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    rel_path: str
    sha256: str
    licence_record: str


class RenderJobManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    manifest_version: int = 1
    job_key: str
    project: str
    scene: str
    shots: list[ShotFrameRange] = Field(default_factory=list)
    command_plan_hash: str
    assets: list[ManifestAssetRef] = Field(default_factory=list)
    blender_version: str
    render_profile: str = "RP-LOCAL-A.storyboard.v1"
    engine: Literal["WORKBENCH", "EEVEE", "CYCLES"] = "WORKBENCH"
    samples: int = Field(default=16, ge=1)
    seed: int = Field(default=1, ge=0)
    res_x: int = Field(default=960, ge=64)
    res_y: int = Field(default=540, ge=64)
    fps_num: int = 24
    fps_den: int = 1
    output_format: Literal["PNG", "EXR"] = "PNG"
    min_vram_mb: int = 2048
    ram_mb: int = 4096
    disk_mb: int = 1024
    network_required: bool = False


def build_manifest(
    project: str,
    scene: str,
    shots: list[ShotFrameRange],
    command_plan_hash: str,
    blender_version: str = "4.2.0",
    assets: list[ManifestAssetRef] | None = None,
    engine: Literal["WORKBENCH", "EEVEE", "CYCLES"] = "WORKBENCH",
) -> RenderJobManifest:
    key_payload = {
        "project": project,
        "scene": scene,
        "shots": [s.model_dump(mode="json") for s in shots],
        "plan": command_plan_hash,
        "engine": engine,
    }
    job_key = sha256_canonical(key_payload)
    return RenderJobManifest(
        job_key=job_key,
        project=project,
        scene=scene,
        shots=shots,
        command_plan_hash=command_plan_hash,
        assets=assets or [],
        blender_version=blender_version,
        engine=engine,
    )


def preflight_manifest(
    manifest: RenderJobManifest,
    available_vram_mb: int = 4096,
    available_disk_mb: int = 20480,
    expected_blender_version: str | None = None,
) -> list[str]:
    """REQ-RB-06 portability and resource preflight checks."""
    errors: list[str] = []
    if manifest.network_required:
        errors.append("RB-01: Render manifest must not require network.")
    if manifest.min_vram_mb > available_vram_mb:
        errors.append(f"RB-02: Required VRAM {manifest.min_vram_mb}MB exceeds available {available_vram_mb}MB.")
    if manifest.disk_mb > available_disk_mb:
        errors.append(f"RB-03: Required disk {manifest.disk_mb}MB exceeds available {available_disk_mb}MB.")
    if expected_blender_version and manifest.blender_version != expected_blender_version:
        errors.append(f"RB-04: Blender version mismatch ({manifest.blender_version} != {expected_blender_version}).")

    seen_lower: set[str] = set()
    for asset in manifest.assets:
        p = asset.rel_path
        if p.startswith(("/", "\\")) or ":" in p or ".." in p:
            errors.append(f"RB-05: Asset path '{p}' is absolute or escapes bundle.")
        if not asset.licence_record:
            errors.append(f"RB-06: Asset '{asset.id}' missing licence_record.")
        low = p.lower()
        if low in seen_lower:
            errors.append(f"RB-07: Case-insensitive path clash for '{p}'.")
        seen_lower.add(low)

    return errors


class LocalRenderBackend:
    """Idempotent, resumable local Render Job backend (PRD §7.8.2)."""

    def __init__(self, out_root: Path) -> None:
        self.out_root = out_root
        self.jobs: dict[str, dict[str, object]] = {}

    def capabilities(self) -> dict[str, object]:
        return {
            "backend": "local",
            "engines": ["WORKBENCH", "EEVEE", "CYCLES"],
            "max_vram_mb": 4096,
            "supports_resume": True,
        }

    def preflight(self, manifest: RenderJobManifest) -> list[str]:
        return preflight_manifest(manifest)

    def submit(self, manifest: RenderJobManifest, fail_after_frame: int | None = None) -> str:
        # Idempotent on manifest.job_key
        if manifest.job_key in self.jobs and self.jobs[manifest.job_key]["state"] == "accepted":
            return manifest.job_key

        errs = self.preflight(manifest)
        if errs:
            self.jobs[manifest.job_key] = {"state": "failed", "errors": errs, "rendered": 0}
            return manifest.job_key

        rendered_now = 0
        ext = "exr" if manifest.output_format == "EXR" else "png"
        for sh in manifest.shots:
            shot_dir = self.out_root / "renders" / sh.shot_id
            shot_dir.mkdir(parents=True, exist_ok=True)
            for fnum in range(sh.frame_start, sh.frame_end + 1):
                frame_path = shot_dir / f"frame_{fnum:04d}.{ext}"
                if frame_path.exists() and frame_path.stat().st_size > 0:
                    continue  # Resume: skip existing valid frames (X-04a)
                if fail_after_frame is not None and rendered_now >= fail_after_frame:
                    self.jobs[manifest.job_key] = {
                        "state": "failed",
                        "errors": ["Simulated interruption"],
                        "rendered": rendered_now,
                    }
                    return manifest.job_key
                frame_path.write_bytes(f"SCRIPTED_FRAME:{manifest.job_key}:{sh.shot_id}:{fnum}".encode())
                rendered_now += 1

        post_errs = self.postflight_validate(manifest)
        state: JobState = "failed" if post_errs else "accepted"
        self.jobs[manifest.job_key] = {"state": state, "errors": post_errs, "rendered": rendered_now}
        return manifest.job_key

    def status(self, job_key: str) -> dict[str, object]:
        return self.jobs.get(job_key, {"state": "unknown", "errors": []})

    def cancel(self, job_key: str) -> None:
        if job_key in self.jobs:
            self.jobs[job_key]["state"] = "cancelled"

    def postflight_validate(self, manifest: RenderJobManifest) -> list[str]:
        """REQ-RB-07 post-flight output validation."""
        errors: list[str] = []
        ext = "exr" if manifest.output_format == "EXR" else "png"
        for sh in manifest.shots:
            shot_dir = self.out_root / "renders" / sh.shot_id
            for fnum in range(sh.frame_start, sh.frame_end + 1):
                fp = shot_dir / f"frame_{fnum:04d}.{ext}"
                if not fp.exists() or fp.stat().st_size == 0:
                    errors.append(f"POST-01: Missing or empty frame {fp.name} for {sh.shot_id}.")
        return errors
