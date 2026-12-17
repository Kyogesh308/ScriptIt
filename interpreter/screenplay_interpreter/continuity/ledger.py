from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class EntityLedgerState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chr_id: str
    last_location_id: str = ""
    held_props: list[str] = Field(default_factory=list)
    attire_id: str = "ATT_DEFAULT"


class ContinuityLedger(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entities: dict[str, EntityLedgerState] = Field(default_factory=dict)

    def update_entity(self, chr_id: str, location_id: str, held_props: list[str] | None = None) -> None:
        cur = self.entities.get(chr_id, EntityLedgerState(chr_id=chr_id))
        cur.last_location_id = location_id
        if held_props is not None:
            cur.held_props = list(held_props)
        self.entities[chr_id] = cur
