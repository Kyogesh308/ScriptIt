import { Archive, Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { blankCharacter } from "../model/defaults";
import { getCharacterStats } from "../model/derived";
import { suggestAttirePipelineId, uid } from "../model/ids";
import { Character, Project } from "../model/types";

export function CharactersWorkspace({
  project,
  authorName,
  onUpdateProject,
}: {
  project: Project;
  authorName: string;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  const [showArchived, setShowArchived] = useState(false);

  const visible = project.characters.filter((c) => (showArchived ? true : !c.archived));

  const addCharacter = () => {
    const ch = blankCharacter(project.characters, "New Character", authorName);
    onUpdateProject((p) => ({ ...p, characters: [...p.characters, ch] }), "Add character");
  };

  const updateChar = (cUid: string, updater: (c: Character) => Character) => {
    onUpdateProject((p) => ({
      ...p,
      characters: p.characters.map((c) => (c.uid === cUid ? updater(c) : c)),
    }));
  };

  const deleteOrArchive = (ch: Character) => {
    const stats = getCharacterStats(project, ch);
    if (stats.sceneCount > 0) {
      updateChar(ch.uid, (c) => ({ ...c, archived: true }));
      return;
    }
    onUpdateProject(
      (p) => ({ ...p, characters: p.characters.filter((c) => c.uid !== ch.uid) }),
      `Delete character ${ch.name}`
    );
  };

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Characters</h1>
          <p>
            Every character attribute has its own dedicated field (fixes BUG-01/02). Includes pipeline
            appearance, attire variants, and voice notes.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <label style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 12 }}>
            <input
              type="checkbox"
              style={{ width: "auto" }}
              checked={showArchived}
              onChange={(e) => setShowArchived(e.target.checked)}
            />
            Show archived
          </label>
          <button className="btn btn-accent" onClick={addCharacter}>
            <Plus size={14} /> Add Character
          </button>
        </div>
      </div>

      <div className="grid-auto">
        {visible.map((ch) => {
          const stats = getCharacterStats(project, ch);
          return (
            <article key={ch.uid} className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                <span className="mono badge badge-accent">{ch.pipelineId}</span>
                <div style={{ display: "flex", gap: 6 }}>
                  <button
                    className="btn"
                    title="Archive / Unarchive"
                    onClick={() => updateChar(ch.uid, (c) => ({ ...c, archived: !c.archived }))}
                  >
                    <Archive size={12} /> {ch.archived ? "Unarchive" : "Archive"}
                  </button>
                  <button
                    className="btn btn-danger"
                    title={stats.sceneCount > 0 ? "Referenced in scenes (will archive)" : "Delete character"}
                    onClick={() => deleteOrArchive(ch)}
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
              </div>

              <div className="grid-2" style={{ marginBottom: 8 }}>
                <div>
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Name</label>
                  <input
                    value={ch.name}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, name: e.target.value }))}
                  />
                </div>
                <div>
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Role</label>
                  <input
                    value={ch.role}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, role: e.target.value }))}
                  />
                </div>
              </div>

              <p style={{ fontSize: 11, color: "var(--info)", margin: "0 0 8px" }}>
                Derived: {stats.sceneCount} scene(s) · {stats.dialogueLines} lines ({stats.dialogueWords} words)
                {stats.firstAppearance ? ` · ${stats.firstAppearance}→${stats.lastAppearance}` : ""}
              </p>

              <div className="field-group">
                <label style={{ fontSize: 11, color: "var(--muted)" }}>Traits</label>
                <input
                  value={ch.traits}
                  onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, traits: e.target.value }))}
                />
              </div>

              <div className="grid-2">
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Goals</label>
                  <textarea
                    rows={2}
                    value={ch.goals}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, goals: e.target.value }))}
                  />
                </div>
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Fears</label>
                  <textarea
                    rows={2}
                    value={ch.fears}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, fears: e.target.value }))}
                  />
                </div>
              </div>

              <div className="grid-2">
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Backstory</label>
                  <textarea
                    rows={2}
                    value={ch.backstory}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, backstory: e.target.value }))}
                  />
                </div>
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Arc</label>
                  <textarea
                    rows={2}
                    value={ch.arc}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, arc: e.target.value }))}
                  />
                </div>
              </div>

              <div className="field-group">
                <label style={{ fontSize: 11, color: "var(--muted)" }}>Appearance Summary (P)</label>
                <input
                  value={ch.appearance.summary}
                  placeholder="Build, face, hair, distinguishing features"
                  onChange={(e) =>
                    updateChar(ch.uid, (c) => ({
                      ...c,
                      appearance: { ...c.appearance, summary: e.target.value },
                    }))
                  }
                />
              </div>

              <div className="grid-2">
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Voice Style</label>
                  <input
                    value={ch.voice.style}
                    onChange={(e) =>
                      updateChar(ch.uid, (c) => ({
                        ...c,
                        voice: { ...c.voice, style: e.target.value },
                      }))
                    }
                  />
                </div>
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Voice Note (P)</label>
                  <input
                    value={ch.voice.voiceNote}
                    onChange={(e) =>
                      updateChar(ch.uid, (c) => ({
                        ...c,
                        voice: { ...c.voice, voiceNote: e.target.value },
                      }))
                    }
                  />
                </div>
              </div>

              <div className="grid-2">
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Motifs</label>
                  <input
                    value={ch.motifs}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, motifs: e.target.value }))}
                  />
                </div>
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Notes</label>
                  <input
                    value={ch.notes}
                    onChange={(e) => updateChar(ch.uid, (c) => ({ ...c, notes: e.target.value }))}
                  />
                </div>
              </div>

              {/* Attires */}
              <div style={{ borderTop: "1px solid var(--border)", paddingTop: 8, marginTop: 6 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
                  <strong style={{ fontSize: 11 }}>Attires (P)</strong>
                  <button
                    className="btn"
                    style={{ fontSize: 11, padding: "2px 6px" }}
                    onClick={() =>
                      updateChar(ch.uid, (c) => ({
                        ...c,
                        attires: [
                          ...c.attires,
                          {
                            uid: uid(),
                            pipelineId: suggestAttirePipelineId(
                              c.pipelineId,
                              `Outfit ${c.attires.length + 1}`,
                              c.attires.map((a) => a.pipelineId)
                            ),
                            pipelineIdFrozen: false,
                            name: `Outfit ${c.attires.length + 1}`,
                            description: "",
                            sceneRefs: [],
                            isDefault: c.attires.length === 0,
                          },
                        ],
                      }))
                    }
                  >
                    + Attire
                  </button>
                </div>
                {ch.attires.map((att) => (
                  <div key={att.uid} style={{ display: "flex", gap: 4, marginBottom: 4 }}>
                    <span className="mono" style={{ fontSize: 10, padding: "6px 4px", color: "var(--muted)" }}>
                      {att.pipelineId}
                    </span>
                    <input
                      value={att.description}
                      placeholder="Attire description"
                      onChange={(e) =>
                        updateChar(ch.uid, (c) => ({
                          ...c,
                          attires: c.attires.map((a) =>
                            a.uid === att.uid ? { ...a, description: e.target.value } : a
                          ),
                        }))
                      }
                    />
                  </div>
                ))}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
