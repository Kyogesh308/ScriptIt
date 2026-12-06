import { Lock, Plus, Trash2, Unlock, X } from "lucide-react";
import { useState } from "react";
import { FieldRenderer } from "../components/FieldRenderer";
import { ProvenanceBadge } from "../components/ProvenanceBadge";
import { blankShot } from "../model/defaults";
import { isValidAnchorName, toLowerSnake, uid } from "../model/ids";
import {
  CAMERA_ANGLES,
  CAMERA_MOVEMENTS,
  CAMERA_SIZES,
  DIRECTOR_NOTE_FIELDS,
  SCENE_INTENT_FIELDS,
  SPATIAL_RELATIONS,
  TRANSITIONS_OUT,
} from "../model/schema";
import {
  ContinuityKind,
  DirectorNotes,
  Project,
  Scene,
  SceneIntent,
  Shot,
  SpatialRelationType,
} from "../model/types";

type DrawerTab = "Shots" | "Notes" | "Intent" | "Beats" | "Continuity";

interface DirectionDrawerProps {
  project: Project;
  scene: Scene;
  authorName: string;
  selectedShotUid: string | null;
  onSelectShot: (uid: string | null) => void;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
  onClose?: () => void;
}

export function DirectionDrawer({
  project,
  scene,
  authorName,
  selectedShotUid,
  onSelectShot,
  onUpdateProject,
  onClose,
}: DirectionDrawerProps) {
  const [tab, setTab] = useState<DrawerTab>("Shots");
  const [newAnchorName, setNewAnchorName] = useState("");
  const [newAnchorDesc, setNewAnchorDesc] = useState("");

  const activeShot =
    scene.shots.find((s) => s.uid === selectedShotUid) ?? scene.shots[0] ?? null;

  const updateScene = (updater: (sc: Scene) => Scene, opLabel?: string) => {
    onUpdateProject(
      (p) => ({
        ...p,
        scenes: p.scenes.map((sc) => (sc.uid === scene.uid ? updater(sc) : sc)),
      }),
      opLabel
    );
  };

  const updateShot = (shotUid: string, updater: (sh: Shot) => Shot, opLabel?: string) => {
    updateScene(
      (sc) => ({
        ...sc,
        shots: sc.shots.map((sh) => (sh.uid === shotUid ? updater(sh) : sh)),
      }),
      opLabel
    );
  };

  const addShot = () => {
    const sh = blankShot(project.scenes, scene.heading.locationRef, authorName);
    updateScene((sc) => ({ ...sc, shots: [...sc.shots, sh] }), `Add shot ${sh.pipelineId}`);
    onSelectShot(sh.uid);
  };

  const deleteShot = (shotUid: string) => {
    updateScene(
      (sc) => ({
        ...sc,
        shots: sc.shots.filter((s) => s.uid !== shotUid),
        elements: sc.elements.filter((e) => e.shotRef !== shotUid),
      }),
      "Delete shot"
    );
    if (selectedShotUid === shotUid) onSelectShot(null);
  };

  const shotLocUid = activeShot?.locationRef || scene.heading.locationRef;
  const shotLocation = project.locations.find((l) => l.uid === shotLocUid) ?? null;

  const addAnchorInline = () => {
    if (!shotLocation) return;
    const clean = toLowerSnake(newAnchorName);
    if (!isValidAnchorName(clean)) return;
    if (shotLocation.anchors.some((a) => a.name === clean)) return;

    onUpdateProject(
      (p) => ({
        ...p,
        locations: p.locations.map((l) =>
          l.uid === shotLocation.uid
            ? {
                ...l,
                anchors: [
                  ...l.anchors,
                  {
                    uid: uid(),
                    name: clean,
                    description: newAnchorDesc.trim() || clean,
                    exclusive: true,
                  },
                ],
              }
            : l
        ),
      }),
      `Add anchor ${clean}`
    );
    setNewAnchorName("");
    setNewAnchorDesc("");
  };

  // Compute placement inheritance from previous shot in this scene (Phase 0 R-6)
  const activeShotIdx = activeShot
    ? scene.shots.findIndex((s) => s.uid === activeShot.uid)
    : -1;
  const prevShot = activeShotIdx > 0 ? scene.shots[activeShotIdx - 1] : null;

  return (
    <aside className="right-pane" aria-label="Direction Drawer">
      <div className="drawer-header">
        <div>
          <span className="mono" style={{ color: "var(--accent)", fontSize: 11 }}>
            {scene.pipelineId}
          </span>{" "}
          <strong style={{ fontSize: 12 }}>Direction Drawer</strong>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
          <button
            className="btn btn-ghost"
            title={scene.locked ? "Unlock scene" : "Lock scene"}
            onClick={() =>
              updateScene((sc) => ({ ...sc, locked: !sc.locked }), "Toggle scene lock")
            }
          >
            {scene.locked ? <Lock size={13} /> : <Unlock size={13} />}
          </button>
          {onClose && (
            <button className="btn btn-ghost" onClick={onClose} aria-label="Close drawer">
              <X size={14} />
            </button>
          )}
        </div>
      </div>

      <div className="drawer-tabs" role="tablist">
        {(["Shots", "Notes", "Intent", "Beats", "Continuity"] as DrawerTab[]).map((t) => (
          <button
            key={t}
            role="tab"
            aria-selected={tab === t}
            className={`drawer-tab ${tab === t ? "active" : ""}`}
            onClick={() => setTab(t)}
          >
            {t}
          </button>
        ))}
      </div>

      <div className="drawer-body">
        {tab === "Shots" && (
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
              <span style={{ color: "var(--muted)", fontSize: 11 }}>
                {scene.shots.length} shot(s) in {scene.pipelineId}
              </span>
              <button className="btn btn-accent" onClick={addShot}>
                <Plus size={12} /> Add Shot
              </button>
            </div>

            {scene.shots.length > 0 && (
              <div style={{ display: "flex", flexWrap: "wrap", gap: 4, marginBottom: 12 }}>
                {scene.shots.map((sh) => (
                  <button
                    key={sh.uid}
                    className={`btn mono ${activeShot?.uid === sh.uid ? "btn-accent" : ""}`}
                    style={{ fontSize: 11, padding: "3px 8px" }}
                    onClick={() => onSelectShot(sh.uid)}
                  >
                    {sh.pipelineId}
                  </button>
                ))}
              </div>
            )}

            {!activeShot ? (
              <p style={{ color: "var(--muted)" }}>
                No shots planned yet. Click <strong>Add Shot</strong> or type <code>/shot</code> in the screenplay.
              </p>
            ) : (
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
                  <span className="mono" style={{ fontWeight: 700, color: "var(--accent)" }}>
                    {activeShot.pipelineId}
                  </span>
                  <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                    <select
                      aria-label="Shot status"
                      style={{ width: "auto", padding: "3px 6px", fontSize: 11 }}
                      value={activeShot.status}
                      onChange={(e) =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          status: e.target.value as Shot["status"],
                        }))
                      }
                    >
                      <option value="draft">Draft</option>
                      <option value="ready">Ready</option>
                      <option value="locked">Locked</option>
                    </select>
                    <button
                      className="btn btn-danger"
                      style={{ padding: "3px 6px" }}
                      title="Delete shot"
                      onClick={() => deleteShot(activeShot.uid)}
                    >
                      <Trash2 size={12} />
                    </button>
                  </div>
                </div>

                <div className="field-group">
                  <div className="field-label-row">
                    <label>Storyboard Description (P)</label>
                    <ProvenanceBadge status={activeShot.storyboard.trim() ? "entered" : "missing"} />
                  </div>
                  <textarea
                    rows={3}
                    value={activeShot.storyboard}
                    placeholder="e.g. Medium shot on Arjun at desk_left, slight low angle."
                    onChange={(e) =>
                      updateShot(activeShot.uid, (sh) => ({ ...sh, storyboard: e.target.value }))
                    }
                  />
                </div>

                <div className="field-group">
                  <div className="field-label-row">
                    <label>Shot Location</label>
                    {!activeShot.locationRef && scene.heading.locationRef && (
                      <ProvenanceBadge status="derived" label="From Scene" />
                    )}
                  </div>
                  <select
                    value={activeShot.locationRef ?? ""}
                    onChange={(e) =>
                      updateShot(activeShot.uid, (sh) => ({
                        ...sh,
                        locationRef: e.target.value || null,
                      }))
                    }
                  >
                    <option value="">Use scene location ({shotLocation?.name ?? "Unlinked"})</option>
                    {project.locations.map((l) => (
                      <option key={l.uid} value={l.uid}>
                        {l.pipelineId} · {l.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="grid-2">
                  <div className="field-group">
                    <div className="field-label-row">
                      <label>Size</label>
                      <ProvenanceBadge status={activeShot.camera.size ? "entered" : "missing"} />
                    </div>
                    <select
                      value={activeShot.camera.size}
                      onChange={(e) =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          camera: { ...sh.camera, size: e.target.value as any },
                        }))
                      }
                    >
                      <option value="">— Unresolved —</option>
                      {CAMERA_SIZES.map((o) => (
                        <option key={o.value} value={o.value}>
                          {o.label}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="field-group">
                    <div className="field-label-row">
                      <label>Angle</label>
                      <ProvenanceBadge status={activeShot.camera.angle ? "entered" : "missing"} />
                    </div>
                    <select
                      value={activeShot.camera.angle}
                      onChange={(e) =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          camera: { ...sh.camera, angle: e.target.value as any },
                        }))
                      }
                    >
                      <option value="">— Unresolved —</option>
                      {CAMERA_ANGLES.map((o) => (
                        <option key={o.value} value={o.value}>
                          {o.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="grid-2">
                  <div className="field-group">
                    <label style={{ fontSize: 12, fontWeight: 600 }}>Movement</label>
                    <select
                      value={activeShot.camera.movement}
                      onChange={(e) =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          camera: { ...sh.camera, movement: e.target.value as any },
                        }))
                      }
                    >
                      <option value="">— Select —</option>
                      {CAMERA_MOVEMENTS.map((o) => (
                        <option key={o.value} value={o.value}>
                          {o.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="field-group">
                    <label style={{ fontSize: 12, fontWeight: 600 }}>Lens (mm)</label>
                    <input
                      type="number"
                      value={activeShot.camera.lensMm ?? ""}
                      placeholder="50"
                      onChange={(e) =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          camera: {
                            ...sh.camera,
                            lensMm: e.target.value ? Number(e.target.value) : null,
                          },
                        }))
                      }
                    />
                  </div>
                </div>

                <div className="grid-2">
                  <div className="field-group">
                    <label style={{ fontSize: 12, fontWeight: 600 }}>Transition Out</label>
                    <select
                      value={activeShot.transitionOut}
                      onChange={(e) =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          transitionOut: e.target.value as any,
                        }))
                      }
                    >
                      <option value="">— Select —</option>
                      {TRANSITIONS_OUT.map((o) => (
                        <option key={o.value} value={o.value}>
                          {o.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="field-group">
                    <label style={{ fontSize: 12, fontWeight: 600 }}>Duration (ms)</label>
                    <input
                      type="number"
                      min={0}
                      value={activeShot.durationMs ?? ""}
                      placeholder="4000"
                      onChange={(e) =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          durationMs: e.target.value ? Number(e.target.value) : null,
                        }))
                      }
                    />
                  </div>
                </div>

                {/* Named Anchors Picker (prevents E-ANC-001) */}
                <div className="card" style={{ padding: 10, marginTop: 8 }}>
                  <strong style={{ fontSize: 12 }}>Named Anchors (P)</strong>
                  <p className="field-help" style={{ marginBottom: 8 }}>
                    Choose from anchors declared on{" "}
                    <span className="mono">{shotLocation?.pipelineId ?? "unlinked location"}</span>.
                  </p>
                  {!shotLocation ? (
                    <p style={{ color: "var(--warning)", fontSize: 11 }}>
                      Link a Location to this scene or shot first to pick anchors.
                    </p>
                  ) : (
                    <>
                      {[
                        ...project.characters.filter((c) => !c.archived).map((c) => ({
                          pid: c.pipelineId,
                          label: c.name,
                        })),
                        ...project.objects.map((o) => ({ pid: o.pipelineId, label: o.name })),
                      ].map((ent) => {
                        const explicit = activeShot.namedAnchors[ent.pid] ?? "";
                        const inherited = !explicit ? prevShot?.namedAnchors[ent.pid] ?? "" : "";
                        return (
                          <div key={ent.pid} style={{ marginBottom: 6 }}>
                            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11 }}>
                              <span className="mono">{ent.pid}</span>
                              {inherited && (
                                <ProvenanceBadge status="derived" label={`Inherited: ${inherited}`} />
                              )}
                            </div>
                            <select
                              value={explicit}
                              onChange={(e) =>
                                updateShot(activeShot.uid, (sh) => {
                                  const next = { ...sh.namedAnchors };
                                  if (e.target.value) next[ent.pid] = e.target.value;
                                  else delete next[ent.pid];
                                  return { ...sh, namedAnchors: next };
                                })
                              }
                            >
                              <option value="">
                                {inherited ? `— Inherit (${inherited}) —` : "— Not placed —"}
                              </option>
                              {shotLocation.anchors.map((a) => (
                                <option key={a.uid} value={a.name}>
                                  {a.name} — {a.description}
                                </option>
                              ))}
                            </select>
                          </div>
                        );
                      })}

                      <div style={{ display: "flex", gap: 4, marginTop: 8 }}>
                        <input
                          value={newAnchorName}
                          onChange={(e) => setNewAnchorName(e.target.value)}
                          placeholder="new_anchor"
                          style={{ fontSize: 11, padding: "4px 6px" }}
                        />
                        <input
                          value={newAnchorDesc}
                          onChange={(e) => setNewAnchorDesc(e.target.value)}
                          placeholder="Description"
                          style={{ fontSize: 11, padding: "4px 6px" }}
                        />
                        <button className="btn" onClick={addAnchorInline}>
                          + Anchor
                        </button>
                      </div>
                    </>
                  )}
                </div>

                {/* Spatial Relations (mandatory reference frame) */}
                <div className="card" style={{ padding: 10 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
                    <strong style={{ fontSize: 12 }}>Spatial Relations (P)</strong>
                    <button
                      className="btn"
                      style={{ fontSize: 11, padding: "2px 6px" }}
                      onClick={() =>
                        updateShot(activeShot.uid, (sh) => ({
                          ...sh,
                          relations: [
                            ...sh.relations,
                            {
                              uid: uid(),
                              subjectRef: project.characters[0]?.pipelineId ?? "CHR_A",
                              relation: "facing",
                              objectRef: project.characters[1]?.pipelineId ?? "CHR_B",
                              frame: project.config.referenceFrame,
                            },
                          ],
                        }))
                      }
                    >
                      + Relation
                    </button>
                  </div>
                  {activeShot.relations.map((rel) => (
                    <div key={rel.uid} style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 4, marginBottom: 6 }}>
                      <input
                        value={rel.subjectRef}
                        placeholder="Subject ID"
                        onChange={(e) =>
                          updateShot(activeShot.uid, (sh) => ({
                            ...sh,
                            relations: sh.relations.map((r) =>
                              r.uid === rel.uid ? { ...r, subjectRef: e.target.value } : r
                            ),
                          }))
                        }
                      />
                      <select
                        value={rel.relation}
                        onChange={(e) =>
                          updateShot(activeShot.uid, (sh) => ({
                            ...sh,
                            relations: sh.relations.map((r) =>
                              r.uid === rel.uid
                                ? { ...r, relation: e.target.value as SpatialRelationType }
                                : r
                            ),
                          }))
                        }
                      >
                        {SPATIAL_RELATIONS.map((sr) => (
                          <option key={sr.value} value={sr.value}>
                            {sr.label}
                          </option>
                        ))}
                      </select>
                      <input
                        value={rel.objectRef}
                        placeholder="Object / Anchor ID"
                        onChange={(e) =>
                          updateShot(activeShot.uid, (sh) => ({
                            ...sh,
                            relations: sh.relations.map((r) =>
                              r.uid === rel.uid ? { ...r, objectRef: e.target.value } : r
                            ),
                          }))
                        }
                      />
                      <div style={{ display: "flex", gap: 4 }}>
                        <input
                          value={rel.frame}
                          placeholder="Frame (camera/scene)"
                          onChange={(e) =>
                            updateShot(activeShot.uid, (sh) => ({
                              ...sh,
                              relations: sh.relations.map((r) =>
                                r.uid === rel.uid ? { ...r, frame: e.target.value } : r
                              ),
                            }))
                          }
                        />
                        <button
                          className="btn btn-danger"
                          onClick={() =>
                            updateShot(activeShot.uid, (sh) => ({
                              ...sh,
                              relations: sh.relations.filter((r) => r.uid !== rel.uid),
                            }))
                          }
                        >
                          <Trash2 size={11} />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="field-group">
                  <label style={{ fontSize: 12, fontWeight: 600 }}>Shot Lighting</label>
                  <input
                    value={activeShot.lighting}
                    onChange={(e) =>
                      updateShot(activeShot.uid, (sh) => ({ ...sh, lighting: e.target.value }))
                    }
                  />
                </div>
                <div className="field-group">
                  <label style={{ fontSize: 12, fontWeight: 600 }}>Shot Intent Note (I)</label>
                  <textarea
                    rows={2}
                    value={activeShot.intentNote}
                    onChange={(e) =>
                      updateShot(activeShot.uid, (sh) => ({ ...sh, intentNote: e.target.value }))
                    }
                  />
                </div>
              </div>
            )}
          </div>
        )}

        {tab === "Notes" && (
          <div>
            {DIRECTOR_NOTE_FIELDS.map((field) => (
              <FieldRenderer
                key={field.id}
                field={field}
                value={scene.directorNotes[field.id as keyof DirectorNotes]}
                onChange={(val) =>
                  updateScene((sc) => ({
                    ...sc,
                    directorNotes: { ...sc.directorNotes, [field.id]: val },
                  }))
                }
              />
            ))}
          </div>
        )}

        {tab === "Intent" && (
          <div>
            {SCENE_INTENT_FIELDS.map((field) => (
              <FieldRenderer
                key={field.id}
                field={field}
                value={scene.intent[field.id as keyof SceneIntent]}
                onChange={(val) =>
                  updateScene((sc) => ({
                    ...sc,
                    intent: { ...sc.intent, [field.id]: val },
                  }))
                }
              />
            ))}
          </div>
        )}

        {tab === "Beats" && (
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10 }}>
              <span style={{ fontSize: 11, color: "var(--muted)" }}>Per-character scene beats</span>
              <button
                className="btn"
                onClick={() =>
                  updateScene((sc) => ({
                    ...sc,
                    beats: [
                      ...sc.beats,
                      {
                        uid: uid(),
                        characterRef: project.characters[0]?.uid ?? "",
                        wants: "",
                        happens: "",
                        changes: "",
                      },
                    ],
                  }))
                }
              >
                + Add Beat
              </button>
            </div>
            {scene.beats.map((b) => (
              <div key={b.uid} className="card" style={{ padding: 10 }}>
                <div style={{ display: "flex", gap: 6, marginBottom: 6 }}>
                  <select
                    value={b.characterRef}
                    onChange={(e) =>
                      updateScene((sc) => ({
                        ...sc,
                        beats: sc.beats.map((x) =>
                          x.uid === b.uid ? { ...x, characterRef: e.target.value } : x
                        ),
                      }))
                    }
                  >
                    <option value="">— Select character —</option>
                    {project.characters.map((c) => (
                      <option key={c.uid} value={c.uid}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                  <button
                    className="btn btn-danger"
                    onClick={() =>
                      updateScene((sc) => ({
                        ...sc,
                        beats: sc.beats.filter((x) => x.uid !== b.uid),
                      }))
                    }
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
                <input
                  style={{ marginBottom: 4 }}
                  value={b.wants}
                  placeholder="What they want"
                  onChange={(e) =>
                    updateScene((sc) => ({
                      ...sc,
                      beats: sc.beats.map((x) =>
                        x.uid === b.uid ? { ...x, wants: e.target.value } : x
                      ),
                    }))
                  }
                />
                <input
                  style={{ marginBottom: 4 }}
                  value={b.happens}
                  placeholder="What happens to them"
                  onChange={(e) =>
                    updateScene((sc) => ({
                      ...sc,
                      beats: sc.beats.map((x) =>
                        x.uid === b.uid ? { ...x, happens: e.target.value } : x
                      ),
                    }))
                  }
                />
                <input
                  value={b.changes}
                  placeholder="What changes"
                  onChange={(e) =>
                    updateScene((sc) => ({
                      ...sc,
                      beats: sc.beats.map((x) =>
                        x.uid === b.uid ? { ...x, changes: e.target.value } : x
                      ),
                    }))
                  }
                />
              </div>
            ))}
          </div>
        )}

        {tab === "Continuity" && (
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10 }}>
              <span style={{ fontSize: 11, color: "var(--muted)" }}>Scene continuity changes</span>
              <button
                className="btn"
                onClick={() =>
                  updateScene((sc) => ({
                    ...sc,
                    continuity: [
                      ...sc.continuity,
                      {
                        uid: uid(),
                        entityRef: project.characters[0]?.pipelineId ?? "",
                        entityKind: "character",
                        sceneRef: sc.uid,
                        kind: "attire",
                        state: "",
                        causeNote: "",
                      },
                    ],
                  }))
                }
              >
                + Record Change
              </button>
            </div>
            {scene.continuity.map((c) => (
              <div key={c.uid} className="card" style={{ padding: 10 }}>
                <div style={{ display: "flex", gap: 6, marginBottom: 6 }}>
                  <select
                    value={c.kind}
                    onChange={(e) =>
                      updateScene((sc) => ({
                        ...sc,
                        continuity: sc.continuity.map((x) =>
                          x.uid === c.uid ? { ...x, kind: e.target.value as ContinuityKind } : x
                        ),
                      }))
                    }
                  >
                    <option value="attire">Attire</option>
                    <option value="injury">Injury / Makeup</option>
                    <option value="prop">Prop State</option>
                    <option value="time">Time of Day</option>
                    <option value="weather">Weather</option>
                    <option value="set">Set Dressing</option>
                  </select>
                  <input
                    value={c.entityRef}
                    placeholder="Entity ID"
                    onChange={(e) =>
                      updateScene((sc) => ({
                        ...sc,
                        continuity: sc.continuity.map((x) =>
                          x.uid === c.uid ? { ...x, entityRef: e.target.value } : x
                        ),
                      }))
                    }
                  />
                  <button
                    className="btn btn-danger"
                    onClick={() =>
                      updateScene((sc) => ({
                        ...sc,
                        continuity: sc.continuity.filter((x) => x.uid !== c.uid),
                      }))
                    }
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
                <input
                  style={{ marginBottom: 4 }}
                  value={c.state}
                  placeholder="State (e.g. soaked coat, cracked watch)"
                  onChange={(e) =>
                    updateScene((sc) => ({
                      ...sc,
                      continuity: sc.continuity.map((x) =>
                        x.uid === c.uid ? { ...x, state: e.target.value } : x
                      ),
                    }))
                  }
                />
                <input
                  value={c.causeNote}
                  placeholder="Cause note"
                  onChange={(e) =>
                    updateScene((sc) => ({
                      ...sc,
                      continuity: sc.continuity.map((x) =>
                        x.uid === c.uid ? { ...x, causeNote: e.target.value } : x
                      ),
                    }))
                  }
                />
              </div>
            ))}
          </div>
        )}
      </div>
    </aside>
  );
}
