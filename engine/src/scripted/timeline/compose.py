from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical


class TimelineEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    layer: str  # events | body | face | audio | camera | props
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    ref_id: str


class ShotTimeline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    shot_id: str
    duration_ms: int = Field(ge=1)
    events: list[TimelineEvent] = Field(default_factory=list)
    timeline_hash: str = ""
    errors: list[str] = Field(default_factory=list)


def compose_shot_timeline(shot_id: str, duration_ms: int, events: list[TimelineEvent]) -> ShotTimeline:
    """Compose single-clock shot timeline (TD-P3-10, TML-001)."""
    errs: list[str] = []
    for ev in events:
        if ev.end_ms > duration_ms or ev.end_ms < ev.start_ms:
            errs.append(f"TML-001: Event '{ev.ref_id}' out of bounds [0, {duration_ms}].")
    tl = ShotTimeline(shot_id=shot_id, duration_ms=duration_ms, events=events, errors=errs)
    tl.timeline_hash = sha256_canonical(tl.model_dump(mode="json", exclude={"timeline_hash"}))
    return tl
