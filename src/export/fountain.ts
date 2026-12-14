import { blankScene, createEmptyProject, makeElement, parseSceneHeading } from "../model/defaults";
import { nextScenePipelineId, stamp, uid } from "../model/ids";
import { ElementType, Project, Scene, ScriptElement, Shot } from "../model/types";

export interface SourceSpan {
  uid: string;
  kind: "element" | "shot" | "scene";
  startLine: number;
  endLine: number;
  startByte: number;
  endByte: number;
}

export interface FountainExportResult {
  text: string;
  sourcemap: SourceSpan[];
}

function sanitizeBlockLine(val: string): string {
  return val.replace(/\]\]/g, "] ]").replace(/\r?\n/g, " ").trim();
}

function formatShotBlock(project: Project, scene: Scene, shot: Shot): string[] {
  const lines: string[] = [`[[@shot ${shot.pipelineId}`];
  lines.push(`scene: ${scene.pipelineId}`);
  const locUid = shot.locationRef || scene.heading.locationRef;
  const locObj = locUid ? project.locations.find((l) => l.uid === locUid) : undefined;
  if (locObj) lines.push(`location: ${locObj.pipelineId}`);
  else if (locUid) lines.push(`location: ${locUid}`);
  if (shot.storyboard.trim()) lines.push(`storyboard: ${sanitizeBlockLine(shot.storyboard)}`);
  const anchorKeys = Object.keys(shot.namedAnchors).sort();
  if (anchorKeys.length > 0) {
    lines.push("named_anchors:");
    for (const k of anchorKeys) {
      if (shot.namedAnchors[k]) {
        lines.push(`  ${k}: ${shot.namedAnchors[k]}`);
      }
    }
  }
  lines.push("camera:");
  if (shot.camera.size) lines.push(`  size: ${shot.camera.size}`);
  if (shot.camera.angle) lines.push(`  angle: ${shot.camera.angle}`);
  if (shot.camera.movement) lines.push(`  movement: ${shot.camera.movement}`);
  if (shot.camera.lensMm !== null) lines.push(`  lens_mm: ${shot.camera.lensMm}`);
  if (shot.camera.framingNote.trim()) lines.push(`  framing_note: ${sanitizeBlockLine(shot.camera.framingNote)}`);
  if (shot.relations.length > 0) {
    lines.push("relations:");
    for (const r of shot.relations) {
      lines.push(`  - subject: ${r.subjectRef} | relation: ${r.relation} | object: ${r.objectRef} | frame: ${r.frame}`);
    }
  }
  if (shot.blocking.length > 0) {
    lines.push("blocking:");
    for (const b of shot.blocking) {
      lines.push(`  - entity: ${b.entityRef} | from: ${b.fromAnchor} | to: ${b.toAnchor} | action: ${sanitizeBlockLine(b.action)}`);
    }
  }
  if (shot.lighting.trim()) lines.push(`lighting: ${sanitizeBlockLine(shot.lighting)}`);
  if (shot.durationMs !== null) lines.push(`duration_ms: ${shot.durationMs}`);
  if (shot.transitionOut) lines.push(`transition_out: ${shot.transitionOut}`);
  lines.push("]]");
  return lines;
}

