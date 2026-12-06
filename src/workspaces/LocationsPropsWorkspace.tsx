import { Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { ProvenanceBadge } from "../components/ProvenanceBadge";
import { blankLocation, blankObject } from "../model/defaults";
import { isValidAnchorName, toLowerSnake, uid } from "../model/ids";
import { Location, Project, PropObject } from "../model/types";

export function LocationsPropsWorkspace({
  project,
  authorName,
  onUpdateProject,
}: {
  project: Project;
  authorName: string;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  const [anchorDraft, setAnchorDraft] = useState<Record<string, { name: string; desc: string }>>({});

  const updateLoc = (locUid: string, updater: (l: Location) => Location) => {
    onUpdateProject((p) => ({
      ...p,
      locations: p.locations.map((l) => (l.uid === locUid ? updater(l) : l)),
    }));
  };

  const updateObj = (objUid: string, updater: (o: PropObject) => PropObject) => {
    onUpdateProject((p) => ({
      ...p,
      objects: p.objects.map((o) => (o.uid === objUid ? updater(o) : o)),
    }));
  };

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Locations, Anchors & Props</h1>
          <p>
            Declare named anchors on locations so shots can only pick valid positions (prevents E-ANC-001).
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button
            className="btn btn-accent"
            onClick={() =>
              onUpdateProject(
                (p) => ({
                  ...p,
                  locations: [...p.locations, blankLocation(p.locations, "New Location", authorName)],
                }),
                "Add location"
              )
            }
          >
            <Plus size={14} /> Add Location
          </button>
          <button
            className="btn"
            onClick={() =>
              onUpdateProject(
                (p) => ({
                  ...p,
                  objects: [...p.objects, blankObject(p.objects, "New Prop", authorName)],
                }),
                "Add prop/object"
              )
            }
          >
            <Plus size={14} /> Add Prop / Object
          </button>
        </div>
      </div>

      <h2 style={{ fontSize: 15, marginBottom: 10 }}>Locations ({project.locations.length})</h2>
      <div className="grid-auto">
        {project.locations.map((loc) => {
          const usedInScenes = project.scenes.filter((s) => s.heading.locationRef === loc.uid);
          const draft = anchorDraft[loc.uid] ?? { name: "", desc: "" };
          return (
            <article key={loc.uid} className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                <span className="mono badge badge-accent">{loc.pipelineId}</span>
                <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                  <span style={{ fontSize: 11, color: "var(--muted)" }}>
                    {usedInScenes.length} scene(s)
                  </span>
                  <button
                    className="btn btn-danger"
                    onClick={() =>
                      onUpdateProject(
                        (p) => ({
                          ...p,
                          locations: p.locations.filter((l) => l.uid !== loc.uid),
                        }),
                        `Delete location ${loc.name}`
                      )
                    }
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
              </div>

              <div className="grid-2" style={{ marginBottom: 8 }}>
                <div>
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>INT / EXT</label>
                  <select
                    value={loc.intExt}
                    onChange={(e) =>
                      updateLoc(loc.uid, (l) => ({
                        ...l,
                        intExt: e.target.value as Location["intExt"],
                      }))
                    }
                  >
                    <option value="INT.">INT.</option>
                    <option value="EXT.">EXT.</option>
                    <option value="I/E">I/E</option>
                  </select>
                </div>
                <div>
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Name</label>
                  <input
                    value={loc.name}
                    onChange={(e) => updateLoc(loc.uid, (l) => ({ ...l, name: e.target.value }))}
                  />
                </div>
              </div>

              <div className="field-group">
                <div className="field-label-row">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Description (P)</label>
                  <ProvenanceBadge status={loc.description.trim() ? "entered" : "missing"} />
                </div>
                <textarea
                  rows={2}
                  value={loc.description}
                  onChange={(e) =>
                    updateLoc(loc.uid, (l) => ({ ...l, description: e.target.value }))
                  }
                />
              </div>

              <div className="grid-2">
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Lighting Character</label>
                  <input
                    value={loc.lightingCharacter}
                    onChange={(e) =>
                      updateLoc(loc.uid, (l) => ({ ...l, lightingCharacter: e.target.value }))
                    }
                  />
                </div>
                <div className="field-group">
                  <label style={{ fontSize: 11, color: "var(--muted)" }}>Ambient Sound</label>
                  <input
                    value={loc.ambientSound}
                    onChange={(e) =>
                      updateLoc(loc.uid, (l) => ({ ...l, ambientSound: e.target.value }))
                    }
                  />
                </div>
              </div>

              {/* Anchors */}
              <div style={{ borderTop: "1px solid var(--border)", paddingTop: 8 }}>
                <strong style={{ fontSize: 12 }}>Declared Anchors ({loc.anchors.length})</strong>
                {loc.anchors.map((a) => {
                  const usedCount = project.scenes.reduce(
                    (acc, sc) =>
                      acc +
                      sc.shots.filter((sh) => Object.values(sh.namedAnchors).includes(a.name))
                        .length,
                    0
                  );
                  return (
                    <div
                      key={a.uid}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "space-between",
                        gap: 6,
                        padding: "4px 0",
                        borderBottom: "1px solid var(--border)",
                      }}
                    >
                      <div>
                        <span className="mono" style={{ fontWeight: 600 }}>
                          {a.name}
                        </span>{" "}
                        <span style={{ color: "var(--muted)", fontSize: 11 }}>
                          — {a.description} ({usedCount} shot ref{usedCount === 1 ? "" : "s"})
                        </span>
                      </div>
                      <button
                        className="btn btn-danger"
                        style={{ padding: "2px 6px" }}
                        onClick={() =>
                          updateLoc(loc.uid, (l) => ({
                            ...l,
                            anchors: l.anchors.filter((x) => x.uid !== a.uid),
                          }))
                        }
                      >
                        <Trash2 size={11} />
                      </button>
                    </div>
                  );
                })}

                <div style={{ display: "flex", gap: 4, marginTop: 8 }}>
                  <input
                    value={draft.name}
                    placeholder="anchor_name"
                    onChange={(e) =>
                      setAnchorDraft((d) => ({
                        ...d,
                        [loc.uid]: { ...draft, name: e.target.value },
                      }))
                    }
                  />
                  <input
                    value={draft.desc}
                    placeholder="Plain-language position"
                    onChange={(e) =>
                      setAnchorDraft((d) => ({
                        ...d,
                        [loc.uid]: { ...draft, desc: e.target.value },
                      }))
                    }
                  />
                  <button
                    className="btn"
                    onClick={() => {
                      const clean = toLowerSnake(draft.name);
                      if (!isValidAnchorName(clean)) return;
                      if (loc.anchors.some((a) => a.name === clean)) return;
                      updateLoc(loc.uid, (l) => ({
                        ...l,
                        anchors: [
                          ...l.anchors,
                          {
                            uid: uid(),
                            name: clean,
                            description: draft.desc.trim() || clean,
                            exclusive: true,
                          },
                        ],
                      }));
                      setAnchorDraft((d) => ({ ...d, [loc.uid]: { name: "", desc: "" } }));
                    }}
                  >
                    + Add
                  </button>
                </div>
              </div>
            </article>
          );
        })}
      </div>

      <h2 style={{ fontSize: 15, margin: "20px 0 10px" }}>
        Props & Set Objects ({project.objects.length})
      </h2>
      <div className="grid-auto">
        {project.objects.map((obj) => (
          <article key={obj.uid} className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
              <span className="mono badge badge-info">{obj.pipelineId}</span>
              <button
                className="btn btn-danger"
                onClick={() =>
                  onUpdateProject(
                    (p) => ({ ...p, objects: p.objects.filter((o) => o.uid !== obj.uid) }),
                    `Delete object ${obj.name}`
                  )
                }
              >
                <Trash2 size={12} />
              </button>
            </div>
            <div className="grid-2" style={{ marginBottom: 8 }}>
              <input
                value={obj.name}
                placeholder="Prop name"
                onChange={(e) => updateObj(obj.uid, (o) => ({ ...o, name: e.target.value }))}
              />
              <select
                value={obj.category}
                onChange={(e) =>
                  updateObj(obj.uid, (o) => ({
                    ...o,
                    category: e.target.value as PropObject["category"],
                  }))
                }
              >
                <option value="prop">Hero / Hand Prop</option>
                <option value="furniture">Furniture</option>
                <option value="set_dressing">Set Dressing</option>
              </select>
            </div>
            <textarea
              rows={2}
              value={obj.description}
              placeholder="Visual description (P)"
              onChange={(e) => updateObj(obj.uid, (o) => ({ ...o, description: e.target.value }))}
            />
            <div className="grid-2" style={{ marginTop: 6 }}>
              <select
                value={obj.locationRef ?? ""}
                onChange={(e) =>
                  updateObj(obj.uid, (o) => ({ ...o, locationRef: e.target.value || null }))
                }
              >
                <option value="">— Owning location —</option>
                {project.locations.map((l) => (
                  <option key={l.uid} value={l.uid}>
                    {l.name}
                  </option>
                ))}
              </select>
              <input
                value={obj.stateNotes}
                placeholder="State notes"
                onChange={(e) => updateObj(obj.uid, (o) => ({ ...o, stateNotes: e.target.value }))}
              />
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
