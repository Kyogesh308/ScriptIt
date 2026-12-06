import { ArrowDown, ArrowUp, Camera, Copy, Eye, EyeOff, Plus, Trash2 } from "lucide-react";
import { ClipboardEvent, KeyboardEvent, useRef, useState } from "react";
import { parseFountainToElements } from "../export/fountain";
import { blankLocation, blankShot, formatSceneHeading, makeElement } from "../model/defaults";
import { getSceneSummary } from "../model/derived";
import { ELEMENT_LABELS } from "../model/schema";
import { ElementType, Project, Scene, ScriptElement } from "../model/types";

const CYCLE_ORDER: ElementType[] = [
  "scene",
  "action",
  "character",
  "dialogue",
  "parenthetical",
  "transition",
  "dual_dialogue",
  "centered",
  "lyrics",
  "note",
  "synopsis",
  "section",
  "boneyard",
  "page_break",
  "shot_marker",
];

function nextLogicalType(current: ElementType): ElementType {
  switch (current) {
    case "scene":
      return "action";
    case "character":
    case "dual_dialogue":
    case "parenthetical":
      return "dialogue";
    case "dialogue":
      return "action";
    case "transition":
      return "scene";
    default:
      return "action";
  }
}

interface ScreenplayEditorProps {
  project: Project;
  scene: Scene;
  authorName: string;
  darkPage: boolean;
  onToggleDarkPage: () => void;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
  onSelectShot: (shotUid: string) => void;
}

