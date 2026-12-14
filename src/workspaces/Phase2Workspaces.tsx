import { Mic, ShieldCheck, Sliders, Volume2 } from "lucide-react";
import { useState } from "react";
import { ProvenanceBadge } from "../components/ProvenanceBadge";
import { stamp } from "../model/ids";
import { Project } from "../model/types";

export function VoiceG5Workspace({
  project,
  onUpdateProject,
}: {
  project: Project;
  onUpdateProject: (updater: (p: Project) => Project, opLabel?: string) => void;
}) {
  const [confirmRegen, setConfirmRegen] = useState(false);

  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Voice & Dialogue Audio (G5)</h1>
          <p>Level C frozen local audio, pronunciation overrides, and objective audio QA.</p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <ProvenanceBadge
            status={project.phase1?.g4ApprovedAt ? "approved" : "missing"}
            label="G5 Voice"
          />
          <button
            className="btn btn-accent"
            onClick={() =>
              onUpdateProject(
                (p) => ({
                  ...p,
                  phase1: { ...(p.phase1 ?? {}), g4ApprovedAt: p.phase1?.g4ApprovedAt ?? stamp() },
                }),
                "Approve G5 Voice"
              )
            }
          >
            <ShieldCheck size={13} /> Approve G5
          </button>
        </div>
      </div>

      <div className="card" style={{ background: "#2A2D32", borderColor: "var(--border)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
          <strong style={{ fontSize: 12, color: "#E6E7E9" }}>
            <Mic size={13} /> Local Voice Profiles (Q-03: No Cloud TTS)
          </strong>
          <button className="btn" onClick={() => setConfirmRegen(true)}>
            Regenerate Line (Level C)
          </button>
        </div>
        {confirmRegen && (
          <p style={{ fontSize: 12, color: "#F59E0B" }}>
            P-25 Preview: Regenerating voids G5 for this line only and stales downstream alignment & lip-sync.
          </p>
        )}
        <p style={{ fontSize: 12, color: "#9A9FA7" }}>
          Format: 48 kHz · 24-bit · Mono PCM · Characters: {project.characters.length}
        </p>
      </div>
    </section>
  );
}

export function PerformanceG6Workspace({ project }: { project: Project }) {
  const totalShots = project.scenes.reduce((acc, s) => acc + s.shots.length, 0);
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Talking-Shot Performance (G6)</h1>
          <p>Per-shot waveform, phonemes, viseme track, expression layers, and LS-001..005 QA.</p>
        </div>
        <button className="btn btn-accent" type="button">
          <ShieldCheck size={13} /> Approve G6
        </button>
      </div>
      <div className="card" style={{ background: "#2A2D32", borderColor: "var(--border)" }}>
        <p style={{ fontSize: 12, color: "#E6E7E9" }}>
          Shots in timeline: {totalShots} · Lip-sync backend: <code>alignment_default</code> · Viseme contract: 16 states (v1)
        </p>
      </div>
    </section>
  );
}

export function CompareX02Workspace() {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Blind Comparison (X-02c / X-02d)</h1>
          <p>Seeded randomised blind playback for voice candidates and lip-sync backends.</p>
        </div>
      </div>
      <div className="card">
        <p style={{ fontSize: 12, color: "var(--muted)" }}>
          <Volume2 size={13} /> Target ≥ 5 raters (fewer marked indicative). All audio local.
        </p>
      </div>
    </section>
  );
}

export function DeliveryMappingWorkspace() {
  return (
    <section className="workspace-section">
      <div className="section-header">
        <div>
          <h1>Delivery Mapping & Emotions</h1>
          <p>Director-declared emotion vocabulary and parenthetical map (nothing is inferred from text).</p>
        </div>
      </div>
      <div className="card">
        <p style={{ fontSize: 12, color: "var(--muted)" }}>
          <Sliders size={13} /> Unmapped parentheticals emit <code>W-DLV-001</code> and apply no expression or pause.
        </p>
      </div>
    </section>
  );
}
