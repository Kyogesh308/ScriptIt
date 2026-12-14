from __future__ import annotations

import heapq

from pydantic import BaseModel, ConfigDict, Field

from scripted.graph.hashing import sha256_canonical
from scripted.walkmap.build import WalkableGrid

# Fixed 8-neighbour order: N, NE, E, SE, S, SW, W, NW (TD-P3-04)
_NEIGHBOURS = ((0, 1, 10), (1, 1, 14), (1, 0, 10), (1, -1, 14), (0, -1, 10), (-1, -1, 14), (-1, 0, 10), (-1, 1, 14))


class PlannedPath(BaseModel):
    model_config = ConfigDict(extra="forbid")

    waypoints_um: list[tuple[int, int, int]] = Field(default_factory=list)
    path_hash: str = ""
    errors: list[str] = Field(default_factory=list)


def plan_integer_astar(grid: WalkableGrid, start_cell: tuple[int, int], goal_cell: tuple[int, int]) -> PlannedPath:
    """Deterministic integer A* on occupancy grid (TD-P3-04, E-PTH-001)."""
    if not grid.is_walkable(*start_cell) or not grid.is_walkable(*goal_cell):
        return PlannedPath(errors=["E-PTH-001: Start or goal cell is blocked."])

    pq: list[tuple[int, int, tuple[int, int]]] = [(0, start_cell[1] * grid.width_cells + start_cell[0], start_cell)]
    g_score: dict[tuple[int, int], int] = {start_cell: 0}
    came_from: dict[tuple[int, int], tuple[int, int]] = {}

    while pq:
        _, _, cur = heapq.heappop(pq)
        if cur == goal_cell:
            cells: list[tuple[int, int]] = [cur]
            while cur in came_from:
                cur = came_from[cur]
                cells.append(cur)
            cells.reverse()
            wps = [(cx * grid.cell_size_um, cy * grid.cell_size_um, 0) for cx, cy in cells]
            return PlannedPath(waypoints_um=wps, path_hash=sha256_canonical(wps))

        for dx, dy, step_cost in _NEIGHBOURS:
            nx, ny = cur[0] + dx, cur[1] + dy
            if not grid.is_walkable(nx, ny):
                continue
            nxt = (nx, ny)
            tentative = g_score[cur] + step_cost
            if tentative < g_score.get(nxt, 10**9):
                came_from[nxt] = cur
                g_score[nxt] = tentative
                h = (abs(goal_cell[0] - nx) + abs(goal_cell[1] - ny)) * 10
                heapq.heappush(pq, (tentative + h, ny * grid.width_cells + nx, nxt))

    return PlannedPath(errors=["E-PTH-001: No walkable path found."])
