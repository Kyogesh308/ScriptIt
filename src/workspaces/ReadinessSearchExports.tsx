import { CheckCircle2, Download, FileText, Play, Search, ShieldCheck, Upload } from "lucide-react";
import { ChangeEvent, useEffect, useRef, useState } from "react";
import { ProvenanceBadge } from "../components/ProvenanceBadge";
import {
  downloadBlob,
  exportProjectBundleZip,
  importProjectArchiveBytes,
  safeFileName,
  sha256Hex,
} from "../export/archive";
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
} from "../export/dossiers";
import { exportFdx } from "../export/fdx";
import { importFountainProject, scriptedProjectYaml, serializeFountain } from "../export/fountain";
import { generateScreenplayPdf } from "../export/pdf";
import { stamp, uid } from "../model/ids";
import { lintProject } from "../model/lint";
import { searchProject } from "../model/query";
import { AppSettings, AuthorProfile, Project, WorkspaceTab } from "../model/types";
import { callEngineRpc, EngineRpcResult } from "../storage/sidecar";

export function DashboardWorkspace({
  project,
  profile,
  onUpdateProject,
  onNavigate,
}: {
  project: Project;
  profile: AuthorProfile;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
  onNavigate: (tab: WorkspaceTab) => void;
}) {
  const [snapName, setSnapName] = useState("");
  const [snapNote, setSnapNote] = useState("");

  const createSnapshot = () => {
    const name = snapName.trim() || `Snapshot ${project.snapshots.length + 1}`;
    const snap = {
      uid: uid(),
      name,
      note: snapNote.trim(),
      createdAt: stamp(),
      projectJson: JSON.stringify(project),
    };
    onUpdateProject(
      (p) => ({ ...p, snapshots: [snap, ...p.snapshots] }),
      `Create snapshot "${name}"`
    );
    setSnapName("");
    setSnapNote("");
  };

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Project Dashboard</h1>
          <p>
            Writing as <strong>{profile.name}</strong>. Changes autosave locally—no manual Save button needed.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button className="btn btn-accent" onClick={() => onNavigate("Screenplay")}>
            Open Screenplay
          </button>
          <button className="btn" onClick={() => onNavigate("Readiness")}>
            Pipeline Readiness
          </button>
        </div>
      </div>

      <div className="card">
        <h2 style={{ fontSize: 14, marginTop: 0 }}>Project Metadata & Title Page</h2>
        <div className="grid-2">
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Title</label>
            <input
              value={project.title}
              onChange={(e) => onUpdateProject((p) => ({ ...p, title: e.target.value }))}
            />
          </div>
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Author Credit</label>
            <input
              value={project.author}
              onChange={(e) => onUpdateProject((p) => ({ ...p, author: e.target.value }))}
            />
          </div>
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Genre</label>
            <input
              value={project.genre}
              onChange={(e) => onUpdateProject((p) => ({ ...p, genre: e.target.value }))}
            />
          </div>
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Draft Label / Date</label>
            <div style={{ display: "flex", gap: 6 }}>
              <input
                value={project.titlePage.draft}
                placeholder="First Draft"
                onChange={(e) =>
                  onUpdateProject((p) => ({
                    ...p,
                    titlePage: { ...p.titlePage, draft: e.target.value },
                  }))
                }
              />
              <input
                value={project.titlePage.date}
                placeholder="YYYY-MM-DD"
                onChange={(e) =>
                  onUpdateProject((p) => ({
                    ...p,
                    titlePage: { ...p.titlePage, date: e.target.value },
                  }))
                }
              />
            </div>
          </div>
        </div>
        <div className="field-group">
          <label style={{ fontSize: 11, color: "var(--muted)" }}>Logline</label>
          <textarea
            rows={2}
            value={project.logline}
            onChange={(e) => onUpdateProject((p) => ({ ...p, logline: e.target.value }))}
          />
        </div>
        <div className="grid-2">
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Paper Size</label>
            <select
              value={project.config.paperSize}
              onChange={(e) =>
                onUpdateProject((p) => ({
                  ...p,
                  config: { ...p.config, paperSize: e.target.value as "A4" | "Letter" },
                }))
              }
            >
              <option value="A4">A4 (Default)</option>
              <option value="Letter">US Letter</option>
            </select>
          </div>
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Default Reference Frame (P)</label>
            <select
              value={project.config.referenceFrame}
              onChange={(e) =>
                onUpdateProject((p) => ({
                  ...p,
                  config: { ...p.config, referenceFrame: e.target.value as "camera" | "scene" },
                }))
              }
            >
              <option value="camera">Camera</option>
              <option value="scene">Scene</option>
            </select>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 style={{ fontSize: 14, marginTop: 0 }}>Named Snapshots ({project.snapshots.length})</h2>
        <div style={{ display: "flex", gap: 8, marginBottom: 10 }}>
          <input
            value={snapName}
            placeholder="Snapshot name (e.g. Pre-G1 polish)"
            onChange={(e) => setSnapName(e.target.value)}
          />
          <input
            value={snapNote}
            placeholder="Notes"
            onChange={(e) => setSnapNote(e.target.value)}
          />
          <button className="btn btn-accent" onClick={createSnapshot}>
            Save Snapshot
          </button>
        </div>
        {project.snapshots.map((s) => (
          <div
            key={s.uid}
            style={{
              display: "flex",
              justifyContent: "space-between",
              padding: "6px 0",
              borderBottom: "1px solid var(--border)",
            }}
          >
            <div>
              <strong>{s.name}</strong>{" "}
              <span style={{ color: "var(--muted)", fontSize: 11 }}>{s.note}</span>
            </div>
            <span className="mono" style={{ fontSize: 11, color: "var(--muted)" }}>
              {s.createdAt.slice(0, 16).replace("T", " ")}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}

export function SearchWorkspace({
  project,
  onUpdateProject,
  onJumpToScene,
}: {
  project: Project;
  onUpdateProject: (updater: (p: Project) => Project) => void;
  onJumpToScene: (sceneUid: string, shotUid?: string) => void;
}) {
  const [query, setQuery] = useState("");
  const hits = searchProject(project, query);

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Project Search & Query</h1>
          <p>
            Search across script, shots, notes, and bible. Supports{" "}
            <code>char:ARJUN</code>, <code>loc:CLASSROOM</code>, <code>angle:low</code>,{" "}
            <code>ready:unresolved</code>, <code>AND</code>, <code>OR</code>, <code>-</code>.
          </p>
        </div>
      </div>

      <div className="card">
        <div style={{ display: "flex", gap: 8 }}>
          <div style={{ position: "relative", flex: 1 }}>
            <input
              autoFocus
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder='e.g. char:ARJUN OR angle:low'
            />
          </div>
          <button
            className="btn"
            disabled={!query.trim()}
            onClick={() =>
              onUpdateProject((p) => ({
                ...p,
                savedQueries: [
                  ...p.savedQueries,
                  { uid: uid(), name: query.trim(), query: query.trim() },
                ],
              }))
            }
          >
            Save Query
          </button>
        </div>

        {project.savedQueries.length > 0 && (
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginTop: 8 }}>
            {project.savedQueries.map((sq) => (
              <button
                key={sq.uid}
                className="btn mono"
                style={{ fontSize: 11, padding: "2px 8px" }}
                onClick={() => setQuery(sq.query)}
              >
                <Search size={11} /> {sq.name}
              </button>
            ))}
          </div>
        )}
      </div>

      {query.trim() && (
        <div>
          <p style={{ color: "var(--muted)", fontSize: 12 }}>
            {hits.length} result{hits.length === 1 ? "" : "s"}
          </p>
          {hits.map((h) => (
            <div
              key={h.uid}
              className="card"
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 12,
                padding: 10,
              }}
            >
              <div>
                <div style={{ fontSize: 11, color: "var(--muted)" }}>
                  <span className="mono">{h.fieldLabel}</span> · {h.sceneLabel}
                </div>
                <div style={{ marginTop: 2 }}>{h.excerpt}</div>
              </div>
              {h.sceneUid && (
                <button
                  className="btn"
                  onClick={() => onJumpToScene(h.sceneUid!, h.shotUid)}
                >
                  Jump
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

export function ReadinessWorkspace({
  project,
  profile,
  onUpdateProject,
  onJump,
}: {
  project: Project;
  profile: AuthorProfile;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
  onJump: (tab: WorkspaceTab, sceneUid?: string, shotUid?: string) => void;
}) {
  const findings = lintProject(project);
  const [sourceHash, setSourceHash] = useState("");
  const [engineResult, setEngineResult] = useState<EngineRpcResult | null>(null);
  const [loadingEngine, setLoadingEngine] = useState(false);

  const pipelineExport = serializeFountain(project, "pipeline");

  useEffect(() => {
    sha256Hex(pipelineExport.text).then(setSourceHash);
  }, [pipelineExport.text]);

  const isStale = Boolean(
    project.g1Approval && project.g1Approval.sourceHash !== sourceHash && sourceHash !== ""
  );

  const runEngineCheck = async () => {
    setLoadingEngine(true);
    const res = await callEngineRpc("validate", {
      fountain: pipelineExport.text,
      project_yaml: scriptedProjectYaml(project),
    });
    setEngineResult(res);
    setLoadingEngine(false);
  };

  const approveG1 = () => {
    onUpdateProject(
      (p) => ({
        ...p,
        g1Approval: {
          approvedAt: stamp(),
          approvedBy: profile.name,
          stagingIrHash: sourceHash,
          sourceHash,
          stale: false,
        },
      }),
      "Record G1 Approval"
    );
  };

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Pipeline Readiness & G1 Review</h1>
          <p>
            Opt-in validation and Staging IR review. Standalone writing works with or without the Python engine.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button className="btn" onClick={runEngineCheck} disabled={loadingEngine}>
            <Play size={13} /> {loadingEngine ? "Running Engine…" : "Run Engine Check"}
          </button>
          <button
            className="btn btn-accent"
            onClick={approveG1}
            disabled={findings.some((f) => f.severity === "error")}
            title={
              findings.some((f) => f.severity === "error")
                ? "Resolve blocking errors before G1 approval"
                : "Approve current Staging source"
            }
          >
            <ShieldCheck size={13} /> Record G1 Approval
          </button>
        </div>
      </div>

      {/* G1 Status Card */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <strong>G1 Staging Approval</strong>
            <div className="mono" style={{ fontSize: 11, color: "var(--muted)", marginTop: 4 }}>
              Source SHA-256: {sourceHash || "computing…"}
            </div>
          </div>
          {!project.g1Approval ? (
            <ProvenanceBadge status="missing" label="Not Approved" />
          ) : isStale ? (
            <ProvenanceBadge status="stale" label="Stale (edited since G1)" />
          ) : (
            <ProvenanceBadge status="approved" label="Approved (G1)" />
          )}
        </div>
        {project.g1Approval && (
          <p style={{ fontSize: 12, color: "var(--muted)", marginTop: 8, marginBottom: 0 }}>
            Approved by {project.g1Approval.approvedBy} at{" "}
            {project.g1Approval.approvedAt.slice(0, 19).replace("T", " ")}
          </p>
        )}
      </div>

      {/* Engine Sidecar Status */}
      {engineResult && (
        <div className="card">
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <ProvenanceBadge
              status={engineResult.installed ? (engineResult.ok ? "approved" : "missing") : "default"}
              label={engineResult.installed ? (engineResult.ok ? "Engine OK" : "Engine Error") : "Engine Not Installed"}
            />
            <span>{engineResult.message}</span>
          </div>
        </div>
      )}

      {/* Local Advisory Lint Findings */}
      <div className="card">
        <h2 style={{ fontSize: 14, marginTop: 0 }}>
          Local Advisory Findings ({findings.length})
        </h2>
        {findings.length === 0 ? (
          <div style={{ display: "flex", alignItems: "center", gap: 8, color: "var(--accent)" }}>
            <CheckCircle2 size={15} /> Zero blocking or advisory findings.
          </div>
        ) : (
          findings.map((f) => (
            <div
              key={f.uid}
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 10,
                padding: "7px 0",
                borderBottom: "1px solid var(--border)",
              }}
            >
              <div>
                <span
                  className={`mono badge ${
                    f.severity === "error"
                      ? "badge-error"
                      : f.severity === "warning"
                        ? "badge-warning"
                        : "badge-info"
                  }`}
                  style={{ marginRight: 8 }}
                >
                  {f.code}
                </span>
                <span>{f.message}</span>
              </div>
              <button
                className="btn"
                onClick={() => onJump(f.targetTab, f.sceneUid, f.shotUid)}
              >
                Go to field
              </button>
            </div>
          ))
        )}
      </div>

      {/* Round-trip summary preview */}
      <div className="card">
        <h2 style={{ fontSize: 14, marginTop: 0 }}>Round-Trip Shot & Placement Summary</h2>
        {project.scenes.map((sc) => (
          <div key={sc.uid} style={{ marginBottom: 10 }}>
            <strong className="mono">{sc.pipelineId}</strong> · {sc.heading.raw}
            {sc.shots.length === 0 ? (
              <div style={{ fontSize: 12, color: "var(--muted)" }}>No shots declared.</div>
            ) : (
              <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                {sc.shots.map((sh) => (
                  <li key={sh.uid} style={{ fontSize: 12 }}>
                    <span className="mono">{sh.pipelineId}</span> ({sh.camera.size || "unset"},{" "}
                    {sh.camera.angle || "unset"}): {sh.storyboard || "—"} | Anchors:{" "}
                    {Object.entries(sh.namedAnchors)
                      .map(([k, v]) => `${k}→${v}`)
                      .join(", ") || "none"}
                  </li>
                ))}
              </ul>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}

export function ExportsWorkspace({
  project,
  profile,
  onImportProject,
  onNotice,
}: {
  project: Project;
  profile: AuthorProfile;
  onImportProject: (p: Project, msg: string) => void;
  onNotice: (msg: string) => void;
}) {
  const archiveInput = useRef<HTMLInputElement>(null);
  const fountainInput = useRef<HTMLInputElement>(null);
  const slug = safeFileName(project.title);

  const handleArchiveImport = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const buf = await file.arrayBuffer();
      const { project: imported, note } = await importProjectArchiveBytes(buf, profile.name);
      onImportProject(imported, note);
    } catch (err) {
      onNotice(err instanceof Error ? err.message : "Failed to import .scriptit archive.");
    } finally {
      e.target.value = "";
    }
  };

  const handleFountainImport = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const title = file.name.replace(/\.fountain$/i, "") || "Imported Screenplay";
      const imported = importFountainProject(text, title, profile.name);
      onImportProject(imported, `Imported Fountain script "${title}" as a new project.`);
    } catch (err) {
      onNotice(err instanceof Error ? err.message : "Failed to import Fountain file.");
    } finally {
      e.target.value = "";
    }
  };

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Exports, Dossiers & Import</h1>
          <p>
            Deterministic, byte-stable outputs from the current autosaved model. No credentials are ever exported.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button className="btn" onClick={() => fountainInput.current?.click()}>
            <Upload size={13} /> Import .fountain
          </button>
          <button className="btn btn-accent" onClick={() => archiveInput.current?.click()}>
            <Upload size={13} /> Import .scriptit
          </button>
        </div>
      </div>

      <input
        ref={archiveInput}
        type="file"
        accept=".scriptit,.json,.zip"
        className="hidden-input"
        onChange={handleArchiveImport}
      />
      <input
        ref={fountainInput}
        type="file"
        accept=".fountain,.txt"
        className="hidden-input"
        onChange={handleFountainImport}
      />

      <div className="grid-2">
        <div className="card">
          <h2 style={{ fontSize: 14, marginTop: 0 }}>Industry Screenplay</h2>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <button
              className="btn"
              onClick={async () => {
                const bytes = await generateScreenplayPdf(project);
                downloadBlob(`${slug}.pdf`, bytes, "application/pdf");
                onNotice("Paginated PDF downloaded.");
              }}
            >
              <Download size={13} /> Screenplay PDF ({project.config.paperSize}, pdf-lib)
            </button>
            <button
              className="btn"
              onClick={() => {
                downloadBlob(
                  `${slug}.fountain`,
                  serializeFountain(project, "industry").text,
                  "text/plain;charset=utf-8"
                );
                onNotice("Industry .fountain downloaded.");
              }}
            >
              <Download size={13} /> Fountain (.fountain, industry profile)
            </button>
            <button
              className="btn"
              onClick={() => {
                downloadBlob(`${slug}.fdx`, exportFdx(project), "application/xml;charset=utf-8");
                onNotice("Final Draft .fdx downloaded.");
              }}
            >
              <Download size={13} /> Final Draft (.fdx)
            </button>
            <button
              className="btn"
              onClick={() => {
                downloadBlob(`${slug}.txt`, exportScreenplayTxt(project), "text/plain;charset=utf-8");
                onNotice("Plain text .txt downloaded.");
              }}
            >
              <Download size={13} /> Plain Text (.txt)
            </button>
          </div>
        </div>

        <div className="card">
          <h2 style={{ fontSize: 14, marginTop: 0 }}>Pipeline Source & Archive</h2>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <button
              className="btn btn-accent"
              onClick={async () => {
                const zipBytes = await exportProjectBundleZip(project);
                downloadBlob(`${slug}.scriptit`, zipBytes, "application/zip");
                onNotice("Full .scriptit project bundle (zip) downloaded.");
              }}
            >
              <Download size={13} /> Complete Project Bundle (.scriptit zip)
            </button>
            <button
              className="btn"
              onClick={() => {
                const res = serializeFountain(project, "pipeline");
                downloadBlob("screenplay.fountain", res.text, "text/plain;charset=utf-8");
                onNotice("Pipeline screenplay.fountain downloaded.");
              }}
            >
              <Download size={13} /> Pipeline Fountain (with @shot/@character/@location blocks)
            </button>
            <button
              className="btn"
              onClick={() => {
                downloadBlob(
                  "scripted.project.yaml",
                  scriptedProjectYaml(project),
                  "text/yaml;charset=utf-8"
                );
                onNotice("scripted.project.yaml downloaded.");
              }}
            >
              <Download size={13} /> scripted.project.yaml
            </button>
            <button
              className="btn"
              onClick={() => {
                const res = serializeFountain(project, "pipeline");
                downloadBlob(
                  "sourcemap.json",
                  JSON.stringify(res.sourcemap, null, 2),
                  "application/json"
                );
                onNotice("sourcemap.json downloaded.");
              }}
            >
              <Download size={13} /> sourcemap.json
            </button>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 style={{ fontSize: 14, marginTop: 0 }}>Standalone Production Dossiers</h2>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("01_scene_breakdown.md", generateSceneBreakdown(project).md, "text/markdown")
            }
          >
            <FileText size={13} /> Scene Breakdown (.md)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("01_scene_breakdown.csv", generateSceneBreakdown(project).csv, "text/csv")
            }
          >
            <FileText size={13} /> Scene Breakdown (.csv)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("02_character_dossier.md", generateCharacterDossier(project), "text/markdown")
            }
          >
            <FileText size={13} /> Character Dossier (.md)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("03_directors_book.md", generateDirectorsBook(project), "text/markdown")
            }
          >
            <FileText size={13} /> Director&apos;s Book (.md)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("04_shot_list_camera_guide.csv", generateShotList(project).csv, "text/csv")
            }
          >
            <FileText size={13} /> Shot List (.csv)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("05_continuity_bible.md", generateContinuityBible(project).md, "text/markdown")
            }
          >
            <FileText size={13} /> Continuity Bible (.md)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("06_locations_and_props.csv", generateLocationsAndProps(project).csv, "text/csv")
            }
          >
            <FileText size={13} /> Locations & Props (.csv)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("07_story_bible_and_timeline.md", generateStoryBibleAndTimeline(project), "text/markdown")
            }
          >
            <FileText size={13} /> Story Bible & Timeline (.md)
          </button>
          <button
            className="btn"
            onClick={() =>
              downloadBlob("08_creative_intent_ledger.md", generateIntentLedger(project), "text/markdown")
            }
          >
            <FileText size={13} /> Creative Intent Ledger (.md)
          </button>
        </div>
      </div>
    </section>
  );
}

