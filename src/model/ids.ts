import { Scene } from "./types";

export const uid = (): string => {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return "id-" + Math.random().toString(36).slice(2) + "-" + Date.now().toString(36);
};

export const stamp = (): string => new Date().toISOString();

export const isValidAnchorName = (name: string): boolean => /^[a-z][a-z0-9_]*$/.test(name);

export const toLowerSnake = (name: string): string =>
  name
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "")
    .replace(/^([0-9])/, "a_$1") || "anchor";

export const toUpperSnake = (name: string, fallback = "ITEM"): string =>
  name
    .trim()
    .toUpperCase()
    .replace(/[^A-Z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "") || fallback;

function uniqueId(base: string, existing: Set<string>): string {
  if (!existing.has(base)) return base;
  let i = 2;
  while (existing.has(`${base}_${String(i).padStart(2, "0")}`)) {
    i += 1;
  }
  return `${base}_${String(i).padStart(2, "0")}`;
}

export const nextScenePipelineId = (scenes: Scene[]): string => {
  const existing = new Set(scenes.map((s) => s.pipelineId));
  let n = scenes.length + 1;
  while (existing.has(`SC${String(n).padStart(3, "0")}`)) {
    n += 1;
  }
  return `SC${String(n).padStart(3, "0")}`;
};

export const nextShotPipelineId = (scenes: Scene[]): string => {
  const existing = new Set(scenes.flatMap((s) => s.shots.map((sh) => sh.pipelineId)));
  let n = existing.size + 1;
  while (existing.has(`SHOT_${String(n).padStart(3, "0")}`)) {
    n += 1;
  }
  return `SHOT_${String(n).padStart(3, "0")}`;
};

export const suggestCharacterPipelineId = (name: string, existingIds: string[]): string =>
  uniqueId(`CHR_${toUpperSnake(name, "CHARACTER")}`, new Set(existingIds));

export const suggestLocationPipelineId = (name: string, existingIds: string[]): string =>
  uniqueId(`LOC_${toUpperSnake(name, "LOCATION")}`, new Set(existingIds));

export const suggestObjectPipelineId = (name: string, existingIds: string[]): string =>
  uniqueId(`OBJ_${toUpperSnake(name, "OBJECT")}`, new Set(existingIds));

export const suggestAttirePipelineId = (
  charPipelineId: string,
  attireName: string,
  existingIds: string[]
): string => {
  const charStem = charPipelineId.replace(/^CHR_/, "");
  return uniqueId(`ATT_${charStem}_${toUpperSnake(attireName, "DEFAULT")}`, new Set(existingIds));
};
