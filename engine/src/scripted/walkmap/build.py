from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical


class WalkableGrid(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cell_size_um: int = 100_000  # 100 mm default
    width_cells: int = Field(ge=1)
    height_cells: int = Field(ge=1)
    blocked_cells: set[tuple[int, int]] = Field(default_factory=set)

    def is_walkable(self, x: int, y: int) -> bool:
        return 0 <= x < self.width_cells and 0 <= y < self.height_cells and (x, y) not in self.blocked_cells

    def grid_hash(self) -> str:
        return sha256_canonical({"w": self.width_cells, "h": self.height_cells, "blocked": sorted(self.blocked_cells)})
