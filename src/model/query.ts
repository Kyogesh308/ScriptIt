import { lintProject } from "./lint";
import { Project, Scene } from "./types";

export interface QueryHit {
  uid: string;
  kind: "element" | "shot" | "scene_note" | "bible" | "character" | "location";
  sceneUid?: string;
  sceneLabel: string;
  elementUid?: string;
  shotUid?: string;
  fieldLabel: string;
  excerpt: string;
}

interface Term {
  negated: boolean;
  field?: string;
  value: string;
  prefix: boolean;
}

type Token =
  | { type: "AND" | "OR" | "NOT" | "LPAREN" | "RPAREN" }
  | { type: "TERM"; field?: string; value: string; prefix: boolean };

function tokenize(input: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  while (i < input.length) {
    if (/\s/.test(input[i])) {
      i++;
      continue;
    }
    if (input[i] === "(") {
      tokens.push({ type: "LPAREN" });
      i++;
      continue;
    }
    if (input[i] === ")") {
      tokens.push({ type: "RPAREN" });
      i++;
      continue;
    }
    if (input[i] === "-") {
      tokens.push({ type: "NOT" });
      i++;
      continue;
    }

    let word = "";
    if (input[i] === '"') {
      i++;
      while (i < input.length && input[i] !== '"') {
        word += input[i++];
      }
      i++; // skip closing quote
      tokens.push({ type: "TERM", value: word, prefix: false });
      continue;
    }

    while (i < input.length && !/[\s()]/.test(input[i])) {
      if (input[i] === '"') {
        i++;
        while (i < input.length && input[i] !== '"') {
          word += input[i++];
        }
        i++;
      } else {
        word += input[i++];
      }
    }

    const upper = word.toUpperCase();
    if (upper === "AND") {
      tokens.push({ type: "AND" });
    } else if (upper === "OR") {
      tokens.push({ type: "OR" });
    } else if (upper === "NOT") {
      tokens.push({ type: "NOT" });
    } else {
      const colon = word.indexOf(":");
      if (colon > 0) {
        const field = word.slice(0, colon).toLowerCase();
        let val = word.slice(colon + 1);
        const prefix = val.endsWith("*");
        if (prefix) val = val.slice(0, -1);
        tokens.push({ type: "TERM", field, value: val, prefix });
      } else {
        const prefix = word.endsWith("*");
        const val = prefix ? word.slice(0, -1) : word;
        tokens.push({ type: "TERM", value: val, prefix });
      }
    }
  }
  return tokens;
}

interface SearchableRow {
  hit: QueryHit;
  fields: Record<string, string>;
  allText: string;
}

