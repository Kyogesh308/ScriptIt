from __future__ import annotations

import hashlib

from pydantic import BaseModel, ConfigDict

from scripted.ir.staging import StagingIR


class DialogueLineRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    line_id: str
    speaker: str
    text: str
    text_sha256: str
    delivery: str = ""
    shot_id: str
    ordinal: int


def extract_dialogue_lines(staging_ir: StagingIR) -> list[DialogueLineRecord]:
    """Extract dialogue line records from StagingIR with byte-identical text & SHA-256."""
    records: list[DialogueLineRecord] = []
    ordinal = 0
    for shot in staging_ir.shots:
        for idx, dlg in enumerate(getattr(shot, "dialogue", []), start=1):
            ordinal += 1
            text = dlg.text if hasattr(dlg, "text") else str(dlg.get("text", ""))
            speaker = dlg.speaker if hasattr(dlg, "speaker") else str(dlg.get("speaker", "UNKNOWN"))
            delivery = dlg.delivery if hasattr(dlg, "delivery") else str(dlg.get("delivery", ""))
            line_id = f"LN_{shot.scene_id}_{shot.id}_{idx:03d}"
            records.append(
                DialogueLineRecord(
                    line_id=line_id,
                    speaker=speaker,
                    text=text,
                    text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    delivery=delivery,
                    shot_id=shot.id,
                    ordinal=ordinal,
                )
            )
    return records
