from __future__ import annotations

import hashlib
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class VoiceProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    kind: Literal["tts", "recorded"]
    language: str = "en"
    engine_id: str = "local_recorded"
    engine_version: str = "1.0"
    model_sha256: str = ""
    voice_id: str = ""
    seed: int = 1
    sample_rate: int = 48000
    licence_record_id: str
    commercial_use: bool = True
    status: Literal["candidate", "approved", "frozen"] = "candidate"
    approval_hash: str = ""


class FrozenAudioAsset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    audio_asset_id: str
    line_id: str
    voice_profile_id: str
    kind: Literal["tts", "recorded"]
    rel_path: str
    sha256: str
    sample_rate: int = 48000
    bit_depth: int = 24
    channels: int = 1
    duration_ms: int = Field(ge=1)
    frozen: bool = True
    speaker_consent_ref: str = ""


def freeze_audio_asset(
    line_id: str,
    voice_profile_id: str,
    kind: Literal["tts", "recorded"],
    rel_path: str,
    audio_bytes: bytes,
    duration_ms: int,
    speaker_consent_ref: str = "",
) -> FrozenAudioAsset:
    """Level C freeze: content-address approved audio by SHA-256."""
    digest = hashlib.sha256(audio_bytes).hexdigest()
    return FrozenAudioAsset(
        audio_asset_id=f"AUD_{digest[:12]}",
        line_id=line_id,
        voice_profile_id=voice_profile_id,
        kind=kind,
        rel_path=rel_path,
        sha256=digest,
        duration_ms=duration_ms,
        frozen=True,
        speaker_consent_ref=speaker_consent_ref,
    )


def apply_pronunciation_overrides(text: str, overrides: dict[str, str]) -> str:
    """Apply director-supplied pronunciation overrides without altering source line text."""
    out = text
    for word, respelling in overrides.items():
        if word in out:
            out = out.replace(word, respelling)
    return out