function buildRows(project: Project): SearchableRow[] {
  const rows: SearchableRow[] = [];
  const locMap = new Map(project.locations.map((l) => [l.uid, l]));
  const charMap = new Map(project.characters.map((c) => [c.uid, c]));
  const unresolvedScenes = new Set(
    lintProject(project)
      .filter((f) => f.severity === "error" || f.code.startsWith("E-"))
      .map((f) => f.sceneUid)
      .filter(Boolean)
  );

  for (const scene of project.scenes) {
    const loc = scene.heading.locationRef ? locMap.get(scene.heading.locationRef) : undefined;
    const readyTag = unresolvedScenes.has(scene.uid) ? "unresolved" : "ready";
    const sceneLabel = `${scene.pipelineId} · ${scene.heading.raw}`;
    const baseFields: Record<string, string> = {
      scene: `${scene.pipelineId} ${scene.numberDisplay} ${scene.heading.raw}`,
      loc: `${loc?.pipelineId ?? ""} ${loc?.name ?? ""} ${scene.heading.locationText}`,
      tag: scene.tags.join(" "),
      status: scene.status,
      ready: readyTag,
      intent: `${scene.intent.purpose} ${scene.intent.valueShift} ${scene.intent.subtext}`,
      note: Object.values(scene.directorNotes).join(" "),
      light: scene.directorNotes.lighting,
      sound: scene.directorNotes.music,
    };

    let currentChar = "";
    for (const el of scene.elements) {
      if (el.type === "character") {
        currentChar = el.text.trim();
      }
      const charObj = el.speakerRef ? charMap.get(el.speakerRef) : undefined;
      const fields: Record<string, string> = {
        ...baseFields,
        char: `${currentChar} ${charObj?.pipelineId ?? ""} ${charObj?.name ?? ""}`,
        dialogue: el.type === "dialogue" ? el.text : "",
        action: el.type === "action" ? el.text : "",
      };
      rows.push({
        hit: {
          uid: `el-${el.uid}`,
          kind: "element",
          sceneUid: scene.uid,
          sceneLabel,
          elementUid: el.uid,
          fieldLabel: el.type.toUpperCase(),
          excerpt: el.text.slice(0, 140),
        },
        fields,
        allText: `${el.text} ${Object.values(fields).join(" ")}`.toLowerCase(),
      });
    }

    for (const shot of scene.shots) {
      const shotLoc = shot.locationRef ? locMap.get(shot.locationRef) : loc;
      const anchorEntries = Object.entries(shot.namedAnchors)
        .map(([k, v]) => `${k} ${v}`)
        .join(" ");
      const fields: Record<string, string> = {
        ...baseFields,
        shot: `${shot.pipelineId} ${shot.storyboard}`,
        loc: `${shotLoc?.pipelineId ?? ""} ${shotLoc?.name ?? ""}`,
        anchor: anchorEntries,
        char: Object.keys(shot.namedAnchors).join(" "),
        prop: Object.keys(shot.namedAnchors)
          .filter((k) => k.startsWith("OBJ_"))
          .join(" "),
        camera: `${shot.camera.size} ${shot.camera.angle} ${shot.camera.movement} ${shot.camera.lensMm ?? ""}`,
        angle: shot.camera.angle,
        move: shot.camera.movement,
        light: shot.lighting,
        sound: `${shot.sound.ambience} ${shot.sound.sfx} ${shot.sound.musicCue}`,
        note: `${shot.intentNote} ${shot.compositionNote}`,
        status: shot.status,
      };
      rows.push({
        hit: {
          uid: `sh-${shot.uid}`,
          kind: "shot",
          sceneUid: scene.uid,
          sceneLabel,
          shotUid: shot.uid,
          fieldLabel: shot.pipelineId,
          excerpt: shot.storyboard || `${shot.camera.size} ${shot.camera.angle}`.trim() || "(empty shot)",
        },
        fields,
        allText: `${shot.storyboard} ${Object.values(fields).join(" ")}`.toLowerCase(),
      });
    }
  }

  for (const prop of project.objects) {
    rows.push({
      hit: {
        uid: `obj-${prop.uid}`,
        kind: "location",
        sceneLabel: "Locations & Props",
        fieldLabel: prop.pipelineId,
        excerpt: `${prop.name}: ${prop.description}`,
      },
      fields: { prop: `${prop.pipelineId} ${prop.name} ${prop.description}` },
      allText: `${prop.pipelineId} ${prop.name} ${prop.description} ${prop.stateNotes}`.toLowerCase(),
    });
  }

  for (const entry of project.bible) {
    rows.push({
      hit: {
        uid: `bib-${entry.uid}`,
        kind: "bible",
        sceneLabel: "Story Bible",
        fieldLabel: entry.category,
        excerpt: `${entry.title} — ${entry.body.slice(0, 100)}`,
      },
      fields: { tag: entry.tags.join(" "), note: entry.body },
      allText: `${entry.category} ${entry.title} ${entry.body} ${entry.tags.join(" ")}`.toLowerCase(),
    });
  }

  return rows;
}

function matchTerm(row: SearchableRow, term: Term): boolean {
  const needle = term.value.toLowerCase();
  if (!needle) return true;
  const haystack = term.field ? (row.fields[term.field] ?? "").toLowerCase() : row.allText;
  const matched = term.prefix ? haystack.split(/\s+/).some((w) => w.startsWith(needle)) : haystack.includes(needle);
  return term.negated ? !matched : matched;
}

export function searchProject(project: Project, query: string): QueryHit[] {
  const trimmed = query.trim();
  if (!trimmed) return [];
  const tokens = tokenize(trimmed);
  const rows = buildRows(project);

  return rows
    .filter((row) => {
      let pos = 0;

      const parseExpr = (): boolean => {
        let left = parseAnd();
        while (pos < tokens.length && tokens[pos].type === "OR") {
          pos++;
          const right = parseAnd();
          left = left || right;
        }
        return left;
      };

      const parseAnd = (): boolean => {
        let left = parseFactor();
        while (
          pos < tokens.length &&
          tokens[pos].type !== "OR" &&
          tokens[pos].type !== "RPAREN"
        ) {
          if (tokens[pos].type === "AND") pos++;
          const right = parseFactor();
          left = left && right;
        }
        return left;
      };

      const parseFactor = (): boolean => {
        let negated = false;
        while (pos < tokens.length && tokens[pos].type === "NOT") {
          negated = !negated;
          pos++;
        }
        if (pos >= tokens.length) return true;
        const tok = tokens[pos];
        if (tok.type === "LPAREN") {
          pos++;
          const inner = parseExpr();
          if (pos < tokens.length && tokens[pos].type === "RPAREN") pos++;
          return negated ? !inner : inner;
        }
        if (tok.type === "TERM") {
          pos++;
          return matchTerm(row, {
            negated,
            field: tok.field,
            value: tok.value,
            prefix: tok.prefix,
          });
        }
        pos++;
        return true;
      };

      return parseExpr();
    })
    .map((r) => r.hit);
}
