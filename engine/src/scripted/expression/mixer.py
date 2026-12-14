from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical


class DeliveryRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    emotion: str | None = None
    weight_ppm: int = Field(default=0, ge=0, le=1_000_000)
    pause_ms: int = Field(default=0, ge=0)


class ExpressionSegment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    channels_ppm: dict[str, int] = Field(default_factory=dict)


class ExpressionTrack(BaseModel):
    model_config = ConfigDict(extra="forbid")

    line_id: str
    segments: list[ExpressionSegment] = Field(default_factory=list)
    track_hash: str = ""


def resolve_delivery_track(
    line_id: str,
    delivery: str,
    duration_ms: int,
    emotions_vocab: dict[str, dict[str, int]],
    delivery_map: dict[str, DeliveryRule],
) -> tuple[ExpressionTrack, int, list[dict[str, str]]]:
    """Map director-declared parentheticals only; unmapped yields W-DLV-001 and no expression."""
    findings: list[dict[str, str]] = []
    segs: list[ExpressionSegment] = []
    pause_ms = 0
    if delivery:
        rule = delivery_map.get(delivery)
        if rule is None:
            findings.append({"code": "W-DLV-001", "severity": "W", "message": f"Parenthetical '{delivery}' not in delivery_map."})
        else:
            pause_ms = rule.pause_ms
            if rule.emotion and rule.emotion in emotions_vocab:
                scaled = {k: (v * rule.weight_ppm) // 1_000_000 for k, v in emotions_vocab[rule.emotion].items()}
                segs.append(ExpressionSegment(start_ms=0, end_ms=duration_ms, channels_ppm=scaled))

    track = ExpressionTrack(line_id=line_id, segments=segs)
    track.track_hash = sha256_canonical(track.model_dump(mode="json", exclude={"track_hash"}))
    return track, pause_ms, findings
