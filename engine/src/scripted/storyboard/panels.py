from __future__ import annotations

from dataclasses import dataclass, field

from scripted.graph.hashing import sha256_canonical
from scripted.ir.staging import StagingIR
from scripted.plan.generator import CommandPlan
from scripted.qa.geometric import QAFinding


@dataclass
class StoryboardPanel:
    shot_id: str
    scene_id: str
    plan_hash: str
    panel_hash: str
    image_rel_path: str
    storyboard_text: str
    has_proxies: bool
    qa_codes: list[str] = field(default_factory=list)
    version: int = 1
    approved: bool = False
    superseded: bool = False


def build_panels_from_plan(
    staging_ir: StagingIR,
    plan: CommandPlan,
    qa_findings: list[QAFinding],
    proxy_entities: set[str] | None = None,
) -> list[StoryboardPanel]:
    proxies = proxy_entities or set()
    panels: list[StoryboardPanel] = []
    for shot in staging_ir.shots:
        shot_qa = [f.code for f in qa_findings if f.shot_id == shot.id]
        has_prx = any(p.entity in proxies for p in shot.placements)
        shot_cmds = [c.model_dump(mode="json") for c in plan.commands if c.args.get("shot_id") == shot.id]
        p_hash = sha256_canonical({"shot_id": shot.id, "cmds": shot_cmds})
        panels.append(
            StoryboardPanel(
                shot_id=shot.id,
                scene_id=shot.scene_id,
                plan_hash=plan.plan_hash,
                panel_hash=p_hash,
                image_rel_path=f"renders/{shot.id}/frame_0001.png",
                storyboard_text=shot.storyboard.value or "",
                has_proxies=has_prx,
                qa_codes=shot_qa,
            )
        )
    return panels


def revise_shot_panels(
    existing: list[StoryboardPanel],
    target_shot_id: str,
    new_staging_ir: StagingIR,
    new_plan: CommandPlan,
    new_qa: list[QAFinding],
    proxy_entities: set[str] | None = None,
) -> tuple[list[StoryboardPanel], list[str]]:
    """Shot-level revision (X-01d): regenerate only target_shot_id; cache-hit all others; never overwrite approved."""
    regenerated: list[str] = []
    fresh_map = {
        p.shot_id: p
        for p in build_panels_from_plan(new_staging_ir, new_plan, new_qa, proxy_entities)
    }
    out: list[StoryboardPanel] = []

    for old in existing:
        if old.shot_id != target_shot_id:
            out.append(old)  # Cache hit: untouched
            continue
        fresh = fresh_map.get(target_shot_id)
        if fresh is None:
            continue
        if old.approved:
            old.superseded = True
        fresh.version = old.version + 1
        out.append(fresh)
        regenerated.append(target_shot_id)

    return out, regenerated
