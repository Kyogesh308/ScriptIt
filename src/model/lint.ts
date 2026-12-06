import { Project, Scene, Shot } from "./types";

export type FindingSeverity = "error" | "warning" | "info";

export interface LintFinding {
  uid: string;
  code: string;
  severity: FindingSeverity;
  message: string;
  sceneUid?: string;
  shotUid?: string;
  elementUid?: string;
  entityUid?: string;
  field?: string;
  targetTab:
    | "Screenplay"
    | "Characters"
    | "Locations & Props"
    | "Continuity"
    | "Readiness";
}

export function lintProject(project: Project): LintFinding[] {
  const findings: LintFinding[] = [];
  const locByUid = new Map(project.locations.map((l) => [l.uid, l]));
  const charByPid = new Map(project.characters.map((c) => [c.pipelineId, c]));
  const charByCue = new Map<string, string>();
  for (const c of project.characters) {
    for (const cue of c.cueNames) {
      charByCue.set(cue.trim().toUpperCase(), c.uid);
    }
    charByCue.set(c.name.trim().toUpperCase(), c.uid);
  }

  for (const loc of project.locations) {
    if (!loc.description.trim()) {
      findings.push({
        uid: `loc-desc-${loc.uid}`,
        code: "E-LOC-001",
        severity: project.config.strictMode ? "error" : "warning",
        message: `Location ${loc.pipelineId} (${loc.name}) has no description (required by Environment stage).`,
        entityUid: loc.uid,
        field: "description",
        targetTab: "Locations & Props",
      });
    }
    if (loc.anchors.length === 0) {
      findings.push({
        uid: `loc-anc-${loc.uid}`,
        code: "W-LOC-002",
        severity: "warning",
        message: `Location ${loc.pipelineId} (${loc.name}) has no declared anchors.`,
        entityUid: loc.uid,
        targetTab: "Locations & Props",
      });
    }
  }

  for (const scene of project.scenes) {
    if (!scene.heading.locationRef && scene.heading.raw.trim()) {
      findings.push({
        uid: `sc-loc-${scene.uid}`,
        code: "W-SCN-001",
        severity: "info",
        message: `Scene ${scene.pipelineId} heading "${scene.heading.raw}" is not linked to a Location record.`,
        sceneUid: scene.uid,
        targetTab: "Screenplay",
      });
    }

    for (const el of scene.elements) {
      if (el.type === "character" && el.text.trim()) {
        const cleanCue = el.text.replace(/\s*\([^)]*\)\s*$/, "").trim().toUpperCase();
        if (!el.speakerRef && !charByCue.has(cleanCue)) {
          findings.push({
            uid: `chr-cue-${el.uid}`,
            code: "W-CHR-001",
            severity: "warning",
            message: `Speaker "${cleanCue}" in ${scene.pipelineId} has no matching Character profile.`,
            sceneUid: scene.uid,
            elementUid: el.uid,
            targetTab: "Characters",
          });
        }
      }
    }

    for (const shot of scene.shots) {
      lintShot(project, scene, shot, locByUid, charByPid, findings);
    }
  }

  return findings;
}

function lintShot(
  project: Project,
  scene: Scene,
  shot: Shot,
  locByUid: Map<string, Project["locations"][number]>,
  charByPid: Map<string, Project["characters"][number]>,
  findings: LintFinding[]
) {
  const isReady = shot.status === "ready" || shot.status === "locked" || scene.status === "ready";
  const severity: FindingSeverity = isReady && project.config.strictMode ? "error" : "info";

  if (!shot.storyboard.trim()) {
    findings.push({
      uid: `sh-sb-${shot.uid}`,
      code: "E-SHOT-001",
      severity,
      message: `${scene.pipelineId} / ${shot.pipelineId}: Storyboard description is empty.`,
      sceneUid: scene.uid,
      shotUid: shot.uid,
      field: "storyboard",
      targetTab: "Screenplay",
    });
  }

  if (!shot.camera.size) {
    findings.push({
      uid: `sh-csize-${shot.uid}`,
      code: "E-CAM-001",
      severity,
      message: `${scene.pipelineId} / ${shot.pipelineId}: Camera shot size is unresolved.`,
      sceneUid: scene.uid,
      shotUid: shot.uid,
      field: "camera.size",
      targetTab: "Screenplay",
    });
  }

  if (!shot.camera.angle) {
    findings.push({
      uid: `sh-cang-${shot.uid}`,
      code: "E-CAM-002",
      severity,
      message: `${scene.pipelineId} / ${shot.pipelineId}: Camera angle is unresolved.`,
      sceneUid: scene.uid,
      shotUid: shot.uid,
      field: "camera.angle",
      targetTab: "Screenplay",
    });
  }

  const locUid = shot.locationRef || scene.heading.locationRef;
  const loc = locUid ? locByUid.get(locUid) : undefined;
  const declaredAnchors = new Set(loc?.anchors.map((a) => a.name) ?? []);

  for (const [entityPid, anchorName] of Object.entries(shot.namedAnchors)) {
    if (anchorName && loc && !declaredAnchors.has(anchorName)) {
      findings.push({
        uid: `sh-anc-${shot.uid}-${entityPid}`,
        code: "E-ANC-001",
        severity: "error",
        message: `${scene.pipelineId} / ${shot.pipelineId}: Anchor "${anchorName}" for ${entityPid} is not declared on ${loc.pipelineId}.`,
        sceneUid: scene.uid,
        shotUid: shot.uid,
        field: "namedAnchors",
        targetTab: "Screenplay",
      });
    }
    if (entityPid.startsWith("CHR_") && !charByPid.has(entityPid)) {
      findings.push({
        uid: `sh-chr-${shot.uid}-${entityPid}`,
        code: "W-ANC-002",
        severity: "warning",
        message: `${scene.pipelineId} / ${shot.pipelineId}: Unknown character ID "${entityPid}" in anchor placements.`,
        sceneUid: scene.uid,
        shotUid: shot.uid,
        targetTab: "Screenplay",
      });
    }
  }

  for (const rel of shot.relations) {
    if (!rel.frame.trim()) {
      findings.push({
        uid: `sh-rel-${rel.uid}`,
        code: "E-REL-001",
        severity: "error",
        message: `${scene.pipelineId} / ${shot.pipelineId}: Spatial relation "${rel.subjectRef} ${rel.relation} ${rel.objectRef}" is missing a reference frame.`,
        sceneUid: scene.uid,
        shotUid: shot.uid,
        field: "relations",
        targetTab: "Screenplay",
      });
    }
  }
}
