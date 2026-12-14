from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel, ConfigDict, Field

from scripted.align.normalise import AlignmentResult
from scripted.graph.hashing import sha256_canonical
from scripted.rig.channels import ARPABET_TO_VISEME, DIPHTHONG_SPLITS


class VisemeSegment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    viseme: str
    weight_ppm: int = Field(ge=0, le=1_000_000)


class VisemeTrack(BaseModel):
    model_config = ConfigDict(extra="forbid")

    line_id: str
    profile_id: str = "lipsync_profile.v1"
    alignment_sha256: str
    segments: list[VisemeSegment] = Field(default_factory=list)
    track_hash: str = ""


class LipSyncProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profile_id: str = "lipsync_profile.v1"
    silence_threshold_ms: int = 120
    min_viseme_ms: int = 40
    ff_th_min_weight_ppm: int = 650_000


class LipSyncBackend(ABC):
    @abstractmethod
    def capabilities(self) -> dict[str, object]: ...

    @abstractmethod
    def generate(self, alignment: AlignmentResult, profile: LipSyncProfile) -> VisemeTrack: ...


class DefaultAlignmentLipSyncBackend(LipSyncBackend):
    """Deterministic alignment-driven phone -> viseme pipeline (TD-P2-08)."""

    def capabilities(self) -> dict[str, object]:
        return {"name": "alignment_default", "needs_alignment": True, "gpu": False, "determinism": "Level A"}

    def generate(self, alignment: AlignmentResult, profile: LipSyncProfile) -> VisemeTrack:
        segs: list[VisemeSegment] = []
        last_end = 0
        for idx, ph in enumerate(alignment.phones):
            if ph.start_ms - last_end >= profile.silence_threshold_ms:
                segs.append(VisemeSegment(start_ms=last_end, end_ms=ph.start_ms, viseme="VIS_SIL", weight_ppm=0))
            base = ph.arpabet.rstrip("012")
            if base == "HH":
                nxt = alignment.phones[idx + 1].arpabet.rstrip("012") if idx + 1 < len(alignment.phones) else "AA"
                vis = ARPABET_TO_VISEME.get(nxt, "VIS_AA")
                segs.append(VisemeSegment(start_ms=ph.start_ms, end_ms=ph.end_ms, viseme=vis, weight_ppm=800_000))
            elif base in DIPHTHONG_SPLITS:
                v1, v2 = DIPHTHONG_SPLITS[base]
                mid = ph.start_ms + (ph.end_ms - ph.start_ms) // 2
                segs.append(VisemeSegment(start_ms=ph.start_ms, end_ms=mid, viseme=v1, weight_ppm=850_000))
                segs.append(VisemeSegment(start_ms=mid, end_ms=ph.end_ms, viseme=v2, weight_ppm=850_000))
            else:
                vis = ARPABET_TO_VISEME.get(base, "VIS_SIL")
                wt = 1_000_000 if vis == "VIS_PP" else (max(profile.ff_th_min_weight_ppm, 700_000) if vis in {"VIS_FF", "VIS_TH"} else 850_000)
                segs.append(VisemeSegment(start_ms=ph.start_ms, end_ms=ph.end_ms, viseme=vis, weight_ppm=wt))
            last_end = ph.end_ms

        aln_hash = sha256_canonical(alignment.model_dump(mode="json"))
        track = VisemeTrack(line_id=alignment.line_id, profile_id=profile.profile_id, alignment_sha256=aln_hash, segments=segs)
        track.track_hash = sha256_canonical(track.model_dump(mode="json", exclude={"track_hash"}))
        return track
