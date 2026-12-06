import { beforeEach, describe, expect, it } from "vitest";
import { exportProjectBundleZip, importProjectArchiveBytes } from "../export/archive";
import { exportScreenplayTxt } from "../export/dossiers";
import { exportFdx } from "../export/fdx";
import { parseFountainToElements, serializeFountain } from "../export/fountain";
import { generateScreenplayPdf } from "../export/pdf";
import { createSampleProject } from "../model/defaults";
import { lintProject } from "../model/lint";
import { migrateLegacyStore } from "../model/migrations";
import { searchProject } from "../model/query";
import { loadWorkspace, QUARANTINE_KEY, V3_STORAGE_KEY } from "../storage/storage";

const memStorage = new Map<string, string>();
(globalThis as any).localStorage = {
  getItem: (k: string) => memStorage.get(k) ?? null,
  setItem: (k: string, v: string) => {
    memStorage.set(k, v);
  },
  removeItem: (k: string) => {
    memStorage.delete(k);
  },
  clear: () => {
    memStorage.clear();
  },
};

describe("ScriptIt Core & Safety", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("quarantines corrupt v3 JSON instead of overwriting it (T-01)", async () => {
    localStorage.setItem(V3_STORAGE_KEY, "{broken json!!!");
    const res = await loadWorkspace();
    expect(res.corruptRaw).toBe("{broken json!!!");
    expect(localStorage.getItem(QUARANTINE_KEY)).toBe("{broken json!!!");
    expect(res.error).toBeTruthy();
  });

  it("migrates legacy v2 store, discards passwords, and flags suspected character duplicates (T-02, T-05)", () => {
    const legacy = {
      version: 2,
      profiles: [{ id: "p1", name: "Konda", email: "k@example.com", password: "secret" }],
      projects: [
        {
          id: "proj1",
          profileId: "p1",
          title: "Legacy Script",
          scenes: [
            {
              id: "s1",
              title: "INT. ROOM - DAY",
              blocks: [{ id: "b1", type: "scene", text: "INT. ROOM - DAY" }],
              notes: { tone: "Tense" },
            },
          ],
          characters: [
            {
              id: "c1",
              name: "Arjun",
              speech: "Clipped",
              notes: "Clipped\nExtra note",
            },
          ],
          bible: [{ id: "bib1", category: "Plot", title: "Rule", body: "No phones", sceneLinks: "1, 99" }],
          timeline: [],
        },
      ],
    };

    const { profile, projects, report } = migrateLegacyStore(legacy);
    expect((profile as any).password).toBeUndefined();
    expect(projects).toHaveLength(1);
    expect(projects[0].schemaVersion).toBe(3);
    expect(projects[0].scenes[0].directorNotes.tone).toBe("Tense");
    expect(projects[0].bible[0].sceneRefs).toEqual(["s1"]);
    expect(projects[0].bible[0].unmatchedLinks).toBe("99");
    expect(report.items.some((i) => i.kind === "credential_discarded")).toBe(true);
    expect(report.items.some((i) => i.kind === "duplicate_suspected")).toBe(true);
    expect(report.items.some((i) => i.kind === "unmatched_link")).toBe(true);
  });

  it("produces deterministic Fountain output and lossless element round-trip (NFR-03, NFR-04)", () => {
    const sample = createSampleProject("Director");
    const run1 = serializeFountain(sample, "pipeline");
    const run2 = serializeFountain(sample, "pipeline");
    expect(run1.text).toBe(run2.text);
    expect(run1.text).toContain("[[@shot SHOT_002");

    const industry = serializeFountain(sample, "industry");
    expect(industry.text).not.toContain("[[@shot");

    const parsed = parseFountainToElements(industry.text, "Director");
    expect(parsed.some((e) => e.type === "scene" && e.text.includes("CLASSROOM"))).toBe(true);
    expect(parsed.some((e) => e.type === "character" && e.text === "ARJUN")).toBe(true);
    expect(parsed.some((e) => e.type === "dialogue" && e.text === "Time never waits for anyone.")).toBe(true);
  });

  it("exports TXT without duplicate headings (F-09), valid PDF, valid FDX, and round-trips .scriptit zip (T-04)", async () => {
    const sample = createSampleProject("Director");
    const txt = exportScreenplayTxt(sample);
    const matches = txt.match(/INT\. CLASSROOM - NIGHT/g) ?? [];
    expect(matches.length).toBe(1);

    const pdfBytes = await generateScreenplayPdf(sample);
    const pdfHeader = new TextDecoder().decode(pdfBytes.slice(0, 5));
    expect(pdfHeader).toBe("%PDF-");

    const fdx = exportFdx(sample);
    expect(fdx).toContain("<FinalDraft");
    expect(fdx).toContain("Time never waits for anyone.");

    const zipBytes = await exportProjectBundleZip(sample);
    const imported = await importProjectArchiveBytes(zipBytes.buffer as ArrayBuffer, "Director");
    expect(imported.project.title).toBe(sample.title);
    expect(imported.project.uid).not.toBe(sample.uid);
    expect(imported.project.scenes.length).toBe(sample.scenes.length);
  });

  it("lints undeclared anchors (E-ANC-001) and executes field-qualified queries (T-33)", () => {
    const sample = createSampleProject("Director");
    expect(lintProject(sample).filter((f) => f.severity === "error")).toHaveLength(0);

    sample.scenes[0].shots[0].namedAnchors["CHR_ARJUN"] = "nonexistent_anchor";
    const errs = lintProject(sample);
    expect(errs.some((f) => f.code === "E-ANC-001")).toBe(true);

    const hits1 = searchProject(sample, "char:ARJUN loc:CLASSROOM");
    expect(hits1.length).toBeGreaterThan(0);

    const hits2 = searchProject(sample, "angle:low");
    expect(hits2.some((h) => h.fieldLabel === "SHOT_002")).toBe(true);
  });
});
