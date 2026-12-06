import JSZip from "jszip";
import { createEmptyProject } from "../model/defaults";
import { migrateLegacyProject } from "../model/migrations";
import { stamp, uid } from "../model/ids";
import { Project } from "../model/types";
import {
  exportScreenplayTxt,
  generateCharacterDossier,
  generateContinuityBible,
  generateDirectorsBook,
  generateIntentLedger,
  generateLocationsAndProps,
  generateSceneBreakdown,
  generateShotList,
  generateStoryBibleAndTimeline,
} from "./dossiers";
import { exportFdx } from "./fdx";
import { scriptedProjectYaml, serializeFountain } from "./fountain";
import { generateScreenplayPdf } from "./pdf";

export async function sha256Hex(text: string): Promise<string> {
  const bytes = new TextEncoder().encode(text);
  if (typeof crypto !== "undefined" && crypto.subtle) {
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(digest))
      .map((b) => b.toString(16).padStart(2, "0"))
      .join("");
  }
  // Fallback deterministic FNV-1a 64-bit hex for non-secure test contexts
  let h1 = 0x811c9dc5;
  for (let i = 0; i < bytes.length; i++) {
    h1 ^= bytes[i];
    h1 = Math.imul(h1, 0x01000193);
  }
  return (h1 >>> 0).toString(16).padStart(8, "0");
}

export const safeFileName = (value: string): string =>
  value
    .replace(/[^a-z0-9]+/gi, "-")
    .replace(/^-|-$/g, "")
    .toLowerCase() || "scriptit-project";

export function downloadBlob(name: string, content: string | Uint8Array | Blob, type: string): void {
  const blob =
    content instanceof Blob
      ? content
      : typeof content === "string"
        ? new Blob([content], { type })
        : new Blob([new Uint8Array(content)], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 500);
}

export async function exportProjectBundleZip(project: Project): Promise<Uint8Array> {
  const zip = new JSZip();
  const slug = safeFileName(project.title);

  const industryFountain = serializeFountain(project, "industry").text;
  const pipelineExport = serializeFountain(project, "pipeline");
  const projectYaml = scriptedProjectYaml(project);
  const pdfBytes = await generateScreenplayPdf(project);
  const fdxText = exportFdx(project);
  const txtText = exportScreenplayTxt(project);

  const sceneBreakdown = generateSceneBreakdown(project);
  const charDossier = generateCharacterDossier(project);
  const directorsBook = generateDirectorsBook(project);
  const shotList = generateShotList(project);
  const continuity = generateContinuityBible(project);
  const locProps = generateLocationsAndProps(project);
  const bibleTimeline = generateStoryBibleAndTimeline(project);
  const intentLedger = generateIntentLedger(project);

  const sourceHash = await sha256Hex(pipelineExport.text);

  zip.file("project.json", JSON.stringify(project, null, 2));
  zip.file(`industry/${slug}.fountain`, industryFountain);
  zip.file(`industry/${slug}.pdf`, pdfBytes);
  zip.file(`industry/${slug}.fdx`, fdxText);
  zip.file(`industry/${slug}.txt`, txtText);

  zip.file("pipeline/screenplay.fountain", pipelineExport.text);
  zip.file("pipeline/scripted.project.yaml", projectYaml);
  zip.file("pipeline/sourcemap.json", JSON.stringify(pipelineExport.sourcemap, null, 2));

  zip.file("documents/01_scene_breakdown.md", sceneBreakdown.md);
  zip.file("documents/01_scene_breakdown.csv", sceneBreakdown.csv);
  zip.file("documents/02_character_dossier.md", charDossier);
  zip.file("documents/03_directors_book.md", directorsBook);
  zip.file("documents/04_shot_list_camera_guide.md", shotList.md);
  zip.file("documents/04_shot_list_camera_guide.csv", shotList.csv);
  zip.file("documents/05_continuity_bible.md", continuity.md);
  zip.file("documents/05_continuity_bible.csv", continuity.csv);
  zip.file("documents/06_locations_and_props.md", locProps.md);
  zip.file("documents/06_locations_and_props.csv", locProps.csv);
  zip.file("documents/07_story_bible_and_timeline.md", bibleTimeline);
  zip.file("documents/08_creative_intent_ledger.md", intentLedger);

  zip.file(
    "manifest.json",
    JSON.stringify(
      {
        format: "ScriptIt Project Archive v3",
        scriptItVersion: "0.2.0",
        schemaVersion: project.schemaVersion,
        exportedAt: stamp(),
        sourceHash,
        paperSize: project.config.paperSize,
      },
      null,
      2
    )
  );

  return await zip.generateAsync({ type: "uint8array" });
}

export async function importProjectArchiveBytes(
  bytes: ArrayBuffer | string,
  authorFallback = "Writer"
): Promise<{ project: Project; note: string }> {
  // Support both v3 .scriptit zip and legacy v1 .scriptit JSON
  if (typeof bytes === "string") {
    return parseJsonProjectArchive(bytes, authorFallback);
  }

  const header = new Uint8Array(bytes.slice(0, 2));
  if (header[0] === 0x50 && header[1] === 0x4b) {
    const zip = await JSZip.loadAsync(bytes);
    const projectFile = zip.file("project.json");
    if (!projectFile) {
      throw new Error("Invalid .scriptit zip archive: missing project.json.");
    }
    const rawJson = await projectFile.async("string");
    return parseJsonProjectArchive(rawJson, authorFallback);
  }

  const text = new TextDecoder().decode(bytes);
  return parseJsonProjectArchive(text, authorFallback);
}

function parseJsonProjectArchive(
  rawJson: string,
  authorFallback: string
): { project: Project; note: string } {
  const parsed = JSON.parse(rawJson);
  const candidate = parsed.project ?? parsed;

  if (candidate && candidate.schemaVersion === 3 && Array.isArray(candidate.scenes)) {
    const cloned: Project = {
      ...createEmptyProject(candidate.title, candidate.author || authorFallback),
      ...candidate,
      uid: uid(), // Always import as a new project so existing projects are never overwritten (T-04)
      updatedAt: stamp(),
    };
    return { project: cloned, note: `Imported "${cloned.title}" as a new project.` };
  }

  if (candidate && Array.isArray(candidate.scenes)) {
    const migrated = migrateLegacyProject(candidate, authorFallback);
    migrated.uid = uid();
    return {
      project: migrated,
      note: `Imported and upgraded legacy archive "${migrated.title}" to v3.`,
    };
  }

  throw new Error("Unrecognised .scriptit archive format.");
}
