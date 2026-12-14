import {
  ArrowDown,
  ArrowUp,
  Command,
  Copy,
  HelpCircle,
  PanelLeft,
  PanelRight,
  Plus,
  Redo2,
  Search,
  Trash2,
  Undo2,
} from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  CommandItem,
  CommandPalette,
  ShortcutSheet,
  WORKSPACE_MODES,
  WORKSPACE_TABS,
} from "./components/CommandPalette";
import { ProvenanceBadge } from "./components/ProvenanceBadge";
import { ScreenplayEditor } from "./editor/ScreenplayEditor";
import { downloadBlob } from "./export/archive";
import { blankScene, createEmptyProject } from "./model/defaults";
import { getSceneSummary, getTotalScriptStats } from "./model/derived";
import { stamp, uid } from "./model/ids";
import { lintProject } from "./model/lint";
import {
  MigrationReport,
  Project,
  WorkspaceMode,
  WorkspaceTab,
} from "./model/types";
import {
  createFreshWorkspace,
  loadWorkspace,
  saveWorkspace,
  WorkspaceState,
} from "./storage/storage";
import { CharactersWorkspace } from "./workspaces/CharactersWorkspace";
import { DirectionDrawer } from "./workspaces/DirectionDrawer";
import { LocationsPropsWorkspace } from "./workspaces/LocationsPropsWorkspace";
import {
  DashboardWorkspace,
  ExportsWorkspace,
  ReadinessWorkspace,
  SearchWorkspace,
  SettingsWorkspace,
} from "./workspaces/ReadinessSearchExports";
import {
  CharacterG2Workspace,
  EnvironmentG3Workspace,
  LookDevWorkspace,
  RenderJobsWorkspace,
  StoryboardG4Workspace,
} from "./workspaces/Phase1Workspaces";
import {
  CompareX02Workspace,
  DeliveryMappingWorkspace,
  PerformanceG6Workspace,
  VoiceG5Workspace,
} from "./workspaces/Phase2Workspaces";
import {
  BlockingActionsWorkspace,
  ImpactViewerWorkspace,
  MotionLibraryWorkspace,
  PathPreviewWorkspace,
  SceneReviewG7Workspace,
} from "./workspaces/Phase3Workspaces";
import {
  ContinuityWorkspace,
  StoryBibleWorkspace,
  StoryWorkspace,
  TimelineWorkspace,
} from "./workspaces/StoryBibleTimelineWorkspace";

