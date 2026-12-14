from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class LookDevPreset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    preset_id: str
    version: int = 1
    lighting_rig: str
    atmosphere_mist: bool = True
    dof_enabled: bool = True
    engine_storyboard: str = "WORKBENCH"
    engine_final: str = "EEVEE"


LOOKDEV_PRESETS: dict[str, LookDevPreset] = {
    "window_key_interior": LookDevPreset(
        preset_id="window_key_interior",
        lighting_rig="Sun key through window + soft interior bounce",
    ),
    "practical_lamp": LookDevPreset(
        preset_id="practical_lamp",
        lighting_rig="Warm point practical + cool ambient fill",
    ),
    "overcast_exterior": LookDevPreset(
        preset_id="overcast_exterior",
        lighting_rig="Diffuse sky dome + soft ground bounce",
    ),
}


class BenchmarkFrameRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    frame_hash: str
    shot_id: str
    approved_by: str = ""
    seconds_per_frame_rp_local_a: int | None = None
    peak_vram_mb: int | None = None


class VisualContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract_version: int = 1
    benchmark_frames: list[BenchmarkFrameRecord] = Field(default_factory=list)
    lighting_preset: str = "window_key_interior@v1"
    storyboard_engine: str = "WORKBENCH"
    final_engine: str = "EEVEE"  # D-018 candidate default, decided by X-01a
    res_x: int = 1920
    res_y: int = 1080
    fps_num: int = 24
    fps_den: int = 1
    foreground_midground_background: bool = True
    atmosphere_present: bool = True
    scale_cues_present: bool = True
    lighting_consistent: bool = True
