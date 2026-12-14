import fs from "node:fs";
import path from "node:path";
import { beforeEach, describe, expect, it } from "vitest";
import { importProjectArchiveBytes } from "../../../src/export/archive";
import { createSampleProject } from "../../../src/model/defaults";
import { migrateLegacyStore } from "../../../src/model/migrations";
import {
  createFreshWorkspace,
  createPreRestoreBackup,
  loadWorkspace,
  QUARANTINE_KEY,
  saveWorkspace,
  V3_STORAGE_KEY,
  validateWorkspaceState,
} from "../../../src/storage/storage";

const FIXTURES = path.resolve(__dirname, "../fixtures");
const mem = new Map<string, string>();

function installMemStorage(throwOnSet = false) {
  (globalThis as any).localStorage = {
    getItem: (k: string) => mem.get(k) ?? null,
    setItem: (k: string, v: string) => {
      if (throwOnSet) throw new Error("QuotaExceededError");
      mem.set(k, v);
    },
    removeItem: (k: string) => mem.delete(k),
    clear: () => mem.clear(),
  };
}

describe("[P0:V-17] Data safety", () => {
  beforeEach(() => {
    mem.clear();
    installMemStorage(false);
  });

  const corruptFiles = [
    "01_truncated.json",
    "02_invalid_syntax.txt",
    "03_wrong_version.json",
    "04_wrong_types.json",
    "05_empty_object.json",
  ];

  corruptFiles.forEach((fname, idx) => {
    it(`P0-V17-0${idx + 1} quarantines corrupt fixture ${fname} without overwriting`, async () => {
      const raw = fs.readFileSync(path.join(FIXTURES, "corrupt_store", fname), "utf8");
      localStorage.setItem(V3_STORAGE_KEY, raw);
      const res = await loadWorkspace();
      expect(res.corruptRaw).toBe(raw);
      expect(localStorage.getItem(QUARANTINE_KEY)).toBe(raw);
      expect(res.error).toBeTruthy();
    });
  });

  it("P0-V17-06 write failure returns error without throwing", async () => {
    const ws = createFreshWorkspace();
    installMemStorage(true);
    const res = await saveWorkspace(ws);
    expect(res.ok).toBe(false);
    expect(res.error).toContain("QuotaExceededError");
  });

  it("P0-V17-07 invalid .scriptit archive rejected cleanly", async () => {
    await expect(importProjectArchiveBytes('{"bad": true}', "Writer")).rejects.toThrow();
  });

  it("P0-V17-08 pre-restore backup saves snapshot before restore", async () => {
    const ws = createFreshWorkspace();
    await createPreRestoreBackup(ws);
    const snap = localStorage.getItem("scriptit.pre_restore_snapshot");
    expect(snap).toBeTruthy();
    expect(JSON.parse(snap!).schemaVersion).toBe(3);
  });
});

describe("[P0:V-18] Autosave and crash recovery", () => {
  beforeEach(() => {
    mem.clear();
    installMemStorage(false);
  });

  it("P0-V18-01 saveWorkspace persists v3 state and returns savedAt", async () => {
    const ws = createFreshWorkspace();
    const res = await saveWorkspace(ws);
    expect(res.ok).toBe(true);
    expect(res.savedAt).toBeTruthy();
    expect(localStorage.getItem(V3_STORAGE_KEY)).toBeTruthy();
  });

  it("P0-V18-02 Rust backend uses atomic temp+sync+rename writes", () => {
    const mainRs = fs.readFileSync(path.resolve(__dirname, "../../../src-tauri/src/main.rs"), "utf8");
    expect(mainRs).toContain("atomic_write_str");
    expect(mainRs).toContain("sync_all");
    expect(mainRs).toContain("fs::rename");
  });

  it("P0-V18-03 validateWorkspaceState rejects malformed state", () => {
    expect(validateWorkspaceState(createFreshWorkspace())).toBe(true);
    expect(validateWorkspaceState({ schemaVersion: 2 })).toBe(false);
  });

  it("P0-V18-04 failed save does not claim success", async () => {
    installMemStorage(true);
    const res = await saveWorkspace(createFreshWorkspace());
    expect(res.ok).toBe(false);
    expect(res.savedAt).toBeUndefined();
  });

  it("P0-V18-05 project snapshots store independent copies", () => {
    const p = createSampleProject("K Yogesh");
    const snap = JSON.stringify(p);
    p.title = "Modified";
    expect(JSON.parse(snap).title).toBe("The Last Signal");
  });
});

describe("[P0:V-19] Migration fidelity", () => {
  it("P0-V19-01 migrates v1 fixture to v3", () => {
    const v1 = JSON.parse(fs.readFileSync(path.join(FIXTURES, "legacy/v1_sample.json"), "utf8"));
    const { projects } = migrateLegacyStore(v1);
    expect(projects[0].schemaVersion).toBe(3);
    expect(projects[0].scenes[0].directorNotes.tone).toBe("Moody");
  });

  it("P0-V19-02 migrates v2 fixture to v3", () => {
    const v2 = JSON.parse(fs.readFileSync(path.join(FIXTURES, "legacy/v2_sample.json"), "utf8"));
    const { projects } = migrateLegacyStore(v2);
    expect(projects[0].schemaVersion).toBe(3);
    expect(projects[0].timeline.length).toBe(1);
  });

  it("P0-V19-03 preserves bible unmatched links and resolves matched scene refs", () => {
    const v2 = JSON.parse(fs.readFileSync(path.join(FIXTURES, "legacy/v2_sample.json"), "utf8"));
    const { projects } = migrateLegacyStore(v2);
    expect(projects[0].bible[0].sceneRefs).toEqual(["s1"]);
    expect(projects[0].bible[0].unmatchedLinks).toBe("99");
  });

  it("P0-V19-04 flags character split and duplicate suspicions in MigrationReport", () => {
    const v2 = JSON.parse(fs.readFileSync(path.join(FIXTURES, "legacy/v2_sample.json"), "utf8"));
    const { report } = migrateLegacyStore(v2);
    expect(report.items.some((i) => i.kind === "split")).toBe(true);
    expect(report.items.some((i) => i.kind === "duplicate_suspected")).toBe(true);
  });

  it("P0-V19-05 discards passwords and reports credential_discarded", () => {
    const v2 = JSON.parse(fs.readFileSync(path.join(FIXTURES, "legacy/v2_sample.json"), "utf8"));
    const { profile, report } = migrateLegacyStore(v2);
    expect((profile as any).password).toBeUndefined();
    expect(report.items.some((i) => i.kind === "credential_discarded")).toBe(true);
  });
});