export function App() {
  const [workspace, setWorkspace] = useState<WorkspaceState>(createFreshWorkspace);
  const [loaded, setLoaded] = useState(false);
  const [tab, setTab] = useState<WorkspaceTab>("Screenplay");
  const [mode, setMode] = useState<WorkspaceMode>("Direct");
  const [selectedSceneUid, setSelectedSceneUid] = useState<string | null>(null);
  const [selectedShotUid, setSelectedShotUid] = useState<string | null>(null);
  const [leftOpen, setLeftOpen] = useState(true);
  const [drawerOpen, setDrawerOpen] = useState(true);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [saveStatus, setSaveStatus] = useState<"idle" | "saving" | "saved" | "error">("idle");
  const [saveError, setSaveError] = useState<string | null>(null);
  const [notice, setNotice] = useState("");
  const [corruptRaw, setCorruptRaw] = useState<string | null>(null);
  const [migrationReport, setMigrationReport] = useState<MigrationReport | null>(null);

  const undoStack = useRef<Project[]>([]);
  const redoStack = useRef<Project[]>([]);
  const saveTimer = useRef<number | null>(null);

  useEffect(() => {
    loadWorkspace().then((res) => {
      setWorkspace(res.state);
      setSelectedSceneUid(res.state.projects[0]?.scenes[0]?.uid ?? null);
      if (res.corruptRaw) setCorruptRaw(res.corruptRaw);
      if (res.migrationReport) setMigrationReport(res.migrationReport);
      if (res.error) setSaveError(res.error);
      if (res.state.lastSavedAt) setSaveStatus("saved");
      setLoaded(true);
    });
  }, []);

  const scheduleAutosave = useCallback((next: WorkspaceState) => {
    setSaveStatus("saving");
    setSaveError(null);
    if (saveTimer.current) window.clearTimeout(saveTimer.current);
    saveTimer.current = window.setTimeout(async () => {
      const res = await saveWorkspace(next);
      if (res.ok) {
        setSaveStatus("saved");
        setWorkspace((cur) => ({ ...cur, lastSavedAt: res.savedAt ?? cur.lastSavedAt }));
      } else {
        setSaveStatus("error");
        setSaveError(res.error ?? "Autosave failed");
      }
    }, 350);
  }, []);

  const project =
    workspace.projects.find((p) => p.uid === workspace.activeProjectId) ??
    workspace.projects[0] ??
    null;

  const scene =
    project?.scenes.find((s) => s.uid === selectedSceneUid) ?? project?.scenes[0] ?? null;

  const updateProject = useCallback(
    (updater: (p: Project) => Project, opLabel?: string) => {
      setWorkspace((cur) => {
        const target =
          cur.projects.find((p) => p.uid === cur.activeProjectId) ?? cur.projects[0];
        if (!target) return cur;
        undoStack.current = [...undoStack.current.slice(-49), target];
        redoStack.current = [];
        const updated = updater(target);
        const stamped: Project = {
          ...updated,
          updatedAt: stamp(),
          opLog: opLabel
            ? [
                ...updated.opLog.slice(-199),
                {
                  uid: uid(),
                  at: stamp(),
                  by: cur.profile.name,
                  op: opLabel,
                  targetUid: updated.uid,
                  summary: opLabel,
                },
              ]
            : updated.opLog,
        };
        const next: WorkspaceState = {
          ...cur,
          projects: cur.projects.map((p) => (p.uid === target.uid ? stamped : p)),
        };
        scheduleAutosave(next);
        return next;
      });
    },
    [scheduleAutosave]
  );

  const undo = useCallback(() => {
    if (!project || undoStack.current.length === 0) return;
    const prev = undoStack.current.pop()!;
    redoStack.current.push(project);
    setWorkspace((cur) => {
      const next = {
        ...cur,
        projects: cur.projects.map((p) => (p.uid === project.uid ? prev : p)),
      };
      scheduleAutosave(next);
      return next;
    });
    setNotice("Undid last change.");
  }, [project, scheduleAutosave]);

  const redo = useCallback(() => {
    if (!project || redoStack.current.length === 0) return;
    const nxt = redoStack.current.pop()!;
    undoStack.current.push(project);
    setWorkspace((cur) => {
      const next = {
        ...cur,
        projects: cur.projects.map((p) => (p.uid === project.uid ? nxt : p)),
      };
      scheduleAutosave(next);
      return next;
    });
    setNotice("Redid change.");
  }, [project, scheduleAutosave]);

  // Global keyboard shortcuts (Ctrl+P, Ctrl+/, Ctrl+F, Ctrl+Z/Y, F11)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "p") {
        e.preventDefault();
        setPaletteOpen((v) => !v);
      } else if ((e.ctrlKey || e.metaKey) && e.key === "/") {
        e.preventDefault();
        setShortcutsOpen((v) => !v);
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "f") {
        e.preventDefault();
        setTab("Search");
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z" && !e.shiftKey) {
        if ((e.target as HTMLElement)?.tagName !== "TEXTAREA" && (e.target as HTMLElement)?.tagName !== "INPUT") {
          e.preventDefault();
          undo();
        }
      } else if ((e.ctrlKey || e.metaKey) && (e.key.toLowerCase() === "y" || (e.key.toLowerCase() === "z" && e.shiftKey))) {
        if ((e.target as HTMLElement)?.tagName !== "TEXTAREA" && (e.target as HTMLElement)?.tagName !== "INPUT") {
          e.preventDefault();
          redo();
        }
      } else if (e.key === "F11") {
        e.preventDefault();
        setWorkspace((cur) => {
          const next = { ...cur, settings: { ...cur.settings, focusMode: !cur.settings.focusMode } };
          scheduleAutosave(next);
          return next;
        });
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [undo, redo, scheduleAutosave]);

  const stats = useMemo(
    () => (project ? getTotalScriptStats(project) : { totalWords: 0, totalPages: 1, totalScenes: 0, totalShots: 0 }),
    [project]
  );
  const findingsCount = useMemo(() => (project ? lintProject(project).length : 0), [project]);

  const commands: CommandItem[] = useMemo(
    () => [
      ...WORKSPACE_TABS.map((t) => ({
        id: `tab-${t}`,
        label: `Go to ${t}`,
        hint: "Workspace",
        action: () => setTab(t),
      })),
      {
        id: "new-scene",
        label: "Add New Scene",
        hint: "Screenplay",
        action: () => {
          if (!project) return;
          const sc = blankScene(project.scenes, "INT. NEW LOCATION - DAY", workspace.profile.name);
          updateProject((p) => ({ ...p, scenes: [...p.scenes, sc] }), "Add scene");
          setSelectedSceneUid(sc.uid);
          setTab("Screenplay");
        },
      },
      {
        id: "new-project",
        label: "Create New Project",
        hint: "Project",
        action: () => {
          const np = createEmptyProject("Untitled Project", workspace.profile.name);
          setWorkspace((cur) => {
            const next = { ...cur, projects: [...cur.projects, np], activeProjectId: np.uid };
            scheduleAutosave(next);
            return next;
          });
          setSelectedSceneUid(np.scenes[0].uid);
          setTab("Dashboard");
        },
      },
      {
        id: "toggle-theme",
        label: `Switch to ${workspace.settings.theme === "dark" ? "Light" : "Dark"} Theme`,
        hint: "Appearance",
        action: () =>
          setWorkspace((cur) => {
            const next = {
              ...cur,
              settings: {
                ...cur.settings,
                theme: cur.settings.theme === "dark" ? ("light" as const) : ("dark" as const),
              },
            };
            scheduleAutosave(next);
            return next;
          }),
      },
    ],
    [project, workspace.profile.name, workspace.settings.theme, updateProject, scheduleAutosave]
  );

  if (!loaded || !project) {
    return <div style={{ padding: 24 }}>Loading ScriptIt workspace…</div>;
  }

  const showLeft = leftOpen && !workspace.settings.focusMode;
  const showRight =
    drawerOpen &&
    !workspace.settings.focusMode &&
    scene !== null &&
    (mode === "Direct" || tab === "Screenplay");

  const savedTimeLabel = workspace.lastSavedAt
    ? new Date(workspace.lastSavedAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
    : "—";

  return (
    <div
      className={`studio-shell ${workspace.settings.darkPage ? "dark-page" : ""} ${
        workspace.settings.highContrast ? "high-contrast" : ""
      } ${workspace.settings.reducedMotion ? "reduced-motion" : ""}`}
      data-theme={workspace.settings.theme}
      style={
        {
          "--script-font": workspace.settings.font,
          "--script-size": `${workspace.settings.fontSize}px`,
        } as React.CSSProperties
      }
    >
      {/* Top Bar */}
      <header className="topbar">
        <div className="topbar-left">
          <button
            className="btn btn-ghost"
            title="Toggle left navigator"
            onClick={() => setLeftOpen((v) => !v)}
          >
            <PanelLeft size={15} />
          </button>
          <span className="brand-mark">&gt;_ SCRIPTIT</span>
          <select
            aria-label="Active project"
            className="project-select"
            value={project.uid}
            onChange={(e) => {
              const nextId = e.target.value;
              const nextProj = workspace.projects.find((p) => p.uid === nextId);
              setWorkspace((cur) => ({ ...cur, activeProjectId: nextId }));
              setSelectedSceneUid(nextProj?.scenes[0]?.uid ?? null);
            }}
          >
            {workspace.projects.map((p) => (
              <option key={p.uid} value={p.uid}>
                {p.title}
              </option>
            ))}
          </select>
          <button
            className="btn"
            title="New project"
            onClick={() => {
              const np = createEmptyProject("Untitled Project", workspace.profile.name);
              setWorkspace((cur) => {
                const next = { ...cur, projects: [...cur.projects, np], activeProjectId: np.uid };
                scheduleAutosave(next);
                return next;
              });
              setSelectedSceneUid(np.scenes[0].uid);
              setTab("Dashboard");
            }}
          >
            <Plus size={13} /> New
          </button>
        </div>

        <div className="topbar-center">
          <div className="mode-pills" role="group" aria-label="Workspace mode">
            {WORKSPACE_MODES.map((m) => (
              <button
                key={m}
                className={`mode-pill ${mode === m ? "active" : ""}`}
                onClick={() => {
                  setMode(m);
                  if (m === "Write") {
                    setTab("Screenplay");
                    setDrawerOpen(false);
                  } else if (m === "Direct") {
                    setTab("Screenplay");
                    setDrawerOpen(true);
                  } else if (m === "Review") {
                    setTab("Readiness");
                    setDrawerOpen(false);
                  }
                }}
              >
                {m}
              </button>
            ))}
          </div>
        </div>

        <div className="topbar-right">
          <button className="btn btn-ghost" title="Undo (Ctrl+Z)" onClick={undo}>
            <Undo2 size={14} />
          </button>
          <button className="btn btn-ghost" title="Redo (Ctrl+Y)" onClick={redo}>
            <Redo2 size={14} />
          </button>
          <button className="btn btn-ghost" title="Search (Ctrl+F)" onClick={() => setTab("Search")}>
            <Search size={14} />
          </button>
          <button
            className="btn btn-ghost"
            title="Command Palette (Ctrl+P)"
            onClick={() => setPaletteOpen(true)}
          >
            <Command size={14} />
          </button>
          <button
            className="btn btn-ghost"
            title="Keyboard Shortcuts (Ctrl+/)"
            onClick={() => setShortcutsOpen(true)}
          >
            <HelpCircle size={14} />
          </button>
          <button
            className="btn"
            title="Toggle Direction Drawer"
            onClick={() => setDrawerOpen((v) => !v)}
          >
            <PanelRight size={14} /> Direction
          </button>
        </div>
      </header>

      {/* 3-Pane Body */}
      <div
        className={`studio-body ${!showLeft ? "no-left" : ""} ${!showRight ? "no-right" : ""}`}
      >
        {showLeft && (
          <aside className="left-pane" aria-label="Workspace Navigator">
            <nav className="nav-tabs">
              {WORKSPACE_TABS.map((t) => (
                <button
                  key={t}
                  className={`nav-tab ${tab === t ? "active" : ""}`}
                  onClick={() => setTab(t)}
                >
                  <span>{t}</span>
                  {t === "Readiness" && findingsCount > 0 && (
                    <span className="mono" style={{ fontSize: 10, color: "var(--warning)" }}>
                      {findingsCount}
                    </span>
                  )}
                </button>
              ))}
            </nav>

            <div className="scene-outline">
              <div className="outline-header">
                <span>Scenes ({project.scenes.length})</span>
                <button
                  className="btn"
                  style={{ padding: "2px 6px", fontSize: 11 }}
                  onClick={() => {
                    const sc = blankScene(
                      project.scenes,
                      "INT. NEW LOCATION - DAY",
                      workspace.profile.name
                    );
                    updateProject((p) => ({ ...p, scenes: [...p.scenes, sc] }), "Add scene");
                    setSelectedSceneUid(sc.uid);
                    setTab("Screenplay");
                  }}
                >
                  + Scene
                </button>
              </div>

              {project.scenes.map((sc, idx) => {
                const sum = getSceneSummary(project, sc);
                return (
                  <div
                    key={sc.uid}
                    className={`scene-item ${scene?.uid === sc.uid ? "active" : ""}`}
                    onClick={() => {
                      setSelectedSceneUid(sc.uid);
                      setTab("Screenplay");
                    }}
                  >
                    <div className="scene-item-top">
                      <span className="mono" style={{ fontSize: 11, color: "var(--accent)" }}>
                        {sc.pipelineId}
                      </span>
                      <div style={{ display: "flex", gap: 2 }} onClick={(e) => e.stopPropagation()}>
                        <button
                          className="icon-btn"
                          title="Move scene up"
                          disabled={idx === 0}
                          onClick={() =>
                            updateProject((p) => {
                              const arr = [...p.scenes];
                              const [item] = arr.splice(idx, 1);
                              arr.splice(idx - 1, 0, item);
                              return {
                                ...p,
                                scenes: arr.map((s, i) => ({
                                  ...s,
                                  order: i + 1,
                                  numberDisplay: s.numberLocked ? s.numberDisplay : String(i + 1),
                                })),
                              };
                            }, "Move scene up")
                          }
                        >
                          <ArrowUp size={11} />
                        </button>
                        <button
                          className="icon-btn"
                          title="Move scene down"
                          disabled={idx === project.scenes.length - 1}
                          onClick={() =>
                            updateProject((p) => {
                              const arr = [...p.scenes];
                              const [item] = arr.splice(idx, 1);
                              arr.splice(idx + 1, 0, item);
                              return {
                                ...p,
                                scenes: arr.map((s, i) => ({
                                  ...s,
                                  order: i + 1,
                                  numberDisplay: s.numberLocked ? s.numberDisplay : String(i + 1),
                                })),
                              };
                            }, "Move scene down")
                          }
                        >
                          <ArrowDown size={11} />
                        </button>
                        <button
                          className="icon-btn"
                          title="Duplicate scene"
                          onClick={() => {
                            const dup = blankScene(
                              project.scenes,
                              sc.heading.raw,
                              workspace.profile.name
                            );
                            dup.elements = sc.elements.map((el) => ({ ...el, uid: uid() }));
                            updateProject(
                              (p) => ({ ...p, scenes: [...p.scenes, dup] }),
                              "Duplicate scene"
                            );
                          }}
                        >
                          <Copy size={11} />
                        </button>
                        <button
                          className="icon-btn"
                          title="Delete scene"
                          disabled={project.scenes.length <= 1}
                          onClick={() => {
                            updateProject(
                              (p) => ({
                                ...p,
                                scenes: p.scenes.filter((s) => s.uid !== sc.uid),
                              }),
                              "Delete scene"
                            );
                            if (selectedSceneUid === sc.uid) {
                              setSelectedSceneUid(project.scenes[0]?.uid ?? null);
                            }
                          }}
                        >
                          <Trash2 size={11} />
                        </button>
                      </div>
                    </div>
                    <div style={{ fontSize: 12, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {sc.heading.raw}
                    </div>
                    <div className="scene-item-sub">
                      <span>{sum.estimatedEighths}/8 pp</span>
                      <span>{sum.shotCount} shots</span>
                      <span>{sc.status}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </aside>
        )}

        <main className="centre-pane">
          {corruptRaw && (
            <div className="card" style={{ borderColor: "var(--error)" }}>
              <strong>Recovery Notice:</strong> Corrupted workspace data was quarantined instead of
              being overwritten.
              <div style={{ marginTop: 8 }}>
                <button
                  className="btn"
                  onClick={() =>
                    downloadBlob("scriptit-quarantined-raw.json", corruptRaw, "application/json")
                  }
                >
                  Download Quarantined Raw Data
                </button>
                <button
                  className="btn btn-ghost"
                  style={{ marginLeft: 8 }}
                  onClick={() => setCorruptRaw(null)}
                >
                  Dismiss
                </button>
              </div>
            </div>
          )}

          {tab === "Screenplay" && scene && (
            <ScreenplayEditor
              project={project}
              scene={scene}
              authorName={workspace.profile.name}
              darkPage={workspace.settings.darkPage}
              onToggleDarkPage={() =>
                setWorkspace((cur) => {
                  const next = {
                    ...cur,
                    settings: { ...cur.settings, darkPage: !cur.settings.darkPage },
                  };
                  scheduleAutosave(next);
                  return next;
                })
              }
              onUpdateProject={updateProject}
              onSelectShot={(shotUid) => {
                setSelectedShotUid(shotUid);
                setDrawerOpen(true);
              }}
            />
          )}

          {tab === "Dashboard" && (
            <DashboardWorkspace
              project={project}
              profile={workspace.profile}
              onUpdateProject={updateProject}
              onNavigate={setTab}
            />
          )}

          {tab === "Story" && (
            <StoryWorkspace project={project} onUpdateProject={updateProject} />
          )}

          {tab === "Characters" && (
            <CharactersWorkspace
              project={project}
              authorName={workspace.profile.name}
              onUpdateProject={updateProject}
            />
          )}

          {tab === "Locations & Props" && (
            <LocationsPropsWorkspace
              project={project}
              authorName={workspace.profile.name}
              onUpdateProject={updateProject}
            />
          )}

          {tab === "Story Bible" && (
            <StoryBibleWorkspace project={project} onUpdateProject={updateProject} />
          )}

          {tab === "Timeline" && (
            <TimelineWorkspace project={project} onUpdateProject={updateProject} />
          )}

          {tab === "Continuity" && <ContinuityWorkspace project={project} />}

          {tab === "Search" && (
            <SearchWorkspace
              project={project}
              onUpdateProject={updateProject}
              onJumpToScene={(sUid, shUid) => {
                setSelectedSceneUid(sUid);
                if (shUid) {
                  setSelectedShotUid(shUid);
                  setDrawerOpen(true);
                }
                setTab("Screenplay");
              }}
            />
          )}

          {tab === "Readiness" && (
            <ReadinessWorkspace
              project={project}
              profile={workspace.profile}
              onUpdateProject={updateProject}
              onJump={(targetTab, sUid, shUid) => {
                if (sUid) setSelectedSceneUid(sUid);
                if (shUid) {
                  setSelectedShotUid(shUid);
                  setDrawerOpen(true);
                }
                setTab(targetTab);
              }}
            />
          )}

          {tab === "Env & Anchors (G3)" && (
            <EnvironmentG3Workspace project={project} onUpdateProject={updateProject} />
          )}

          {tab === "Character (G2)" && (
            <CharacterG2Workspace project={project} onUpdateProject={updateProject} />
          )}

          {tab === "Storyboard (G4)" && (
            <StoryboardG4Workspace project={project} onUpdateProject={updateProject} />
          )}

          {tab === "Look-Dev" && (
            <LookDevWorkspace project={project} onUpdateProject={updateProject} />
          )}

          {tab === "Render Jobs" && <RenderJobsWorkspace project={project} />}
          {tab === "Voice (G5)" && <VoiceG5Workspace project={project} onUpdateProject={updateProject} />}
          {tab === "Performance (G6)" && <PerformanceG6Workspace project={project} />}
          {tab === "Compare (X-02)" && <CompareX02Workspace />}
          {tab === "Delivery Mapping" && <DeliveryMappingWorkspace />}
          {tab === "Blocking & Actions" && <BlockingActionsWorkspace project={project} />}
          {tab === "Motion Library" && <MotionLibraryWorkspace />}
          {tab === "Path Preview" && <PathPreviewWorkspace />}
          {tab === "Scene Review (G7)" && <SceneReviewG7Workspace />}
          {tab === "Impact Viewer" && <ImpactViewerWorkspace />}

          {tab === "Exports" && (
            <ExportsWorkspace
              project={project}
              profile={workspace.profile}
              onImportProject={(imported, msg) => {
                setWorkspace((cur) => {
                  const next = {
                    ...cur,
                    projects: [...cur.projects, imported],
                    activeProjectId: imported.uid,
                  };
                  scheduleAutosave(next);
                  return next;
                });
                setSelectedSceneUid(imported.scenes[0]?.uid ?? null);
                setTab("Screenplay");
                setNotice(msg);
              }}
              onNotice={setNotice}
            />
          )}

          {tab === "Settings" && (
            <SettingsWorkspace
              profile={workspace.profile}
              settings={workspace.settings}
              onUpdateProfile={(patch) =>
                setWorkspace((cur) => {
                  const next = {
                    ...cur,
                    profile: { ...cur.profile, ...patch, updatedAt: stamp() },
                  };
                  scheduleAutosave(next);
                  return next;
                })
              }
              onUpdateSettings={(patch) =>
                setWorkspace((cur) => {
                  const next = { ...cur, settings: { ...cur.settings, ...patch } };
                  scheduleAutosave(next);
                  return next;
                })
              }
            />
          )}
        </main>

        {showRight && scene && (
          <DirectionDrawer
            project={project}
            scene={scene}
            authorName={workspace.profile.name}
            selectedShotUid={selectedShotUid}
            onSelectShot={setSelectedShotUid}
            onUpdateProject={updateProject}
            onClose={() => setDrawerOpen(false)}
          />
        )}
      </div>

      {/* Status Bar (UI.md §6) */}
      <footer className="statusbar">
        <div className="statusbar-group">
          {saveStatus === "error" ? (
            <ProvenanceBadge status="missing" label={saveError ?? "Save failed"} />
          ) : saveStatus === "saving" ? (
            <span>Saving locally…</span>
          ) : (
            <span style={{ color: "var(--accent)" }}>Saved {savedTimeLabel}</span>
          )}
          <span>{stats.totalWords} words</span>
          <span>~{stats.totalPages} pp (1 pg ≈ 1 min est.)</span>
          <span>{stats.totalScenes} scenes</span>
          <span>{stats.totalShots} shots</span>
        </div>
        <div className="statusbar-group">
          <button
            className="btn btn-ghost"
            style={{ padding: "1px 6px", fontSize: 11 }}
            onClick={() => setTab("Readiness")}
          >
            Readiness: {findingsCount} finding{findingsCount === 1 ? "" : "s"}
          </button>
          {project.g1Approval && (
            <ProvenanceBadge
              status={project.g1Approval.stale ? "stale" : "approved"}
              label={project.g1Approval.stale ? "G1 Stale" : "G1 Approved"}
            />
          )}
        </div>
      </footer>

      <CommandPalette
        open={paletteOpen}
        onClose={() => setPaletteOpen(false)}
        commands={commands}
      />
      <ShortcutSheet open={shortcutsOpen} onClose={() => setShortcutsOpen(false)} />

      {migrationReport && (
        <div className="modal-backdrop" role="dialog" aria-label="Migration report">
          <div className="modal-card">
            <h2 style={{ marginTop: 0 }}>Legacy Data Migration Report</h2>
            <p style={{ color: "var(--muted)" }}>
              Upgraded from {migrationReport.sourceVersion}. Review any items flagged below:
            </p>
            <ul>
              {migrationReport.items.map((item, i) => (
                <li key={i} style={{ marginBottom: 6 }}>
                  <strong>[{item.kind}]</strong> {item.entity}: {item.detail}
                </li>
              ))}
            </ul>
            <button className="btn btn-accent" onClick={() => setMigrationReport(null)}>
              Acknowledge
            </button>
          </div>
        </div>
      )}

      {notice && (
        <div className="toast" role="status">
          <span>{notice}</span>
          <button className="btn btn-ghost" onClick={() => setNotice("")}>
            ×
          </button>
        </div>
      )}
    </div>
  );
}
