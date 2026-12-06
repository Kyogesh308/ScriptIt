import { ArrowDown, ArrowUp, Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { blankBibleEntry, blankTimelineEvent } from "../model/defaults";
import { BibleEntry, Project, TimelineEvent } from "../model/types";

export function StoryWorkspace({
  project,
  onUpdateProject,
}: {
  project: Project;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Story Prose</h1>
          <p>Free-form development space for treatments, fragments, and prose before screenwriting.</p>
        </div>
      </div>
      <div className="card">
        <textarea
          rows={18}
          className="mono"
          style={{ fontSize: 14, lineHeight: 1.65 }}
          value={project.story}
          placeholder="Write your story treatment or prose fragments here…"
          onChange={(e) => onUpdateProject((p) => ({ ...p, story: e.target.value }))}
        />
      </div>
    </section>
  );
}

export function StoryBibleWorkspace({
  project,
  onUpdateProject,
}: {
  project: Project;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  const updateEntry = (uid: string, updater: (e: BibleEntry) => BibleEntry) => {
    onUpdateProject((p) => ({
      ...p,
      bible: p.bible.map((b) => (b.uid === uid ? updater(b) : b)),
    }));
  };

  const toggleSceneLink = (entry: BibleEntry, sceneUid: string) => {
    const has = entry.sceneRefs.includes(sceneUid);
    updateEntry(entry.uid, (e) => ({
      ...e,
      sceneRefs: has ? e.sceneRefs.filter((id) => id !== sceneUid) : [...e.sceneRefs, sceneUid],
    }));
  };

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Story Bible</h1>
          <p>World rules, themes, symbolism, and research linked to real scenes (fixes F-16).</p>
        </div>
        <button
          className="btn btn-accent"
          onClick={() =>
            onUpdateProject(
              (p) => ({ ...p, bible: [...p.bible, blankBibleEntry()] }),
              "Add story bible entry"
            )
          }
        >
          <Plus size={14} /> Add Entry
        </button>
      </div>

      <div className="grid-auto">
        {project.bible.map((entry) => (
          <article key={entry.uid} className="card">
            <div style={{ display: "flex", gap: 6, marginBottom: 8 }}>
              <select
                style={{ width: 140 }}
                value={entry.category}
                onChange={(e) => updateEntry(entry.uid, (x) => ({ ...x, category: e.target.value }))}
              >
                {["Plot", "World", "Theme", "Symbolism", "Research", "General"].map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
              <input
                value={entry.title}
                onChange={(e) => updateEntry(entry.uid, (x) => ({ ...x, title: e.target.value }))}
              />
              <button
                className="btn btn-danger"
                onClick={() =>
                  onUpdateProject(
                    (p) => ({ ...p, bible: p.bible.filter((b) => b.uid !== entry.uid) }),
                    "Delete bible entry"
                  )
                }
              >
                <Trash2 size={12} />
              </button>
            </div>
            <textarea
              rows={4}
              value={entry.body}
              placeholder="Reference details…"
              onChange={(e) => updateEntry(entry.uid, (x) => ({ ...x, body: e.target.value }))}
            />
            <div style={{ marginTop: 8 }}>
              <label style={{ fontSize: 11, color: "var(--muted)" }}>Tags (comma-separated)</label>
              <input
                value={entry.tags.join(", ")}
                onChange={(e) =>
                  updateEntry(entry.uid, (x) => ({
                    ...x,
                    tags: e.target.value
                      .split(",")
                      .map((t) => t.trim())
                      .filter(Boolean),
                  }))
                }
              />
            </div>
            <div style={{ marginTop: 8 }}>
              <label style={{ fontSize: 11, color: "var(--muted)", display: "block", marginBottom: 4 }}>
                Linked Scenes
              </label>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 4 }}>
                {project.scenes.map((sc) => {
                  const active = entry.sceneRefs.includes(sc.uid);
                  return (
                    <button
                      key={sc.uid}
                      className={`btn mono ${active ? "btn-accent" : ""}`}
                      style={{ fontSize: 10, padding: "2px 6px" }}
                      onClick={() => toggleSceneLink(entry, sc.uid)}
                    >
                      {sc.pipelineId}
                    </button>
                  );
                })}
              </div>
              {entry.unmatchedLinks && (
                <p style={{ fontSize: 11, color: "var(--warning)", marginTop: 4 }}>
                  Migrated unmatched text: {entry.unmatchedLinks}
                </p>
              )}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

export function TimelineWorkspace({
  project,
  onUpdateProject,
}: {
  project: Project;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  const [orderDrafts, setOrderDrafts] = useState<Record<string, string>>({});

  const commitOrder = (ev: TimelineEvent) => {
    const raw = orderDrafts[ev.uid];
    if (raw === undefined) return;
    const num = Math.max(1, Number.parseInt(raw, 10) || 1);
    onUpdateProject(
      (p) => ({
        ...p,
        timeline: p.timeline
          .map((t) => (t.uid === ev.uid ? { ...t, order: num } : t))
          .sort((a, b) => a.order - b.order),
      }),
      "Reorder timeline event"
    );
    setOrderDrafts((d) => {
      const next = { ...d };
      delete next[ev.uid];
      return next;
    });
  };

  const moveEvent = (idx: number, delta: -1 | 1) => {
    const sorted = [...project.timeline].sort((a, b) => a.order - b.order);
    const target = idx + delta;
    if (target < 0 || target >= sorted.length) return;
    const [item] = sorted.splice(idx, 1);
    sorted.splice(target, 0, item);
    const renumbered = sorted.map((ev, i) => ({ ...ev, order: i + 1 }));
    onUpdateProject((p) => ({ ...p, timeline: renumbered }), "Move timeline event");
  };

  const sorted = [...project.timeline].sort((a, b) => a.order - b.order);

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Story Timeline</h1>
          <p>
            Chronological order of story events. Numeric order commits on blur/Enter so rows never
            jump mid-typing (fixes BUG-05 / F-12).
          </p>
        </div>
        <button
          className="btn btn-accent"
          onClick={() =>
            onUpdateProject(
              (p) => ({
                ...p,
                timeline: [...p.timeline, blankTimelineEvent(p.timeline.length + 1)],
              }),
              "Add timeline event"
            )
          }
        >
          <Plus size={14} /> Add Event
        </button>
      </div>

      {sorted.map((ev, idx) => (
        <article key={ev.uid} className="card">
          <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 8 }}>
            <input
              aria-label="Event order"
              type="number"
              min={1}
              style={{ width: 64 }}
              value={orderDrafts[ev.uid] ?? String(ev.order)}
              onChange={(e) => setOrderDrafts((d) => ({ ...d, [ev.uid]: e.target.value }))}
              onBlur={() => commitOrder(ev)}
              onKeyDown={(e) => {
                if (e.key === "Enter") commitOrder(ev);
              }}
            />
            <input
              value={ev.label}
              placeholder="Event label"
              onChange={(e) =>
                onUpdateProject((p) => ({
                  ...p,
                  timeline: p.timeline.map((t) =>
                    t.uid === ev.uid ? { ...t, label: e.target.value } : t
                  ),
                }))
              }
            />
            <input
              style={{ width: 200 }}
              value={ev.storyTime}
              placeholder="Story time (e.g. Day 3, 23:42)"
              onChange={(e) =>
                onUpdateProject((p) => ({
                  ...p,
                  timeline: p.timeline.map((t) =>
                    t.uid === ev.uid ? { ...t, storyTime: e.target.value } : t
                  ),
                }))
              }
            />
            <button className="btn" disabled={idx === 0} onClick={() => moveEvent(idx, -1)}>
              <ArrowUp size={12} />
            </button>
            <button
              className="btn"
              disabled={idx === sorted.length - 1}
              onClick={() => moveEvent(idx, 1)}
            >
              <ArrowDown size={12} />
            </button>
            <button
              className="btn btn-danger"
              onClick={() =>
                onUpdateProject(
                  (p) => ({ ...p, timeline: p.timeline.filter((t) => t.uid !== ev.uid) }),
                  "Delete timeline event"
                )
              }
            >
              <Trash2 size={12} />
            </button>
          </div>
          <textarea
            rows={2}
            value={ev.detail}
            placeholder="What happens and why it matters"
            onChange={(e) =>
              onUpdateProject((p) => ({
                ...p,
                timeline: p.timeline.map((t) =>
                  t.uid === ev.uid ? { ...t, detail: e.target.value } : t
                ),
              }))
            }
          />
        </article>
      ))}
    </section>
  );
}

export function ContinuityWorkspace({ project }: { project: Project }) {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Continuity Board</h1>
          <p>
            Scene-by-scene continuity strip across characters, props, and sets. Add changes in any
            scene&apos;s Direction Drawer → Continuity.
          </p>
        </div>
      </div>
      {project.scenes.map((sc) => (
        <div key={sc.uid} className="card">
          <strong className="mono">{sc.pipelineId}</strong> · {sc.heading.raw}
          {sc.continuity.length === 0 ? (
            <p style={{ color: "var(--muted)", margin: "6px 0 0", fontSize: 12 }}>
              No continuity changes recorded in this scene.
            </p>
          ) : (
            <ul style={{ margin: "8px 0 0", paddingLeft: 18 }}>
              {sc.continuity.map((c) => (
                <li key={c.uid}>
                  <strong>[{c.kind}]</strong> <span className="mono">{c.entityRef}</span>: {c.state}{" "}
                  {c.causeNote ? `(${c.causeNote})` : ""}
                </li>
              ))}
            </ul>
          )}
        </div>
      ))}
    </section>
  );
}