export function serializeFountain(
  project: Project,
  profile: "industry" | "pipeline"
): FountainExportResult {
  const lines: string[] = [];
  const sourcemap: SourceSpan[] = [];
  let byteOffset = 0;

  const pushLine = (line: string) => {
    lines.push(line);
    byteOffset += new TextEncoder().encode(line + "\n").length;
  };

  // Title page
  pushLine(`Title: ${project.title || "Untitled"}`);
  pushLine(`Credit: Written by`);
  pushLine(`Author: ${project.author || "Writer"}`);
  if (project.titlePage.draft) pushLine(`Draft date: ${project.titlePage.draft}${project.titlePage.date ? ` (${project.titlePage.date})` : ""}`);
  if (project.titlePage.contact) pushLine(`Contact: ${project.titlePage.contact}`);
  if (project.titlePage.copyright) pushLine(`Copyright: ${project.titlePage.copyright}`);
  if (profile === "pipeline") {
    pushLine(`Notes: Scripted Pipeline Source v1`);
  }
  pushLine("");

  if (profile === "pipeline") {
    pushLine("[[@meta");
    pushLine("version: 1");
    pushLine(`reference_frame: ${project.config.referenceFrame}`);
    pushLine(`strict_mode: ${project.config.strictMode}`);
    pushLine("]]");
    pushLine("");

    for (const ch of [...project.characters].sort((a, b) => a.pipelineId.localeCompare(b.pipelineId))) {
      pushLine(`[[@character ${ch.pipelineId}`);
      pushLine(`name: ${sanitizeBlockLine(ch.name)}`);
      if (ch.cueNames.length > 0) pushLine(`cues: ${ch.cueNames.join(", ")}`);
      if (ch.appearance.summary) pushLine(`appearance: ${sanitizeBlockLine(ch.appearance.summary)}`);
      if (ch.voice.voiceNote) pushLine(`voice_note: ${sanitizeBlockLine(ch.voice.voiceNote)}`);
      pushLine("]]");
      pushLine("");
      for (const att of ch.attires) {
        pushLine(`[[@attire ${att.pipelineId}`);
        pushLine(`character: ${ch.pipelineId}`);
        pushLine(`description: ${sanitizeBlockLine(att.description)}`);
        pushLine("]]");
        pushLine("");
      }
    }

    for (const loc of [...project.locations].sort((a, b) => a.pipelineId.localeCompare(b.pipelineId))) {
      pushLine(`[[@location ${loc.pipelineId}`);
      pushLine(`name: ${sanitizeBlockLine(loc.name)}`);
      pushLine(`int_ext: ${loc.intExt}`);
      if (loc.description) pushLine(`description: ${sanitizeBlockLine(loc.description)}`);
      if (loc.anchors.length > 0) {
        pushLine("anchors:");
        for (const a of loc.anchors) {
          pushLine(`  ${a.name}: ${sanitizeBlockLine(a.description)}${a.exclusive ? " [exclusive]" : ""}`);
        }
      }
      pushLine("]]");
      pushLine("");
    }

    for (const obj of [...project.objects].sort((a, b) => a.pipelineId.localeCompare(b.pipelineId))) {
      pushLine(`[[@object ${obj.pipelineId}`);
      pushLine(`name: ${sanitizeBlockLine(obj.name)}`);
      pushLine(`category: ${obj.category}`);
      if (obj.description) pushLine(`description: ${sanitizeBlockLine(obj.description)}`);
      pushLine("]]");
      pushLine("");
    }
  }

  for (const scene of project.scenes) {
    const shotMap = new Map(scene.shots.map((sh) => [sh.uid, sh]));
    const sceneStartLine = lines.length + 1;
    const sceneStartByte = byteOffset;

    if (profile === "pipeline") {
      pushLine(`[[@scene ${scene.pipelineId}`);
      pushLine(`number: ${scene.numberDisplay}`);
      pushLine(`status: ${scene.status}`);
      pushLine("]]");
      pushLine("");
    }

    for (const el of scene.elements) {
      const startLine = lines.length + 1;
      const startByte = byteOffset;

      if (el.type === "shot_marker") {
        if (profile === "pipeline") {
          const shot = el.shotRef ? shotMap.get(el.shotRef) : undefined;
          if (shot) {
            for (const l of formatShotBlock(project, scene, shot)) {
              pushLine(l);
            }
            pushLine("");
            sourcemap.push({
              uid: shot.uid,
              kind: "shot",
              startLine,
              endLine: lines.length,
              startByte,
              endByte: byteOffset,
            });
          }
        }
        continue;
      }

      if (el.type === "note" || el.type === "boneyard" || el.type === "section" || el.type === "synopsis") {
        if (profile === "industry" && !project.config.includeDirectorInIndustryFountain) {
          continue;
        }
      }

      let formatted = el.text;
      switch (el.type) {
        case "scene": {
          const text = el.text.toUpperCase();
          const needsDot = !/^(INT\.|EXT\.|I\/E|INT\/EXT)/i.test(text);
          const numSuffix =
            project.config.includeSceneNumbersInExport && scene.numberDisplay
              ? ` #${scene.numberDisplay}#`
              : "";
          formatted = `${needsDot ? "." : ""}${text}${numSuffix}`;
          break;
        }
        case "character":
          formatted = el.text.toUpperCase();
          break;
        case "dual_dialogue":
          formatted = `${el.text.toUpperCase().replace(/\s*\^$/, "")} ^`;
          break;
        case "transition":
          formatted = /TO:$/.test(el.text.trim().toUpperCase())
            ? el.text.toUpperCase()
            : `> ${el.text.toUpperCase()}`;
          break;
        case "centered":
          formatted = `> ${el.text.trim()} <`;
          break;
        case "lyrics":
          formatted = el.text
            .split("\n")
            .map((l) => (l.startsWith("~") ? l : `~${l}`))
            .join("\n");
          break;
        case "page_break":
          formatted = "===";
          break;
        case "section":
          formatted = el.text.startsWith("#") ? el.text : `# ${el.text}`;
          break;
        case "synopsis":
          formatted = el.text.startsWith("=") ? el.text : `= ${el.text}`;
          break;
        case "note":
          formatted = el.text.startsWith("[[") ? el.text : `[[${el.text}]]`;
          break;
        case "boneyard":
          formatted = el.text.startsWith("/*") ? el.text : `/* ${el.text} */`;
          break;
        default:
          formatted = el.text;
      }

      for (const l of formatted.split("\n")) {
        pushLine(l);
      }

      // Blank line after non-dialogue/parenthetical blocks per Fountain spec
      if (el.type !== "character" && el.type !== "parenthetical") {
        pushLine("");
      }

      sourcemap.push({
        uid: el.uid,
        kind: "element",
        startLine,
        endLine: lines.length,
        startByte,
        endByte: byteOffset,
      });
    }

    sourcemap.push({
      uid: scene.uid,
      kind: "scene",
      startLine: sceneStartLine,
      endLine: lines.length,
      startByte: sceneStartByte,
      endByte: byteOffset,
    });
  }

  return {
    text: lines.join("\n").replace(/\n{3,}$/, "\n"),
    sourcemap,
  };
}

