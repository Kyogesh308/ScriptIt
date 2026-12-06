import { Character, Project, Scene } from "./types";

export interface DerivedSceneSummary {
  charactersPresent: string[];
  propsUsed: string[];
  locationName: string;
  estimatedPages: number;
  estimatedEighths: number;
  shotCount: number;
  wordCount: number;
}

export interface DerivedCharacterStats {
  firstAppearance: string | null;
  lastAppearance: string | null;
  sceneCount: number;
  dialogueLines: number;
  dialogueWords: number;
  locations: string[];
  propsHandled: string[];
}

export function estimateSceneLines(scene: Scene): number {
  let lines = 0;
  for (const el of scene.elements) {
    if (el.type === "note" || el.type === "boneyard" || el.type === "shot_marker" || el.type === "section" || el.type === "synopsis") {
      continue;
    }
    if (el.type === "page_break") {
      lines += 55;
      continue;
    }
    const charsPerLine = el.type === "dialogue" ? 35 : el.type === "parenthetical" ? 25 : 60;
    const rawLines = el.text.split("\n");
    for (const l of rawLines) {
      lines += Math.max(1, Math.ceil(l.length / charsPerLine));
    }
    lines += 1;
  }
  return lines;
}

export function getSceneSummary(project: Project, scene: Scene): DerivedSceneSummary {
  const charSet = new Set<string>();
  const propSet = new Set<string>();
  const charByPid = new Map(project.characters.map((c) => [c.pipelineId, c.name]));
  const charByUid = new Map(project.characters.map((c) => [c.uid, c.name]));
  const objByPid = new Map(project.objects.map((o) => [o.pipelineId, o.name]));

  let wordCount = 0;
  for (const el of scene.elements) {
    if (el.type !== "note" && el.type !== "boneyard" && el.type !== "shot_marker") {
      wordCount += el.text.trim().split(/\s+/).filter(Boolean).length;
    }
    if (el.type === "character" && el.text.trim()) {
      const cue = el.text.replace(/\s*\([^)]*\)\s*$/, "").trim();
      const matched = el.speakerRef ? charByUid.get(el.speakerRef) : undefined;
      charSet.add(matched || cue);
    }
  }

  for (const shot of scene.shots) {
    for (const entityPid of Object.keys(shot.namedAnchors)) {
      if (charByPid.has(entityPid)) charSet.add(charByPid.get(entityPid)!);
      if (objByPid.has(entityPid)) propSet.add(objByPid.get(entityPid)!);
    }
  }

  const loc = scene.heading.locationRef
    ? project.locations.find((l) => l.uid === scene.heading.locationRef)
    : undefined;

  const lines = estimateSceneLines(scene);
  const pages = lines / 55;
  const eighths = Math.max(1, Math.round(pages * 8));

  return {
    charactersPresent: Array.from(charSet),
    propsUsed: Array.from(propSet),
    locationName: loc?.name || scene.heading.locationText || "Unlinked location",
    estimatedPages: Number(pages.toFixed(2)),
    estimatedEighths: eighths,
    shotCount: scene.shots.length,
    wordCount,
  };
}

export function getCharacterStats(project: Project, character: Character): DerivedCharacterStats {
  const cues = new Set([character.name.toUpperCase(), ...character.cueNames.map((c) => c.toUpperCase())]);
  const sceneIds: string[] = [];
  const locSet = new Set<string>();
  let dialogueLines = 0;
  let dialogueWords = 0;

  for (const scene of project.scenes) {
    let activeSpeaker = false;
    let inScene = false;
    for (const el of scene.elements) {
      if (el.type === "character") {
        const clean = el.text.replace(/\s*\([^)]*\)\s*$/, "").trim().toUpperCase();
        activeSpeaker = el.speakerRef === character.uid || cues.has(clean);
        if (activeSpeaker) inScene = true;
      } else if (el.type === "dialogue" && activeSpeaker) {
        dialogueLines += 1;
        dialogueWords += el.text.trim().split(/\s+/).filter(Boolean).length;
      } else if (el.type === "action" || el.type === "scene" || el.type === "transition") {
        activeSpeaker = false;
      }
    }
    if (scene.shots.some((sh) => character.pipelineId in sh.namedAnchors)) {
      inScene = true;
    }
    if (inScene) {
      sceneIds.push(scene.pipelineId);
      const loc = scene.heading.locationRef
        ? project.locations.find((l) => l.uid === scene.heading.locationRef)
        : undefined;
      if (loc?.name || scene.heading.locationText) {
        locSet.add(loc?.name || scene.heading.locationText);
      }
    }
  }

  const propsHandled = project.objects
    .filter((o) => o.handledBy.includes(character.uid))
    .map((o) => o.name);

  return {
    firstAppearance: sceneIds[0] ?? null,
    lastAppearance: sceneIds[sceneIds.length - 1] ?? null,
    sceneCount: sceneIds.length,
    dialogueLines,
    dialogueWords,
    locations: Array.from(locSet),
    propsHandled,
  };
}

export function getTotalScriptStats(project: Project): {
  totalWords: number;
  totalPages: number;
  totalScenes: number;
  totalShots: number;
} {
  let totalWords = 0;
  let totalLines = 0;
  let totalShots = 0;
  for (const scene of project.scenes) {
    totalLines += estimateSceneLines(scene);
    totalShots += scene.shots.length;
    for (const el of scene.elements) {
      if (el.type !== "note" && el.type !== "boneyard" && el.type !== "shot_marker") {
        totalWords += el.text.trim().split(/\s+/).filter(Boolean).length;
      }
    }
  }
  return {
    totalWords,
    totalPages: Math.max(1, Math.ceil(totalLines / 55)),
    totalScenes: project.scenes.length,
    totalShots,
  };
}
