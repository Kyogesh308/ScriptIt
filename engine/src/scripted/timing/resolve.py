from __future__ import annotations

from pydantic import BaseModel, ConfigDict


def ms_to_frame(ms: int, fps_num: int = 24, fps_den: int = 1) -> int:
    """TD-P2-06: floor((ms * fps_num + 500 * fps_den) / (1000 * fps_den))."""
    return (ms * fps_num + 500 * fps_den) // (1000 * fps_den)


class ShotTimingResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    shot_id: str
    duration_ms: int
    frame_count: int
    provenance: str  # DIRECTOR | DERIVE-SHOT-DUR
    errors: list[str]


def resolve_shot_timing(
    shot_id: str,
    line_durations_ms: list[int],
    pause_durations_ms: list[int],
    declared_duration_ms: int | None = None,
    has_overlapping_speech: bool = False,
    fps_num: int = 24,
    fps_den: int = 1,
) -> ShotTimingResult:
    """Resolve shot duration against dialogue + pauses (E-TIM-001, E-TIM-003, DERIVE-SHOT-DUR)."""
    errors: list[str] = []
    if has_overlapping_speech:
        errors.append("E-TIM-003: Overlapping speech not supported in Phase 2.")
    required = sum(line_durations_ms) + sum(pause_durations_ms)
    if declared_duration_ms is not None:
        if required > declared_duration_ms:
            errors.append(f"E-TIM-001: Dialogue + pauses ({required}ms) exceed declared duration ({declared_duration_ms}ms).")
        final_ms = declared_duration_ms
        prov = "DIRECTOR"
    else:
        final_ms = max(required, 1)
        prov = "DERIVE-SHOT-DUR"
    frames = max(1, ms_to_frame(final_ms, fps_num, fps_den))
    return ShotTimingResult(shot_id=shot_id, duration_ms=final_ms, frame_count=frames, provenance=prov, errors=errors)