export function ScreenplayEditor({
  project,
  scene,
  authorName,
  darkPage,
  onToggleDarkPage,
  onUpdateProject,
  onSelectShot,
}: ScreenplayEditorProps) {
  const [hideNotes, setHideNotes] = useState(false);
  const inputRefs = useRef<Record<string, HTMLTextAreaElement | null>>({});
  const summary = getSceneSummary(project, scene);

  const focusBlock = (uid: string) => {
    window.requestAnimationFrame(() => {
      inputRefs.current[uid]?.focus();
    });
  };

  const updateScene = (updater: (sc: Scene) => Scene, opLabel?: string) => {
    onUpdateProject(
      (p) => ({
        ...p,
        scenes: p.scenes.map((sc) => (sc.uid === scene.uid ? updater(sc) : sc)),
      }),
      opLabel
    );
  };

  const updateHeading = (patch: Partial<Scene["heading"]>) => {
    updateScene((sc) => {
      const nextHeading = { ...sc.heading, ...patch };
      nextHeading.raw = formatSceneHeading(nextHeading);
      return {
        ...sc,
        heading: nextHeading,
      };
    }, "Update scene heading");
  };

  const linkOrCreateLocation = (locName: string) => {
    const clean = locName.trim();
    if (!clean) return;
    const existing = project.locations.find(
      (l) => l.name.toLowerCase() === clean.toLowerCase()
    );
    if (existing) {
      updateHeading({ locationRef: existing.uid, locationText: existing.name });
      return;
    }
    const created = blankLocation(project.locations, clean, authorName);
    created.intExt = scene.heading.intExt || "INT.";
    onUpdateProject(
      (p) => ({
        ...p,
        locations: [...p.locations, created],
        scenes: p.scenes.map((sc) =>
          sc.uid === scene.uid
            ? {
                ...sc,
                heading: {
                  ...sc.heading,
                  locationRef: created.uid,
                  locationText: created.name,
                  raw: formatSceneHeading({
                    ...sc.heading,
                    locationRef: created.uid,
                    locationText: created.name,
                  }),
                },
              }
            : sc
        ),
      }),
      `Create location ${created.pipelineId}`
    );
  };

  const insertShotMarker = (afterIndex: number) => {
    const shot = blankShot(
      project.scenes,
      scene.heading.locationRef,
      authorName
    );
    const marker = makeElement("shot_marker", shot.pipelineId, authorName);
    marker.shotRef = shot.uid;

    updateScene((sc) => {
      const nextElements = [...sc.elements];
      nextElements.splice(afterIndex + 1, 0, marker);
      return {
        ...sc,
        shots: [...sc.shots, shot],
        elements: nextElements,
      };
    }, `Insert shot ${shot.pipelineId}`);
    onSelectShot(shot.uid);
    focusBlock(marker.uid);
  };

  const updateElement = (elUid: string, patch: Partial<ScriptElement>) => {
    if (patch.text?.trim().toLowerCase() === "/shot") {
      const idx = scene.elements.findIndex((e) => e.uid === elUid);
      const shot = blankShot(project.scenes, scene.heading.locationRef, authorName);
      updateScene((sc) => ({
        ...sc,
        shots: [...sc.shots, shot],
        elements: sc.elements.map((e, i) =>
          i === idx
            ? { ...e, type: "shot_marker", text: shot.pipelineId, shotRef: shot.uid }
            : e
        ),
      }), `Insert shot ${shot.pipelineId}`);
      onSelectShot(shot.uid);
      return;
    }

    updateScene((sc) => ({
      ...sc,
      elements: sc.elements.map((el) => {
        if (el.uid !== elUid) return el;
        const next = { ...el, ...patch, rev: el.rev + 1 };
        // Auto-detect Fountain shortcuts on text change
        if (patch.text !== undefined && el.type === "action") {
          const t = patch.text;
          if (/^(INT\.|EXT\.|I\/E)\s+/i.test(t)) next.type = "scene";
          else if (/^>\s*.+<$/.test(t.trim())) next.type = "centered";
          else if (t.startsWith(">") && !t.endsWith("<")) next.type = "transition";
        }
        // Resolve character speakerRef if cue matches
        if (next.type === "character" || next.type === "dual_dialogue") {
          const cleanCue = next.text.replace(/\s*\([^)]*\)\s*$/, "").trim().toUpperCase();
          const char = project.characters.find(
            (c) =>
              c.name.toUpperCase() === cleanCue ||
              c.cueNames.some((cn) => cn.toUpperCase() === cleanCue)
          );
          next.speakerRef = char?.uid;
        }
        return next;
      }),
    }));
  };

  const handleKeyDown = (
    e: KeyboardEvent<HTMLTextAreaElement>,
    el: ScriptElement,
    index: number
  ) => {
    if (scene.locked) return;

    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      const nextEl = makeElement(nextLogicalType(el.type), "", authorName);
      updateScene((sc) => {
        const nextElements = [...sc.elements];
        nextElements.splice(index + 1, 0, nextEl);
        return { ...sc, elements: nextElements };
      });
      focusBlock(nextEl.uid);
    } else if (e.key === "Tab") {
      e.preventDefault();
      const pos = CYCLE_ORDER.indexOf(el.type);
      const nextPos = e.shiftKey
        ? (pos - 1 + CYCLE_ORDER.length) % CYCLE_ORDER.length
        : (pos + 1) % CYCLE_ORDER.length;
      updateElement(el.uid, { type: CYCLE_ORDER[nextPos] });
    } else if (e.key === "Backspace" && el.text === "" && scene.elements.length > 1) {
      e.preventDefault();
      const prevUid = scene.elements[Math.max(0, index - 1)]?.uid;
      updateScene((sc) => ({
        ...sc,
        elements: sc.elements.filter((item) => item.uid !== el.uid),
      }), "Delete screenplay block");
      if (prevUid) focusBlock(prevUid);
    }
  };

  const handlePaste = (e: ClipboardEvent<HTMLTextAreaElement>, index: number) => {
    const pasted = e.clipboardData.getData("text/plain");
    if (!pasted.includes("\n")) return;
    e.preventDefault();
    const parsed = parseFountainToElements(pasted, authorName);
    if (parsed.length === 0) return;
    updateScene((sc) => {
      const nextElements = [...sc.elements];
      nextElements.splice(index + 1, 0, ...parsed);
      return { ...sc, elements: nextElements };
    }, "Paste Fountain text");
  };

  const moveBlock = (index: number, delta: -1 | 1) => {
    const target = index + delta;
    if (target < 0 || target >= scene.elements.length) return;
    updateScene((sc) => {
      const arr = [...sc.elements];
      const [item] = arr.splice(index, 1);
      arr.splice(target, 0, item);
      return { ...sc, elements: arr };
    }, "Reorder block");
  };

  const duplicateBlock = (index: number) => {
    const src = scene.elements[index];
    const copy = makeElement(src.type, src.text, authorName);
    updateScene((sc) => {
      const arr = [...sc.elements];
      arr.splice(index + 1, 0, copy);
      return { ...sc, elements: arr };
    }, "Duplicate block");
    focusBlock(copy.uid);
  };

  const deleteBlock = (elUid: string) => {
    if (scene.elements.length <= 1) return;
    updateScene(
      (sc) => ({ ...sc, elements: sc.elements.filter((e) => e.uid !== elUid) }),
      "Delete block"
    );
  };

  const visibleElements = hideNotes
    ? scene.elements.filter(
        (el) => el.type !== "note" && el.type !== "boneyard" && el.type !== "synopsis"
      )
    : scene.elements;

  return (
    <div>
      {/* Structured Scene Heading & Toolbar (fixes F-08) */}
      <div className="screenplay-toolbar">
        <div style={{ display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
          <span className="mono badge badge-accent">{scene.pipelineId}</span>
          <select
            aria-label="INT/EXT"
            style={{ width: 82 }}
            value={scene.heading.intExt}
            disabled={scene.locked}
            onChange={(e) =>
              updateHeading({ intExt: e.target.value as Scene["heading"]["intExt"] })
            }
          >
            <option value="INT.">INT.</option>
            <option value="EXT.">EXT.</option>
            <option value="I/E">I/E</option>
            <option value="">Free</option>
          </select>
          <input
            aria-label="Scene location"
            list="scriptit-locations"
            style={{ width: 170 }}
            value={scene.heading.locationText}
            disabled={scene.locked}
            placeholder="Location…"
            onChange={(e) => {
              const matched = project.locations.find(
                (l) => l.name.toLowerCase() === e.target.value.trim().toLowerCase()
              );
              updateHeading({
                locationText: e.target.value,
                locationRef: matched?.uid ?? null,
              });
            }}
          />
          {!scene.heading.locationRef && scene.heading.locationText.trim() && (
            <button
              className="btn"
              title="Create linked Location record"
              onClick={() => linkOrCreateLocation(scene.heading.locationText)}
            >
              + Link Location
            </button>
          )}
          <input
            aria-label="Time of day"
            style={{ width: 110 }}
            value={scene.heading.timeOfDay}
            disabled={scene.locked}
            placeholder="DAY / NIGHT"
            onChange={(e) => updateHeading({ timeOfDay: e.target.value })}
          />
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <button
            className="btn"
            onClick={() => insertShotMarker(scene.elements.length - 1)}
            disabled={scene.locked}
            title="Insert Shot Marker (/shot)"
          >
            <Camera size={13} /> + Shot
          </button>
          <button
            className="btn"
            onClick={() => setHideNotes((v) => !v)}
            title="Toggle notes/synopses visibility"
          >
            {hideNotes ? <Eye size={13} /> : <EyeOff size={13} />}
            {hideNotes ? "Show notes" : "Clean view"}
          </button>
          <button className="btn" onClick={onToggleDarkPage}>
            {darkPage ? "Paper Page" : "Dark Page"}
          </button>
        </div>
      </div>

      {/* Autocomplete datalists (SR-ED-05) */}
      <datalist id="scriptit-characters">
        {project.characters
          .filter((c) => !c.archived)
          .map((c) => (
            <option key={c.uid} value={c.name.toUpperCase()} />
          ))}
      </datalist>
      <datalist id="scriptit-locations">
        {project.locations.map((l) => (
          <option key={l.uid} value={l.name.toUpperCase()} />
        ))}
      </datalist>

      {/* Screenplay Page (UI.md §4: #FBFAF7 off-white page by default) */}
      <div className="script-paper">
        <div className="script-page-header">
          <span>
            SCENE {scene.numberDisplay} · {scene.heading.raw}
          </span>
          <span>
            ~{summary.estimatedPages} pp ({summary.estimatedEighths}/8) · {summary.wordCount} words ·{" "}
            {summary.shotCount} shots
          </span>
        </div>

        {scene.locked && (
          <div
            style={{
              padding: "6px 10px",
              marginBottom: 12,
              border: "1px solid var(--warning)",
              borderRadius: 4,
              fontFamily: "var(--font-sans)",
              fontSize: 12,
            }}
          >
            Scene is locked. Unlock it in the navigator or Direction drawer to edit.
          </div>
        )}

        {visibleElements.map((el, idx) => (
          <div key={el.uid} className={`block-row type-${el.type}`}>
            <select
              className="block-type-pill"
              aria-label={`Block ${idx + 1} element type`}
              value={el.type}
              disabled={scene.locked}
              onChange={(e) => updateElement(el.uid, { type: e.target.value as ElementType })}
            >
              {CYCLE_ORDER.map((t) => (
                <option key={t} value={t}>
                  {ELEMENT_LABELS[t]}
                </option>
              ))}
            </select>

            {el.type === "shot_marker" ? (
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  padding: "4px 6px",
                  fontFamily: "var(--font-sans)",
                  fontSize: 12,
                }}
              >
                <span className="mono" style={{ fontWeight: 700 }}>
                  SHOT MARKER · {el.text}
                </span>
                {el.shotRef && (
                  <button
                    className="btn"
                    style={{ fontSize: 11, padding: "2px 8px" }}
                    onClick={() => onSelectShot(el.shotRef!)}
                  >
                    Open in Shot Planner
                  </button>
                )}
              </div>
            ) : (
              <textarea
                ref={(node) => {
                  inputRefs.current[el.uid] = node;
                }}
                className="block-input"
                aria-label={`${ELEMENT_LABELS[el.type]} block`}
                rows={Math.max(1, el.text.split("\n").length)}
                value={el.text}
                disabled={scene.locked}
                placeholder={ELEMENT_LABELS[el.type]}
                onChange={(e) => updateElement(el.uid, { text: e.target.value })}
                onKeyDown={(e) => handleKeyDown(e, el, idx)}
                onPaste={(e) => handlePaste(e, idx)}
              />
            )}

            <div className="block-actions">
              <button
                className="icon-btn"
                title="Move up"
                disabled={scene.locked || idx === 0}
                onClick={() => moveBlock(idx, -1)}
              >
                <ArrowUp size={12} />
              </button>
              <button
                className="icon-btn"
                title="Move down"
                disabled={scene.locked || idx === visibleElements.length - 1}
                onClick={() => moveBlock(idx, 1)}
              >
                <ArrowDown size={12} />
              </button>
              <button
                className="icon-btn"
                title="Duplicate"
                disabled={scene.locked}
                onClick={() => duplicateBlock(idx)}
              >
                <Copy size={12} />
              </button>
              <button
                className="icon-btn"
                title="Delete block"
                disabled={scene.locked || scene.elements.length <= 1}
                onClick={() => deleteBlock(el.uid)}
              >
                <Trash2 size={12} />
              </button>
            </div>
          </div>
        ))}

        <div style={{ marginTop: 18, display: "flex", gap: 8 }}>
          <button
            className="btn"
            disabled={scene.locked}
            onClick={() => {
              const el = makeElement("action", "", authorName);
              updateScene((sc) => ({ ...sc, elements: [...sc.elements, el] }));
              focusBlock(el.uid);
            }}
          >
            <Plus size={13} /> Add block
          </button>
          <button
            className="btn"
            disabled={scene.locked}
            onClick={() => insertShotMarker(scene.elements.length - 1)}
          >
            <Camera size={13} /> Insert Shot Marker
          </button>
        </div>
      </div>
    </div>
  );
}
