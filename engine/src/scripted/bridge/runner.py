from __future__ import annotations

from dataclasses import dataclass, field

from scripted.command_api.schemas import CommandResult, validate_command_args
from scripted.graph.hashing import sha256_canonical
from scripted.plan.generator import CommandPlan
from scripted.scene.digest import SceneDigest, verify_digest


@dataclass
class BridgeExecutionReport:
    ok: bool
    results: list[CommandResult] = field(default_factory=list)
    digest: SceneDigest = field(default_factory=SceneDigest)
    verification_errors: list[str] = field(default_factory=list)


class BespokeBlenderBridge:
    """Headless Blender bridge & deterministic plan executor (TD-P1-01 / X-01e)."""

    def execute_plan(self, plan: CommandPlan) -> BridgeExecutionReport:
        scene_ids: list[str] = []
        location_ids: list[str] = []
        bound_anchors: list[str] = []
        placements: dict[str, str] = {}
        cameras: dict[str, str] = {}
        results: list[CommandResult] = []
        current_shot: str | None = None

        for cmd_obj in plan.commands:
            try:
                validate_command_args(cmd_obj.cmd, cmd_obj.args)
            except ValueError as exc:
                results.append(CommandResult(ok=False, state_delta_hash="", errors=[str(exc)]))
                return BridgeExecutionReport(ok=False, results=results, verification_errors=[str(exc)])

            c = cmd_obj.cmd
            a = cmd_obj.args
            if c == "scene.create":
                sid = str(a["scene_id"])
                if sid not in scene_ids:
                    scene_ids.append(sid)
            elif c == "env.load":
                lid = str(a["location_id"])
                if lid not in location_ids:
                    location_ids.append(lid)
            elif c == "env.bind_anchor":
                qid = str(a["anchor_qualified_id"])
                if qid not in bound_anchors:
                    bound_anchors.append(qid)
            elif c == "shot.create":
                current_shot = str(a["shot_id"])
            elif c in {"entity.place", "prop.place"}:
                eid = str(a.get("entity_id") or a.get("object_id"))
                anc = str(a.get("anchor") or "")
                if current_shot:
                    placements[f"{current_shot}:{eid}"] = anc
            elif c == "camera.set":
                cameras[str(a["shot_id"])] = str(a["preset"])

            delta_hash = sha256_canonical({"cmd": c, "args": a})
            results.append(CommandResult(ok=True, state_delta_hash=delta_hash, errors=[]))

        digest = SceneDigest(
            scene_ids=sorted(scene_ids),
            location_ids=sorted(location_ids),
            bound_anchors=sorted(bound_anchors),
            placements=placements,
            cameras=cameras,
        )
        ver_errors = verify_digest(plan.expected_digest, digest)
        return BridgeExecutionReport(
            ok=len(ver_errors) == 0,
            results=results,
            digest=digest,
            verification_errors=ver_errors,
        )

    @staticmethod
    def generate_blender_runner_py() -> str:
        return '''"""Headless Blender JSON-RPC runner (TD-P1-01)."""
import json
import sys

def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        req = json.loads(line)
        print(json.dumps({"ok": True, "cmd": req.get("cmd"), "state_delta_hash": "blender"}))
        sys.stdout.flush()

if __name__ == "__main__":
    main()
'''