export function SettingsWorkspace({
  profile,
  settings,
  onUpdateProfile,
  onUpdateSettings,
}: {
  profile: AuthorProfile;
  settings: AppSettings;
  onUpdateProfile: (patch: Partial<AuthorProfile>) => void;
  onUpdateSettings: (patch: Partial<AppSettings>) => void;
}) {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Author Profile & Appearance</h1>
          <p>
            No login or passwords required (ADR-S10). Changes autosave immediately to local storage.
          </p>
        </div>
      </div>

      <div className="card">
        <h2 style={{ fontSize: 14, marginTop: 0 }}>Author Profile</h2>
        <div className="grid-2">
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Author Name</label>
            <input
              value={profile.name}
              onChange={(e) => onUpdateProfile({ name: e.target.value })}
            />
          </div>
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Contact / Email (for Title Page)</label>
            <input
              value={profile.email}
              onChange={(e) => onUpdateProfile({ email: e.target.value })}
            />
          </div>
        </div>
      </div>

      <div className="card">
        <h2 style={{ fontSize: 14, marginTop: 0 }}>Theme & Screenplay Appearance</h2>
        <div className="grid-2">
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Application Theme</label>
            <select
              value={settings.theme}
              onChange={(e) => onUpdateSettings({ theme: e.target.value as "dark" | "light" })}
            >
              <option value="dark">Dark (Default)</option>
              <option value="light">Light</option>
            </select>
          </div>
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Screenplay Font</label>
            <select
              value={settings.font}
              onChange={(e) => onUpdateSettings({ font: e.target.value })}
            >
              {["Courier Prime", "Courier New", "IBM Plex Mono", "JetBrains Mono", "Consolas"].map(
                (f) => (
                  <option key={f} value={f}>
                    {f}
                  </option>
                )
              )}
            </select>
          </div>
        </div>

        <div className="field-group">
          <label style={{ fontSize: 11, color: "var(--muted)" }}>
            Screenplay Font Size: {settings.fontSize}px
          </label>
          <input
            type="range"
            min={14}
            max={23}
            value={settings.fontSize}
            onChange={(e) => onUpdateSettings({ fontSize: Number(e.target.value) })}
          />
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
          <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <input
              type="checkbox"
              style={{ width: "auto" }}
              checked={settings.darkPage}
              onChange={(e) => onUpdateSettings({ darkPage: e.target.checked })}
            />
            Dark Page mode for night writing
          </label>
          <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <input
              type="checkbox"
              style={{ width: "auto" }}
              checked={settings.highContrast}
              onChange={(e) => onUpdateSettings({ highContrast: e.target.checked })}
            />
            High-contrast mode
          </label>
          <label style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <input
              type="checkbox"
              style={{ width: "auto" }}
              checked={settings.reducedMotion}
              onChange={(e) => onUpdateSettings({ reducedMotion: e.target.checked })}
            />
            Reduced motion
          </label>
        </div>
      </div>
    </section>
  );
}
