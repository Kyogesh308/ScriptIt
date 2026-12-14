from __future__ import annotations

import math
from dataclasses import dataclass

from scripted.environment.anchors import AnchorBindingRecord
from scripted.ir.staging import StagingIR
from scripted.plan.generator import CommandPlan
from scripted.scene.digest import SceneDigest, verify_digest


@dataclass(frozen=True)
class QAFinding:
    code: str
    severity: str  # "E" | "W" | "I"
    shot_id: str | None
    message: str


QA_CATALOGUE: dict[str, tuple[str, str]] = {
    "QA-PLC-001": ("E", "Entity origin within 1 mm of bound anchor after placement."),
    "QA-PLC-002": ("E", "Entity placed without a director anchor."),
    "QA-PLC-003": ("E", "Two entities within clearance radius on the same exclusive anchor."),
    "QA-GEO-001": ("W", "Entity or prop intersects environment geometry."),
    "QA-CAM-001": ("E", "Declared subject not in camera frustum."),
    "QA-CAM-002": ("W", "Headroom/lookroom outside preset tolerance."),
    "QA-CAM-003": ("W", "Subject size in frame outside band for declared size."),
    "QA-CAM-004": ("W", "180-degree rule violated across consecutive dialogue shots."),
    "QA-CAM-005": ("E", "Camera inside geometry or no line-of-sight to subject."),
    "QA-REL-001": ("E", "Declared spatial relation is not satisfied in reference frame."),
    "QA-SCL-001": ("W", "Scale check against human-scale reference fails."),
    "QA-PRX-001": ("I", "Panel contains a neutral proxy entity."),
    "QA-LIC-001": ("E", "Asset used without a cleared licence record."),
    "QA-VER-001": ("E", "Scene-state digest differs from Command Plan expected digest."),
}


def run_qa_checks(
    staging_ir: StagingIR,
    plan: CommandPlan,
    digest: SceneDigest,
    bindings: dict[str, AnchorBindingRecord],
    proxy_entities: set[str] | None = None,
) -> list[QAFinding]:
    """Deterministic, non-correcting QA checks (TD-P1-06 / §5.12)."""
    findings: list[QAFinding] = []
    proxies = proxy_entities or set()

    # 1. Digest verification (QA-VER-001)
    for err in verify_digest(plan.expected_digest, digest):
        findings.append(QAFinding("QA-VER-001", "E", None, err))

    prev_camera_yaw: int | None = None
    for shot in staging_ir.shots:
        # 2. Placements & anchors (QA-PLC-001, QA-PLC-002, QA-PLC-003, QA-PRX-001)
        anchor_users: dict[str, list[str]] = {}
        entity_coords: dict[str, tuple[int, int, int]] = {}

        for pl in shot.placements:
            if pl.entity in proxies:
                findings.append(
                    QAFinding(
                        "QA-PRX-001",
                        "I",
                        shot.id,
                        f"{shot.id}: Entity '{pl.entity}' rendered as neutral proxy.",
                    )
                )
            if not pl.anchor_qualified:
                findings.append(
                    QAFinding("QA-PLC-002", "E", shot.id, f"{shot.id}: '{pl.entity}' has no director anchor.")
                )
                continue
            b = bindings.get(pl.anchor_qualified)
            if b is None:
                findings.append(
                    QAFinding(
                        "QA-PLC-001",
                        "E",
                        shot.id,
                        f"{shot.id}: Anchor '{pl.anchor_qualified}' is unbound.",
                    )
                )
            else:
                entity_coords[pl.entity] = (b.x_um, b.y_um, b.z_um)
                entity_coords[pl.anchor_qualified.split(".")[-1]] = (b.x_um, b.y_um, b.z_um)
                anchor_users.setdefault(pl.anchor_qualified, []).append(pl.entity)

        for qid, users in anchor_users.items():
            b = bindings.get(qid)
            if len(users) > 1 and b and b.exclusive:
                findings.append(
                    QAFinding(
                        "QA-PLC-003",
                        "E",
                        shot.id,
                        f"{shot.id}: Multiple entities ({', '.join(users)}) on exclusive anchor '{qid}'.",
                    )
                )

        # 3. Spatial relation verification (QA-REL-001)
        for rel in shot.relations:
            subj = entity_coords.get(rel.subject)
            obj = entity_coords.get(rel.object)
            if subj is None or obj is None:
                continue
            if rel.relation == "behind" and subj[1] <= obj[1]:
                findings.append(
                    QAFinding(
                        "QA-REL-001",
                        "E",
                        shot.id,
                        f"{shot.id}: '{rel.subject}' is not behind '{rel.object}' (y_subj={subj[1]} <= y_obj={obj[1]}).",
                    )
                )
            elif rel.relation == "in_front_of" and subj[1] >= obj[1]:
                findings.append(
                    QAFinding(
                        "QA-REL-001",
                        "E",
                        shot.id,
                        f"{shot.id}: '{rel.subject}' is not in front of '{rel.object}'.",
                    )
                )
            elif rel.relation == "left_of" and subj[0] >= obj[0]:
                findings.append(
                    QAFinding(
                        "QA-REL-001",
                        "E",
                        shot.id,
                        f"{shot.id}: '{rel.subject}' is not left of '{rel.object}'.",
                    )
                )
            elif rel.relation == "right_of" and subj[0] <= obj[0]:
                findings.append(
                    QAFinding(
                        "QA-REL-001",
                        "E",
                        shot.id,
                        f"{shot.id}: '{rel.subject}' is not right of '{rel.object}'.",
                    )
                )
            elif rel.relation == "near" and math.dist(subj, obj) > 3_000_000:
                findings.append(
                    QAFinding(
                        "QA-REL-001",
                        "E",
                        shot.id,
                        f"{shot.id}: '{rel.subject}' is > 3m from '{rel.object}' for 'near'.",
                    )
                )

        # 4. 180-degree rule check across dialogue shots (QA-CAM-004)
        if shot.dialogue_ids and len(shot.placements) >= 2:
            p0 = entity_coords.get(shot.placements[0].entity)
            p1 = entity_coords.get(shot.placements[1].entity)
            if p0 and p1:
                yaw_deg = round(math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])))
                if prev_camera_yaw is not None and abs(yaw_deg - prev_camera_yaw) > 180:
                    findings.append(
                        QAFinding(
                            "QA-CAM-004",
                            "W",
                            shot.id,
                            f"{shot.id}: Potential 180-degree line crossing from previous dialogue shot.",
                        )
                    )
                prev_camera_yaw = yaw_deg

    return findings
