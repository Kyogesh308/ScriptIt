import { useEffect, useState } from "react";
import { WorkspaceMode, WorkspaceTab } from "../model/types";

export interface CommandItem {
  id: string;
  label: string;
  hint?: string;
  action: () => void;
}

export function CommandPalette({
  open,
  onClose,
  commands,
}: {
  open: boolean;
  onClose: () => void;
  commands: CommandItem[];
}) {
  const [query, setQuery] = useState("");

  useEffect(() => {
    if (open) setQuery("");
  }, [open]);

  if (!open) return null;

  const filtered = commands.filter(
    (c) =>
      c.label.toLowerCase().includes(query.toLowerCase()) ||
      (c.hint ?? "").toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-label="Command palette">
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div style={{ marginBottom: 10 }}>
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type a command or workspace name…"
            onKeyDown={(e) => {
              if (e.key === "Escape") onClose();
              if (e.key === "Enter" && filtered[0]) {
                filtered[0].action();
                onClose();
              }
            }}
          />
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          {filtered.map((cmd) => (
            <button
              key={cmd.id}
              className="btn"
              style={{ justifyContent: "space-between", width: "100%" }}
              onClick={() => {
                cmd.action();
                onClose();
              }}
            >
              <span>{cmd.label}</span>
              {cmd.hint && <span className="mono" style={{ color: "var(--muted)", fontSize: 11 }}>{cmd.hint}</span>}
            </button>
          ))}
          {filtered.length === 0 && (
            <p style={{ color: "var(--muted)", margin: 8 }}>No matching commands.</p>
          )}
        </div>
      </div>
    </div>
  );
}

export function ShortcutSheet({ open, onClose }: { open: boolean; onClose: () => void }) {
  if (!open) return null;
  const rows: Array<[string, string]> = [
    ["Enter (in screenplay)", "Create next logical element (Character → Dialogue → Action)"],
    ["Shift + Enter", "Insert line break inside current screenplay element"],
    ["Tab / Shift + Tab", "Cycle current element type"],
    ["Backspace (empty element)", "Delete element and focus previous"],
    ["Type /shot", "Insert an inline Shot Marker and create a Shot"],
    ["Ctrl + Z / Ctrl + Y", "Undo / Redo project changes"],
    ["Ctrl + F", "Find in project"],
    ["Ctrl + P", "Open Command Palette"],
    ["Ctrl + /", "Open Keyboard Shortcuts"],
    ["F11", "Toggle Focus / Immersive Mode"],
  ];

  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-label="Keyboard shortcuts">
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-header" style={{ padding: "0 0 10px", marginBottom: 10 }}>
          <strong>Keyboard Shortcuts</strong>
          <button className="btn btn-ghost" onClick={onClose}>
            Close
          </button>
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
          {rows.map(([k, desc]) => (
            <div
              key={k}
              style={{
                display: "flex",
                justifyContent: "space-between",
                gap: 12,
                padding: "4px 0",
                borderBottom: "1px solid var(--border)",
              }}
            >
              <span className="mono" style={{ color: "var(--accent)", fontSize: 12 }}>
                {k}
              </span>
              <span style={{ color: "var(--muted)", textAlign: "right" }}>{desc}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export const WORKSPACE_TABS: WorkspaceTab[] = [
  "Screenplay",
  "Dashboard",
  "Story",
  "Characters",
  "Locations & Props",
  "Story Bible",
  "Timeline",
  "Continuity",
  "Search",
  "Readiness",
  "Env & Anchors (G3)",
  "Character (G2)",
  "Storyboard (G4)",
  "Look-Dev",
  "Render Jobs",
  "Voice (G5)",
  "Performance (G6)",
  "Compare (X-02)",
  "Delivery Mapping",
  "Blocking & Actions",
  "Motion Library",
  "Path Preview",
  "Scene Review (G7)",
  "Impact Viewer",
  "Exports",
  "Settings",
];

export const WORKSPACE_MODES: WorkspaceMode[] = ["Write", "Direct", "Review"];
