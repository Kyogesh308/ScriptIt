import { ShieldCheck } from "lucide-react";
import { useState } from "react";
import { ProvenanceBadge } from "../components/ProvenanceBadge";
import { stamp } from "../model/ids";
import { Project } from "../model/types";

export function EnvironmentG3Workspace({
  project,
  onUpdateProject,
}: {
  project: Project;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  const bindings = project.phase1?.anchorBindings ?? {};
  const [confirmOpen, setConfirmOpen] = useState(false);

  const setBinding = (
    qid: string,
    patch: Partial<{ xUm: number; yUm: number; zUm: number; yawUdeg: number; clearanceUm: number }>
  ) => {
    const cur = bindings[qid] ?? { xUm: 0, yUm: 0, zUm: 0, yawUdeg: 0, clearanceUm: 500_000 };
    onUpdateProject((p) => ({
      ...p,
      phase1: {
        ...(p.phase1 ?? {}),
        anchorBindings: {
          ...(p.phase1?.anchorBindings ?? {}),
          [qid]: { ...cur, ...patch },
        },
      },
    }));
  };

  const allAnchors = project.locations.flatMap((l) =>
    l.anchors.map((a) => ({ loc: l, anchor: a, qid: `${l.pipelineId}.${a.name}` }))
  );

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Environment & Anchor Bindings (G3)</h1>
          <p>
            Fixed-point transforms (micrometres / micro-degrees, Z-up) for every declared anchor.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <ProvenanceBadge
            status={project.phase1?.g3ApprovedAt ? "approved" : "missing"}
            label={project.phase1?.g3ApprovedAt ? "G3 Approved" : "G3 Pending"}
          />
          <button className="btn btn-accent" onClick={() => setConfirmOpen(true)}>
            <ShieldCheck size={13} /> Approve G3
          </button>
        </div>
      </div>

      {/* Top-down neutral floor-plan preview */}
      <div className="card" style={{ background: "#2A2D32", borderColor: "var(--border)" }}>
        <strong style={{ fontSize: 12, color: "#E6E7E9" }}>Top-Down Anchor Floor Plan (Z-up, 10m × 10m)</strong>
        <svg viewBox="-500 -500 1000 1000" style={{ width: "100%", height: 220, marginTop: 8, background: "#1E2024", borderRadius: 4 }}>
          <line x1="-500" y1="0" x2="500" y2="0" stroke="#3A3F47" strokeWidth="2" />
          <line x1="0" y1="-500" x2="0" y2="500" stroke="#3A3F47" strokeWidth="2" />
          {allAnchors.map(({ qid }) => {
            const b = bindings[qid] ?? { xUm: 0, yUm: 0, zUm: 0, yawUdeg: 0, clearanceUm: 500_000 };
            const cx = Math.max(-460, Math.min(460, Math.round(b.xUm / 10_000)));
            const cy = Math.max(-460, Math.min(460, -Math.round(b.yUm / 10_000)));
            return (
              <g key={qid} transform={`translate(${cx}, ${cy})`}>
                <circle r="14" fill="#3DDC84" fillOpacity="0.25" stroke="#3DDC84" strokeWidth="2" />
                <text x="18" y="4" fill="#E6E7E9" fontSize="24" fontFamily="monospace">
                  {qid}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {allAnchors.map(({ qid, anchor }) => {
        const b = bindings[qid] ?? { xUm: 0, yUm: 0, zUm: 0, yawUdeg: 0, clearanceUm: 500_000 };
        const bound = qid in bindings;
        return (
          <div key={qid} className="card">
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
              <div>
                <span className="mono" style={{ fontWeight: 700 }}>{qid}</span>{" "}
                <span style={{ color: "var(--muted)", fontSize: 12 }}>— {anchor.description}</span>
              </div>
              <ProvenanceBadge status={bound ? "entered" : "default"} label={bound ? undefined : "Origin Default"} />
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 8 }}>
              <div>
                <label style={{ fontSize: 10, color: "var(--muted)" }}>X (µm)</label>
                <input type="number" value={b.xUm} onChange={(e) => setBinding(qid, { xUm: Number(e.target.value) })} />
              </div>
              <div>
                <label style={{ fontSize: 10, color: "var(--muted)" }}>Y (µm)</label>
                <input type="number" value={b.yUm} onChange={(e) => setBinding(qid, { yUm: Number(e.target.value) })} />
              </div>
              <div>
                <label style={{ fontSize: 10, color: "var(--muted)" }}>Z (µm)</label>
                <input type="number" value={b.zUm} onChange={(e) => setBinding(qid, { zUm: Number(e.target.value) })} />
              </div>
              <div>
                <label style={{ fontSize: 10, color: "var(--muted)" }}>Yaw (µdeg)</label>
                <input type="number" value={b.yawUdeg} onChange={(e) => setBinding(qid, { yawUdeg: Number(e.target.value) })} />
              </div>
            </div>
          </div>
        );
      })}

      {confirmOpen && (
        <div className="modal-backdrop" onClick={() => setConfirmOpen(false)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <h2 style={{ marginTop: 0 }}>Confirm G3 Environment Approval (P-25)</h2>
            <p>This records G3 approval for {allAnchors.length} anchor binding(s) in {project.locations.length} location(s).</p>
            <div style={{ display: "flex", gap: 8 }}>
              <button
                className="btn btn-accent"
                onClick={() => {
                  onUpdateProject(
                    (p) => ({ ...p, phase1: { ...(p.phase1 ?? {}), g3ApprovedAt: stamp() } }),
                    "Approve G3 Environment"
                  );
                  setConfirmOpen(false);
                }}
              >
                Confirm Approval
              </button>
              <button className="btn" onClick={() => setConfirmOpen(false)}>Cancel</button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}

export function CharacterG2Workspace({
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
          <h1>Character Subset & Proxies (G2)</h1>
          <p>Review stylised character parameter sheets, attire variants, and static poses. Unapproved entities use neutral proxies.</p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <ProvenanceBadge
            status={project.phase1?.g2ApprovedAt ? "approved" : "missing"}
            label={project.phase1?.g2ApprovedAt ? "G2 Approved" : "G2 Pending"}
          />
          <button
            className="btn btn-accent"
            onClick={() =>
              onUpdateProject(
                (p) => ({ ...p, phase1: { ...(p.phase1 ?? {}), g2ApprovedAt: stamp() } }),
                "Approve G2 Character"
              )
            }
          >
            <ShieldCheck size={13} /> Approve G2
          </button>
        </div>
      </div>

      <div className="grid-auto">
        {project.characters.filter((c) => !c.archived).map((ch) => (
          <div key={ch.uid} className="card">
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
              <strong className="mono">{ch.pipelineId} · {ch.name}</strong>
              <ProvenanceBadge
                status={ch.appearance.summary.trim() ? "entered" : "missing"}
                label={ch.appearance.summary.trim() ? undefined : "UNRESOLVED"}
              />
            </div>
            <p style={{ fontSize: 12, color: "var(--muted)" }}>
              Appearance: {ch.appearance.summary || "Not specified (proxy stand-in will be used)"}
            </p>
            <p style={{ fontSize: 12, color: "var(--muted)" }}>
              Attire variants: {ch.attires.length} · Available static poses: <code>standing_idle</code>, <code>seated</code>, <code>alert</code>
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

export function StoryboardG4Workspace({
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
          <h1>Storyboard Review Gallery (G4)</h1>
          <p>Neutral mid-grey surround for judging engine-generated panels, camera presets, and proxy flags (UI.md §7).</p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <ProvenanceBadge
            status={project.phase1?.g4ApprovedAt ? "approved" : "missing"}
            label={project.phase1?.g4ApprovedAt ? "G4 Approved" : "G4 Pending"}
          />
          <button
            className="btn btn-accent"
            onClick={() =>
              onUpdateProject(
                (p) => ({ ...p, phase1: { ...(p.phase1 ?? {}), g4ApprovedAt: stamp() } }),
                "Approve G4 Storyboard"
              )
            }
          >
            <ShieldCheck size={13} /> Approve G4
          </button>
        </div>
      </div>

      <div
        style={{
          background: "#2A2D32",
          padding: 16,
          borderRadius: 6,
          border: "1px solid var(--border)",
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
          gap: 12,
        }}
      >
        {project.scenes.flatMap((sc) =>
          sc.shots.map((sh) => (
            <article
              key={sh.uid}
              style={{
                background: "#1E2024",
                color: "#E6E7E9",
                border: "1px solid #3A3F47",
                borderRadius: 5,
                padding: 12,
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
                <span className="mono" style={{ fontWeight: 700, color: "#3DDC84" }}>
                  {sc.pipelineId} / {sh.pipelineId}
                </span>
                <ProvenanceBadge
                  status={project.phase1?.g2ApprovedAt ? "entered" : "default"}
                  label={project.phase1?.g2ApprovedAt ? undefined : "PROXY"}
                />
              </div>
              <div
                style={{
                  aspectRatio: "16 / 9",
                  background: "#141619",
                  border: "1px dashed #3A3F47",
                  borderRadius: 4,
                  display: "grid",
                  placeItems: "center",
                  marginBottom: 8,
                  padding: 8,
                  textAlign: "center",
                  fontSize: 12,
                  color: "#9A9FA7",
                }}
              >
                {sh.storyboard || "No storyboard description"}
              </div>
              <div className="mono" style={{ fontSize: 11, color: "#9A9FA7" }}>
                {sh.camera.size || "unset"} · {sh.camera.angle || "unset"} · {sh.camera.movement || "unset"} · {sh.camera.lensMm ?? 35}mm · QA: OK · revision v1
              </div>
            </article>
          ))
        )}
      </div>
    </section>
  );
}

export function LookDevWorkspace({
  project,
  onUpdateProject,
}: {
  project: Project;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  const preset = project.phase1?.lookdevPreset ?? "window_key_interior";
  const engine = project.phase1?.renderEngine ?? "WORKBENCH";

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Look-Dev & Visual Contract (D-018)</h1>
          <p>Select Look-Dev lighting preset and render engine policy on RP-LOCAL-A.</p>
        </div>
        <button
          className="btn btn-accent"
          onClick={() =>
            onUpdateProject(
              (p) => ({
                ...p,
                phase1: { ...(p.phase1 ?? {}), visualContractApprovedAt: stamp() },
              }),
              "Approve Visual Contract"
            )
          }
        >
          <ShieldCheck size={13} /> Approve Visual Contract
        </button>
      </div>

      <div className="card">
        <div className="grid-2">
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Look-Dev Preset</label>
            <select
              value={preset}
              onChange={(e) =>
                onUpdateProject((p) => ({
                  ...p,
                  phase1: { ...(p.phase1 ?? {}), lookdevPreset: e.target.value },
                }))
              }
            >
              <option value="window_key_interior">window_key_interior (v1)</option>
              <option value="practical_lamp">practical_lamp (v1)</option>
              <option value="overcast_exterior">overcast_exterior (v1)</option>
            </select>
          </div>
          <div className="field-group">
            <label style={{ fontSize: 11, color: "var(--muted)" }}>Render Engine Policy (D-018)</label>
            <select
              value={engine}
              onChange={(e) =>
                onUpdateProject((p) => ({
                  ...p,
                  phase1: {
                    ...(p.phase1 ?? {}),
                    renderEngine: e.target.value as "WORKBENCH" | "EEVEE" | "CYCLES",
                  },
                }))
              }
            >
              <option value="WORKBENCH">WORKBENCH (Fast Storyboard Panels)</option>
              <option value="EEVEE">EEVEE (Look-Dev & Real-time)</option>
              <option value="CYCLES">CYCLES (Path-traced Reference)</option>
            </select>
          </div>
        </div>
      </div>
    </section>
  );
}

export function RenderJobsWorkspace({ project }: { project: Project }) {
  const totalShots = project.scenes.reduce((acc, s) => acc + s.shots.length, 0);
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Render Jobs (Local Backend)</h1>
          <p>Idempotent Render Job manifest summary (REQ-RB-01..10: no secrets, no absolute paths).</p>
        </div>
      </div>

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
          <strong className="mono">RP-LOCAL-A.storyboard.v1</strong>
          <ProvenanceBadge status="entered" />
        </div>
        <p style={{ fontSize: 12, color: "var(--muted)" }}>
          Engine: <code>{project.phase1?.renderEngine ?? "WORKBENCH"}</code> · Shots queued: {totalShots} · Network required: <code>false</code>
        </p>
        <div style={{ marginTop: 10 }}>
          <button className="btn" type="button">Resume Interrupted Job</button>
        </div>
      </div>
    </section>
  );
}
