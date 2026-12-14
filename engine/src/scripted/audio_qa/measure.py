from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class AudioMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sample_rate: int
    bit_depth: int
    channels: int
    duration_ms: int
    integrated_lufs_milli: int  # integer millibels (e.g. -18000 = -18.0 LUFS)
    true_peak_milli_db: int
    noise_floor_milli_db: int
    clipping_count: int


def check_audio_qa(metrics: AudioMetrics, alignment_cost: int = 0) -> list[dict[str, str]]:
    """Deterministic audio QA checks (E-AUD-002..004, W-AUD-005..006)."""
    findings: list[dict[str, str]] = []
    if metrics.sample_rate != 48000 or metrics.bit_depth != 24 or metrics.channels != 1:
        findings.append({"code": "E-AUD-002", "severity": "E", "message": "Audio format must be 48kHz 24-bit mono PCM."})
    if metrics.clipping_count > 0:
        findings.append({"code": "E-AUD-003", "severity": "E", "message": f"Audio clipping detected ({metrics.clipping_count} samples)."})
    if alignment_cost > 500:
        findings.append({"code": "E-AUD-004", "severity": "E", "message": "Recorded audio does not match screenplay transcript."})
    if not (-24000 <= metrics.integrated_lufs_milli <= -14000):
        findings.append({"code": "W-AUD-005", "severity": "W", "message": "Integrated loudness outside target dialogue band."})
    if metrics.noise_floor_milli_db > -50000:
        findings.append({"code": "W-AUD-006", "severity": "W", "message": "Noise floor in silence above limit."})
    return findings
