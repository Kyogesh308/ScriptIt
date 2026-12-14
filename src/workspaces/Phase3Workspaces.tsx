import { Activity, Film, Footprints, GitBranch, ShieldCheck } from "lucide-react";
import { Project } from "../model/types";

export function BlockingActionsWorkspace({ project }: { project: Project }) {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Blocking & Actions</h1>
          <p>Director-authored @blocking/@intent actions only (no screenplay prose parsing).</p>
        </div>
      </div>
      <div className="card" style={{ background: "#2A2D32", borderColor: "var(--border)" }}>
        <p style={{ fontSize: 12, color: "#E6E7E9" }}>
          <Activity size={13} /> Scenes: {project.scenes.length} · Unmapped verbs emit <code>E-ACT-002</code>.
        </p>
      </div>
    </section>
  );
}

export function MotionLibraryWorkspace() {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Motion Library (Owned Kit)</h1>
          <p>Core clips: idle, walk, turn, stop, sit, stand, pick_up, put_down, open_door, close_door (LIC-0201).</p>
        </div>
      </div>
      <div className="card">
        <p style={{ fontSize: 12, color: "var(--muted)" }}>
          <Footprints size={13} /> 10 owned clips validated · Foot-contact windows &amp; ±15% speed limit (<code>E-LOC-001</code>).
        </p>
      </div>
    </section>
  );
}

export function PathPreviewWorkspace() {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Path Preview (Integer A*)</h1>
          <p>Deterministic 100 mm occupancy grid paths with obstacle clearance (E-PTH-001..003).</p>
        </div>
      </div>
      <div className="card">
        <p style={{ fontSize: 12, color: "var(--muted)" }}>
          Waypoints in µm · Engine-rendered top-down PNG only (no embedded 3D viewport).
        </p>
      </div>
    </section>
  );
}

export function SceneReviewG7Workspace() {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Scene Review (G6 / G7 Animatic)</h1>
          <p>Full scene preview with synchronised audio, motion, camera, and continuity checks (CON-001..007).</p>
        </div>
        <button className="btn btn-accent" type="button">
          <ShieldCheck size={13} /> Approve G7
        </button>
      </div>
      <div className="card" style={{ background: "#2A2D32", borderColor: "var(--border)" }}>
        <p style={{ fontSize: 12, color: "#E6E7E9" }}>
          <Film size={13} /> Hash-bound G6/G7 approvals · Stale approvals flagged automatically.
        </p>
      </div>
    </section>
  );
}

export function ImpactViewerWorkspace() {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Impact Viewer (Revision Invalidation)</h1>
          <p>Exact-set build-graph invalidation preview before applying edits (INV-001).</p>
        </div>
      </div>
      <div className="card">
        <p style={{ fontSize: 12, color: "var(--muted)" }}>
          <GitBranch size={13} /> Shows invalidated tracks, plans, previews, and voided approvals.
        </p>
      </div>
    </section>
  );
}
