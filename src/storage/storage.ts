import { createSampleProject, DEFAULT_PROFILE, DEFAULT_SETTINGS } from "../model/defaults";
import { migrateLegacyStore } from "../model/migrations";
import { AppSettings, AuthorProfile, MigrationReport, Project } from "../model/types";

export const V3_STORAGE_KEY = "scriptit.workspace.v3";
export const QUARANTINE_KEY = "scriptit.quarantine.v3";
const V2_KEY = "scriptit.workspace.v2";
const V1_KEY = "scriptit.workspace.v1";

export interface WorkspaceState {
  schemaVersion: 3;
  profile: AuthorProfile;
  settings: AppSettings;
  projects: Project[];
  activeProjectId: string | null;
  lastSavedAt: string | null;
}

export interface LoadResult {
  state: WorkspaceState;
  corruptRaw: string | null;
  migrationReport: MigrationReport | null;
  error: string | null;
}

export const isTauriRuntime = (): boolean =>
  typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;

async function tauriInvoke<T>(cmd: string, args?: Record<string, unknown>): Promise<T> {
  const mod = await import("@tauri-apps/api/core");
  return mod.invoke<T>(cmd, args);
}

export function validateWorkspaceState(raw: unknown): raw is WorkspaceState {
  if (!raw || typeof raw !== "object") return false;
  const obj = raw as Record<string, unknown>;
  return (
    obj.schemaVersion === 3 &&
    typeof obj.profile === "object" &&
    obj.profile !== null &&
    Array.isArray(obj.projects)
  );
}

export async function loadWorkspace(): Promise<LoadResult> {
  // 1. Try Tauri native folder storage first if running in desktop shell
  if (isTauriRuntime()) {
    try {
      const res = await tauriInvoke<{
        profile: AuthorProfile | null;
        settings: AppSettings | null;
        projects: Project[];
      }>("load_workspace_state");

      if (res.projects && res.projects.length > 0) {
        const profile = res.profile ?? DEFAULT_PROFILE();
        const settings = { ...DEFAULT_SETTINGS, ...(res.settings ?? {}) };
        return {
          state: {
            schemaVersion: 3,
            profile,
            settings,
            projects: res.projects,
            activeProjectId: res.projects[0]?.uid ?? null,
            lastSavedAt: new Date().toISOString(),
          },
          corruptRaw: null,
          migrationReport: null,
          error: null,
        };
      }
    } catch {
      // Fall through to localStorage check/migration
    }
  }

  // 2. Check v3 localStorage
  try {
    const rawV3 = localStorage.getItem(V3_STORAGE_KEY);
    if (rawV3 !== null) {
      let parsed: unknown;
      try {
        parsed = JSON.parse(rawV3);
      } catch {
        // NEVER overwrite corrupt data silently (T-01 / F-01)
        try {
          localStorage.setItem(QUARANTINE_KEY, rawV3);
        } catch {
          // ignore secondary quota error
        }
        const fallback = createFreshWorkspace();
        return {
          state: fallback,
          corruptRaw: rawV3,
          migrationReport: null,
          error: "Saved workspace data could not be parsed. Raw data was quarantined for recovery.",
        };
      }
      if (!validateWorkspaceState(parsed)) {
        try {
          localStorage.setItem(QUARANTINE_KEY, rawV3);
        } catch {
          // ignore
        }
        const fallback = createFreshWorkspace();
        return {
          state: fallback,
          corruptRaw: rawV3,
          migrationReport: null,
          error: "Saved workspace failed schema validation. Raw data was quarantined for recovery.",
        };
      }
      return {
        state: {
          ...parsed,
          settings: { ...DEFAULT_SETTINGS, ...parsed.settings },
        },
        corruptRaw: null,
        migrationReport: null,
        error: null,
      };
    }

    // 3. Migrate legacy v2 / v1 if present
    const rawLegacy = localStorage.getItem(V2_KEY) ?? localStorage.getItem(V1_KEY);
    if (rawLegacy) {
      try {
        const parsedLegacy = JSON.parse(rawLegacy);
        const { profile, projects, report } = migrateLegacyStore(parsedLegacy);
        const state: WorkspaceState = {
          schemaVersion: 3,
          profile,
          settings: DEFAULT_SETTINGS,
          projects: projects.length > 0 ? projects : [createSampleProject(profile.name)],
          activeProjectId: projects[0]?.uid ?? null,
          lastSavedAt: new Date().toISOString(),
        };
        await saveWorkspace(state);
        return { state, corruptRaw: null, migrationReport: report, error: null };
      } catch {
        try {
          localStorage.setItem(QUARANTINE_KEY, rawLegacy);
        } catch {
          // ignore
        }
        return {
          state: createFreshWorkspace(),
          corruptRaw: rawLegacy,
          migrationReport: null,
          error: "Legacy workspace data was corrupt and has been quarantined.",
        };
      }
    }
  } catch (err) {
    return {
      state: createFreshWorkspace(),
      corruptRaw: null,
      migrationReport: null,
      error: err instanceof Error ? err.message : "Failed to access local storage.",
    };
  }

  return {
    state: createFreshWorkspace(),
    corruptRaw: null,
    migrationReport: null,
    error: null,
  };
}

export function createFreshWorkspace(): WorkspaceState {
  const profile = DEFAULT_PROFILE();
  const sample = createSampleProject(profile.name);
  return {
    schemaVersion: 3,
    profile,
    settings: DEFAULT_SETTINGS,
    projects: [sample],
    activeProjectId: sample.uid,
    lastSavedAt: null,
  };
}

export async function saveWorkspace(state: WorkspaceState): Promise<{ ok: boolean; error?: string; savedAt?: string }> {
  const savedAt = new Date().toISOString();
  const nextState: WorkspaceState = { ...state, lastSavedAt: savedAt };

  if (isTauriRuntime()) {
    try {
      await tauriInvoke("save_workspace_state", {
        profileJson: JSON.stringify(nextState.profile, null, 2),
        settingsJson: JSON.stringify(nextState.settings, null, 2),
        projectsJson: nextState.projects.map((p) => [p.uid, JSON.stringify(p, null, 2)]),
      });
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : String(err) };
    }
  }

  try {
    localStorage.setItem(V3_STORAGE_KEY, JSON.stringify(nextState));
    return { ok: true, savedAt };
  } catch (err) {
    return {
      ok: false,
      error: err instanceof Error ? err.message : "Storage write failed (quota or privacy restriction).",
    };
  }
}

export async function createPreRestoreBackup(state: WorkspaceState): Promise<void> {
  const json = JSON.stringify(state, null, 2);
  if (isTauriRuntime()) {
    try {
      await tauriInvoke("create_pre_restore_snapshot", { snapshotJson: json });
      return;
    } catch {
      // fallback
    }
  }
  try {
    localStorage.setItem("scriptit.pre_restore_snapshot", json);
  } catch {
    // ignore
  }
}