export function scriptedProjectYaml(project: Project): string {
  const lines = [
    `schema_version: 1`,
    `project_uid: ${project.uid}`,
    `title: "${project.title.replace(/"/g, '\\"')}"`,
    `author: "${project.author.replace(/"/g, '\\"')}"`,
    `reference_frame: ${project.config.referenceFrame}`,
    `strict_mode: ${project.config.strictMode}`,
    `paper_size: ${project.config.paperSize}`,
    `defaults:`,
    ...Object.entries(project.config.defaults)
      .sort(([a], [b]) => a.localeCompare(b))
      .map(([k, v]) => `  ${k}: ${v}`),
  ];
  return lines.join("\n") + "\n";
}

export function parseFountainToElements(rawText: string, author = "Writer"): ScriptElement[] {
  const normalized = rawText.replace(/\r\n/g, "\n");
  const lines = normalized.split("\n");
  const elements: ScriptElement[] = [];

  let i = 0;
  // Skip Fountain title page key:value block at very top if present
  if (/^[A-Za-z ]+:\s*/.test(lines[0] ?? "")) {
    while (i < lines.length && lines[i].trim() !== "") {
      i++;
    }
    while (i < lines.length && lines[i].trim() === "") {
      i++;
    }
  }

  let expectDialogue = false;
  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (trimmed === "") {
      expectDialogue = false;
      i++;
      continue;
    }

    // Multi-line note block [[ ... ]]
    if (trimmed.startsWith("[[")) {
      const noteLines = [line];
      while (i + 1 < lines.length && !noteLines[noteLines.length - 1].includes("]]")) {
        i++;
        noteLines.push(lines[i]);
      }
      const joined = noteLines.join("\n");
      if (!/^(\[\[@meta|\[\[@character|\[\[@attire|\[\[@location|\[\[@object|\[\[@scene)/.test(joined)) {
        if (joined.startsWith("[[@shot ")) {
          const idMatch = joined.match(/^\[\[@shot\s+([A-Z0-9_]+)/);
          elements.push(makeElement("shot_marker", idMatch?.[1] ?? "SHOT", author));
        } else {
          elements.push(makeElement("note", joined.replace(/^\[\[|\]\]$/g, "").trim(), author));
        }
      }
      i++;
      continue;
    }

    let type: ElementType = "action";
    let text = trimmed;

    if (trimmed === "===") {
      type = "page_break";
      text = "===";
      expectDialogue = false;
    } else if (/^#{1,6}\s+/.test(trimmed)) {
      type = "section";
      text = trimmed.replace(/^#+\s*/, "");
      expectDialogue = false;
    } else if (trimmed.startsWith("=")) {
      type = "synopsis";
      text = trimmed.replace(/^=\s*/, "");
      expectDialogue = false;
    } else if (/^(INT\.|EXT\.|I\/E|INT\/EXT|\.[A-Z0-9])/i.test(trimmed)) {
      type = "scene";
      text = trimmed.startsWith(".") ? trimmed.slice(1).trim() : trimmed;
      expectDialogue = false;
    } else if (trimmed.startsWith(">") && trimmed.endsWith("<")) {
      type = "centered";
      text = trimmed.slice(1, -1).trim();
      expectDialogue = false;
    } else if (trimmed.startsWith(">") || /^[A-Z\s]+TO:$/.test(trimmed)) {
      type = "transition";
      text = trimmed.startsWith(">") ? trimmed.slice(1).trim() : trimmed;
      expectDialogue = false;
    } else if (trimmed.startsWith("~")) {
      type = "lyrics";
      text = trimmed.slice(1).trim();
      expectDialogue = false;
    } else if (expectDialogue && trimmed.startsWith("(") && trimmed.endsWith(")")) {
      type = "parenthetical";
      text = trimmed;
    } else if (expectDialogue) {
      type = "dialogue";
      text = trimmed;
    } else if (
      trimmed.startsWith("@") ||
      (trimmed === trimmed.toUpperCase() &&
        /[A-Z]/.test(trimmed) &&
        i + 1 < lines.length &&
        lines[i + 1].trim() !== "")
    ) {
      type = trimmed.endsWith("^") ? "dual_dialogue" : "character";
      text = trimmed.replace(/^@/, "").replace(/\s*\^$/, "").trim();
      expectDialogue = true;
    } else {
      type = "action";
      text = trimmed.startsWith("!") ? trimmed.slice(1).trim() : trimmed;
    }

    elements.push(makeElement(type, text, author));
    i++;
  }

  return elements;
}

export function importFountainProject(
  rawText: string,
  title = "Imported Screenplay",
  author = "Writer"
): Project {
  const project = createEmptyProject(title, author);
  const elements = parseFountainToElements(rawText, author);
  const scenes: Scene[] = [];

  const leadingElements: ScriptElement[] = [];
  for (const el of elements) {
    if (el.type === "scene") {
      const headingText = el.text;
      const sc = blankScene(scenes, headingText, author);
      sc.pipelineId = nextScenePipelineId(scenes);
      sc.elements = scenes.length === 0 && leadingElements.length > 0 ? [...leadingElements, el] : [el];
      sc.heading = parseSceneHeading(headingText);
      scenes.push(sc);
    } else if (scenes.length === 0) {
      leadingElements.push(el);
    } else {
      scenes[scenes.length - 1].elements.push(el);
    }
  }
  if (scenes.length === 0 && leadingElements.length > 0) {
    const sc = blankScene([], "INT. IMPORTED SCENE - DAY", author);
    sc.elements = [makeElement("scene", "INT. IMPORTED SCENE - DAY", author), ...leadingElements];
    scenes.push(sc);
  }

  project.scenes = scenes;
  project.updatedAt = stamp();
  return project;
}
