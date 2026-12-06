import { getCharacterStats, getSceneSummary } from "../model/derived";
import { Project } from "../model/types";

function csvCell(val: string | number): string {
  const s = String(val ?? "");
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

export function exportScreenplayTxt(project: Project): string {
  // Fixes F-09: emit elements directly without duplicating scene.title above the scene heading block
  const chunks: string[] = [];
  if (project.title) {
    chunks.push(`${project.title.toUpperCase()}\nWritten by ${project.author || "Writer"}`);
  }

  for (const scene of project.scenes) {
    const lines: string[] = [];
    for (const el of scene.elements) {
      if (
        el.type === "note" ||
        el.type === "boneyard" ||
        el.type === "shot_marker" ||
        el.type === "section" ||
        el.type === "synopsis"
      ) {
        continue;
      }
      if (el.type === "page_break") {
        lines.push("---");
        continue;
      }
      if (el.type === "scene") {
        const num =
          project.config.includeSceneNumbersInExport && scene.numberDisplay
            ? `${scene.numberDisplay}. `
            : "";
        lines.push(`${num}${el.text.toUpperCase()}`);
      } else if (el.type === "character" || el.type === "dual_dialogue") {
        lines.push(`        ${el.text.toUpperCase()}`);
      } else if (el.type === "parenthetical") {
        lines.push(`      ${el.text}`);
      } else if (el.type === "dialogue") {
        lines.push(`    ${el.text}`);
      } else if (el.type === "transition") {
        lines.push(`                ${el.text.toUpperCase()}`);
      } else {
        lines.push(el.text);
      }
    }
    chunks.push(lines.join("\n\n"));
  }

  return chunks.join("\n\n\n") + "\n";
}

export function generateSceneBreakdown(project: Project): { md: string; csv: string } {
  const mdLines = [`# Scene Breakdown — ${project.title}\n`];
  const csvRows = [
    ["Pipeline ID", "Scene #", "Heading", "Location", "Time", "Length (eighths)", "Characters", "Props", "Shots", "Status"]
      .map(csvCell)
      .join(","),
  ];

  for (const sc of project.scenes) {
    const sum = getSceneSummary(project, sc);
    mdLines.push(`## ${sc.numberDisplay}. ${sc.heading.raw} (${sc.pipelineId})`);
    mdLines.push(`- **Status:** ${sc.status}`);
    mdLines.push(`- **Location:** ${sum.locationName}`);
    mdLines.push(`- **Estimated length:** ${sum.estimatedEighths}/8 page (${sum.wordCount} words)`);
    mdLines.push(`- **Characters:** ${sum.charactersPresent.join(", ") || "None"}`);
    mdLines.push(`- **Props:** ${sum.propsUsed.join(", ") || "None"}`);
    mdLines.push(`- **Shots planned:** ${sum.shotCount}`);
    mdLines.push("");

    csvRows.push(
      [
        sc.pipelineId,
        sc.numberDisplay,
        sc.heading.raw,
        sum.locationName,
        sc.heading.timeOfDay,
        sum.estimatedEighths,
        sum.charactersPresent.join("; "),
        sum.propsUsed.join("; "),
        sum.shotCount,
        sc.status,
      ]
        .map(csvCell)
        .join(",")
    );
  }

  return { md: mdLines.join("\n"), csv: csvRows.join("\n") + "\n" };
}

export function generateCharacterDossier(project: Project): string {
  const lines = [`# Character Dossier — ${project.title}\n`];
  for (const ch of project.characters) {
    const stats = getCharacterStats(project, ch);
    lines.push(`## ${ch.name} (${ch.pipelineId})${ch.archived ? " [ARCHIVED]" : ""}`);
    if (ch.role) lines.push(`**Role:** ${ch.role}`);
    if (ch.summary) lines.push(`**Summary:** ${ch.summary}`);
    lines.push(
      `**Stats:** ${stats.sceneCount} scene(s), ${stats.dialogueLines} lines (${stats.dialogueWords} words), first: ${stats.firstAppearance ?? "—"}, last: ${stats.lastAppearance ?? "—"}`
    );
    if (ch.appearance.summary) lines.push(`**Appearance:** ${ch.appearance.summary}`);
    if (ch.voice.voiceNote || ch.voice.style) {
      lines.push(`**Voice:** ${ch.voice.style} ${ch.voice.voiceNote ? `(${ch.voice.voiceNote})` : ""}`);
    }
    if (ch.traits) lines.push(`**Traits:** ${ch.traits}`);
    if (ch.goals) lines.push(`**Goals:** ${ch.goals}`);
    if (ch.fears) lines.push(`**Fears:** ${ch.fears}`);
    if (ch.backstory) lines.push(`**Backstory:** ${ch.backstory}`);
    if (ch.arc) lines.push(`**Arc:** ${ch.arc}`);
    if (ch.motifs) lines.push(`**Motifs:** ${ch.motifs}`);
    if (ch.notes) lines.push(`**Notes:** ${ch.notes}`);
    if (ch.attires.length > 0) {
      lines.push(`**Attires:**`);
      for (const a of ch.attires) {
        lines.push(`- ${a.pipelineId} (${a.name}): ${a.description}`);
      }
    }
    lines.push("");
  }
  return lines.join("\n");
}

export function generateDirectorsBook(project: Project): string {
  const lines = [`# Director's Book — ${project.title}\n`];
  for (const sc of project.scenes) {
    lines.push(`## ${sc.numberDisplay}. ${sc.heading.raw} (${sc.pipelineId})`);
    if (sc.synopsis) lines.push(`**Synopsis:** ${sc.synopsis}\n`);
    lines.push(`### Creative Intent`);
    lines.push(`- **Purpose:** ${sc.intent.purpose || "—"}`);
    lines.push(`- **Value Shift:** ${sc.intent.valueShift || "—"}`);
    lines.push(`- **Audience Feeling:** ${sc.intent.audienceFeeling || "—"}`);
    lines.push(`- **Subtext:** ${sc.intent.subtext || "—"}`);
    lines.push(`- **Must-Keep:** ${sc.intent.mustKeep || "—"}\n`);
    lines.push(`### Director Notes`);
    for (const [k, v] of Object.entries(sc.directorNotes)) {
      if (v) lines.push(`- **${k}:** ${v}`);
    }
    lines.push("");
  }
  return lines.join("\n");
}

export function generateShotList(project: Project): { md: string; csv: string } {
  const lines = [`# Shot List & Camera Guide — ${project.title}\n`];
  const csvRows = [
    ["Scene", "Shot ID", "Size", "Angle", "Movement", "Lens (mm)", "Duration (ms)", "Transition", "Anchors", "Storyboard"]
      .map(csvCell)
      .join(","),
  ];

  for (const sc of project.scenes) {
    lines.push(`## ${sc.pipelineId} — ${sc.heading.raw}`);
    for (const sh of sc.shots) {
      const anchorsStr = Object.entries(sh.namedAnchors)
        .map(([k, v]) => `${k}→${v}`)
        .join("; ");
      lines.push(`### ${sh.pipelineId} (${sh.status})`);
      lines.push(`- **Storyboard:** ${sh.storyboard || "—"}`);
      lines.push(
        `- **Camera:** ${sh.camera.size || "—"} / ${sh.camera.angle || "—"} / ${sh.camera.movement || "—"}${sh.camera.lensMm ? ` / ${sh.camera.lensMm}mm` : ""}`
      );
      if (anchorsStr) lines.push(`- **Placements:** ${anchorsStr}`);
      if (sh.lighting) lines.push(`- **Lighting:** ${sh.lighting}`);
      if (sh.intentNote) lines.push(`- **Intent:** ${sh.intentNote}`);
      lines.push("");

      csvRows.push(
        [
          sc.pipelineId,
          sh.pipelineId,
          sh.camera.size,
          sh.camera.angle,
          sh.camera.movement,
          sh.camera.lensMm ?? "",
          sh.durationMs ?? "",
          sh.transitionOut,
          anchorsStr,
          sh.storyboard,
        ]
          .map(csvCell)
          .join(",")
      );
    }
  }
  return { md: lines.join("\n"), csv: csvRows.join("\n") + "\n" };
}

export function generateContinuityBible(project: Project): { md: string; csv: string } {
  const lines = [`# Continuity Bible — ${project.title}\n`];
  const csvRows = [["Scene", "Entity", "Kind", "State", "Cause"].map(csvCell).join(",")];
  for (const sc of project.scenes) {
    for (const c of sc.continuity) {
      lines.push(`- **${sc.pipelineId}** [${c.kind}] ${c.entityRef}: ${c.state} (${c.causeNote})`);
      csvRows.push([sc.pipelineId, c.entityRef, c.kind, c.state, c.causeNote].map(csvCell).join(","));
    }
  }
  return { md: lines.join("\n"), csv: csvRows.join("\n") + "\n" };
}

export function generateLocationsAndProps(project: Project): { md: string; csv: string } {
  const lines = [`# Locations & Props — ${project.title}\n`];
  const csvRows = [["Type", "ID", "Name", "Description", "Anchors / Notes"].map(csvCell).join(",")];

  lines.push(`## Locations`);
  for (const loc of project.locations) {
    const anc = loc.anchors.map((a) => `${a.name} (${a.description})`).join("; ");
    lines.push(`### ${loc.pipelineId} — ${loc.intExt} ${loc.name}`);
    lines.push(`${loc.description}`);
    if (anc) lines.push(`**Anchors:** ${anc}`);
    lines.push("");
    csvRows.push(["Location", loc.pipelineId, loc.name, loc.description, anc].map(csvCell).join(","));
  }

  lines.push(`## Objects & Props`);
  for (const obj of project.objects) {
    lines.push(`### ${obj.pipelineId} — ${obj.name} (${obj.category}, ${obj.significance})`);
    lines.push(`${obj.description}`);
    if (obj.stateNotes) lines.push(`**State notes:** ${obj.stateNotes}`);
    lines.push("");
    csvRows.push(["Object", obj.pipelineId, obj.name, obj.description, obj.stateNotes].map(csvCell).join(","));
  }

  return { md: lines.join("\n"), csv: csvRows.join("\n") + "\n" };
}

export function generateStoryBibleAndTimeline(project: Project): string {
  const lines = [`# Story Bible & Timeline — ${project.title}\n`];
  lines.push(`## Story Prose\n${project.story || "—"}\n`);
  lines.push(`## Story Bible`);
  for (const b of project.bible) {
    lines.push(`### [${b.category}] ${b.title}`);
    lines.push(b.body);
    if (b.tags.length) lines.push(`*Tags:* ${b.tags.join(", ")}`);
    lines.push("");
  }
  lines.push(`## Timeline`);
  for (const t of [...project.timeline].sort((a, b) => a.order - b.order)) {
    lines.push(`${t.order}. **${t.label}** (${t.storyTime || "unspecified time"}) — ${t.detail}`);
  }
  return lines.join("\n");
}

export function generateIntentLedger(project: Project): string {
  const lines = [`# Creative Intent Ledger — ${project.title}\n`];
  if (project.decisions.length === 0) {
    lines.push("No recorded decisions yet.");
  }
  for (const d of project.decisions) {
    lines.push(`- **${d.at}** (${d.by}) on \`${d.targetRef}\`: **${d.what}** — *Why:* ${d.why}`);
  }
  return lines.join("\n");
}
