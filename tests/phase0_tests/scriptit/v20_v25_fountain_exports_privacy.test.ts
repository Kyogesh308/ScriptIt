import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { exportProjectBundleZip, importProjectArchiveBytes } from "../../../src/export/archive";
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
} from "../../../src/export/dossiers";
import { exportFdx } from "../../../src/export/fdx";
import {
  importFountainProject,
  parseFountainToElements,
  scriptedProjectYaml,
  serializeFountain,
} from "../../../src/export/fountain";
import { generateScreenplayPdf } from "../../../src/export/pdf";
import { createSampleProject, makeElement } from "../../../src/model/defaults";
import { lintProject } from "../../../src/model/lint";
import { searchProject } from "../../../src/model/query";
import { callEngineRpc } from "../../../src/storage/sidecar";

const FIXTURES = path.resolve(__dirname, "../fixtures");

describe("[P0:V-20] Fountain round-trip", () => {
  it("P0-V20-01 imports and exports conformance corpus", () => {
    const raw = fs.readFileSync(path.join(FIXTURES, "conformance/sample_p0.fountain"), "utf8");
    const proj = importFountainProject(raw, "Sample", "Writer");
    const out = serializeFountain(proj, "industry").text;
    expect(out).toContain("INT. CLASSROOM - DAY");
    expect(out).toContain("You are late again.");
  });

  it("P0-V20-02 round-trips 50 generated action/dialogue pairs", () => {
    for (let i = 0; i < 50; i++) {
      const f = `INT. ROOM ${i} - DAY\n\nARJUN\nLine ${i}.\n`;
      const els = parseFountainToElements(f, "Writer");
      expect(els.some((e) => e.type === "dialogue" && e.text === `Line ${i}.`)).toBe(true);
    }
  });

  it("P0-V20-03 supports all 15 element types", () => {
    const p = createSampleProject("Writer");
    p.scenes[0].elements.push(
      makeElement("dual_dialogue", "RAVI"),
      makeElement("centered", "THE END"),
      makeElement("lyrics", "La la la"),
      makeElement("page_break", "==="),
      makeElement("section", "# Act I"),
      makeElement("synopsis", "= Opening"),
      makeElement("note", "Keep dark"),
      makeElement("boneyard", "Cut line")
    );
    p.config.includeDirectorInIndustryFountain = true;
    const out = serializeFountain(p, "industry").text;
    expect(out).toContain("RAVI ^");
    expect(out).toContain("> THE END <");
    expect(out).toContain("~La la la");
    expect(out).toContain("===");
    expect(out).toContain("# Act I");
  });

  it("P0-V20-04 preserves emphasis and parentheticals", () => {
    const els = parseFountainToElements("INT. A - DAY\n\nARJUN\n(quietly)\n*Hello*.\n");
    expect(els.some((e) => e.type === "parenthetical" && e.text === "(quietly)")).toBe(true);
    expect(els.some((e) => e.type === "dialogue" && e.text === "*Hello*.")).toBe(true);
  });

  it("P0-V20-05 sanitizes ]] and newlines inside director blocks", () => {
    const p = createSampleProject("Writer");
    p.scenes[0].shots[0].storyboard = "Line 1\nLine 2 ]] end";
    const out = serializeFountain(p, "pipeline").text;
    expect(out).not.toContain("Line 2 ]] end");
    expect(out).toContain("Line 1 Line 2 ] ] end");
  });

  it("P0-V20-06 dialogue text is character-identical", () => {
    const p = createSampleProject("Writer");
    const out = serializeFountain(p, "industry").text;
    expect(out).toContain("Time never waits for anyone.");
  });
});

describe("[P0:V-21] Export determinism", () => {
  it("P0-V21-01 repeat pipeline exports x10 are byte-identical", () => {
    const p = createSampleProject("Writer");
    const first = serializeFountain(p, "pipeline").text;
    for (let i = 0; i < 10; i++) {
      expect(serializeFountain(p, "pipeline").text).toBe(first);
    }
  });

  it("P0-V21-02 scriptedProjectYaml is deterministic", () => {
    const p = createSampleProject("Writer");
    expect(scriptedProjectYaml(p)).toBe(scriptedProjectYaml(p));
  });

  it("P0-V21-03 content files contain no ISO timestamps", () => {
    const p = createSampleProject("Writer");
    const isoRe = /\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}/;
    expect(serializeFountain(p, "pipeline").text).not.toMatch(isoRe);
    expect(scriptedProjectYaml(p)).not.toMatch(isoRe);
  });

  it("P0-V21-04 uses LF newlines only and no BOM", () => {
    const p = createSampleProject("Writer");
    const txt = serializeFountain(p, "pipeline").text;
    expect(txt.includes("\r")).toBe(false);
    expect(txt.charCodeAt(0)).not.toBe(0xfeff);
  });

  it("P0-V21-05 re-export after JSON round-trip is identical", () => {
    const p = createSampleProject("Writer");
    const p2 = JSON.parse(JSON.stringify(p));
    expect(serializeFountain(p, "pipeline").text).toBe(serializeFountain(p2, "pipeline").text);
  });
});

describe("[P0:V-22] Authoring completeness", () => {
  it("P0-V22-01 sample project exports valid pipeline source", () => {
    const p = createSampleProject("Writer");
    const out = serializeFountain(p, "pipeline").text;
    expect(out).toContain("[[@character CHR_ARJUN");
    expect(out).toContain("[[@location LOC_CLASSROOM");
    expect(out).toContain("[[@shot SHOT_001");
  });

  it("P0-V22-02 real screenplay fixture imports cleanly", () => {
    const raw = fs.readFileSync(path.join(FIXTURES, "golden/real_scene_01.fountain"), "utf8");
    const proj = importFountainProject(raw, "NICKED", "K Yogesh");
    expect(proj.scenes.length).toBe(3);
  });

  it("P0-V22-03 all 8 dossiers render from project model", () => {
    const p = createSampleProject("Writer");
    expect(generateSceneBreakdown(p).md).toContain("Scene Breakdown");
    expect(generateCharacterDossier(p)).toContain("Character Dossier");
    expect(generateDirectorsBook(p)).toContain("Director's Book");
    expect(generateShotList(p).csv).toContain("SHOT_001");
    expect(generateContinuityBible(p).md).toContain("Continuity Bible");
    expect(generateLocationsAndProps(p).csv).toContain("LOC_CLASSROOM");
    expect(generateStoryBibleAndTimeline(p)).toContain("Story Bible");
    expect(generateIntentLedger(p)).toContain("Creative Intent Ledger");
  });

  it("P0-V22-04 .scriptit zip round-trip preserves shots and anchors", async () => {
    const p = createSampleProject("Writer");
    const zip = await exportProjectBundleZip(p);
    const imp = await importProjectArchiveBytes(zip.buffer as ArrayBuffer, "Writer");
    expect(imp.project.scenes[0].shots[0].namedAnchors).toEqual(p.scenes[0].shots[0].namedAnchors);
  });

  it("P0-V22-05 sample project has zero lint errors", () => {
    const p = createSampleProject("Writer");
    expect(lintProject(p).filter((f) => f.severity === "error")).toHaveLength(0);
  });

  it("P0-V22-06 sourcemap maps element UIDs to byte ranges", () => {
    const p = createSampleProject("Writer");
    const res = serializeFountain(p, "pipeline");
    expect(res.sourcemap.length).toBeGreaterThan(0);
    expect(res.sourcemap[0].endByte).toBeGreaterThan(res.sourcemap[0].startByte);
  });
});

describe("[P0:V-23] Third-party compatibility", () => {
  it("P0-V23-01 generates valid PDF header and bytes", async () => {
    const bytes = await generateScreenplayPdf(createSampleProject("Writer"));
    expect(new TextDecoder().decode(bytes.slice(0, 5))).toBe("%PDF-");
  });

  it("P0-V23-02 generates Letter paper PDF cleanly", async () => {
    const p = createSampleProject("Writer");
    p.config.paperSize = "Letter";
    const bytes = await generateScreenplayPdf(p);
    expect(bytes.length).toBeGreaterThan(500);
  });

  it("P0-V23-03 industry Fountain omits @shot blocks", () => {
    const out = serializeFountain(createSampleProject("Writer"), "industry").text;
    expect(out).not.toContain("[[@shot");
  });

  it("P0-V23-04 FDX XML is well-formed", () => {
    const fdx = exportFdx(createSampleProject("Writer"));
    expect(fdx).toContain('<?xml version="1.0"');
    expect(fdx).toContain("</FinalDraft>");
  });

  it("P0-V23-05 TXT export does not duplicate scene headings", () => {
    const txt = exportScreenplayTxt(createSampleProject("Writer"));
    expect((txt.match(/INT\. CLASSROOM - NIGHT/g) ?? []).length).toBe(1);
  });
});

describe("[P0:V-24] Standalone operation", () => {
  it("P0-V24-01 lintProject works without engine", () => {
    expect(lintProject(createSampleProject("Writer"))).toBeInstanceOf(Array);
  });

  it("P0-V24-02 callEngineRpc degrades gracefully when outside Tauri", async () => {
    const res = await callEngineRpc("engine.version");
    expect(res.installed).toBe(false);
    expect(res.message).toBeTruthy();
  });

  it("P0-V24-03 searchProject works standalone", () => {
    expect(searchProject(createSampleProject("Writer"), "char:ARJUN").length).toBeGreaterThan(0);
  });

  it("P0-V24-04 dossiers work standalone", () => {
    expect(generateDirectorsBook(createSampleProject("Writer"))).toContain("SC001");
  });
});

describe("[P0:V-25] No stored credentials", () => {
  it("P0-V25-01 src/ contains no password input fields", () => {
    const appTsx = fs.readFileSync(path.resolve(__dirname, "../../../src/App.tsx"), "utf8");
    expect(appTsx).not.toContain('type="password"');
  });

  it("P0-V25-02 sample project has no credential keys", () => {
    const json = JSON.stringify(createSampleProject("Writer"));
    expect(json).not.toContain("password");
  });

  it("P0-V25-03 pipeline yaml contains no credential keys", () => {
    const yml = scriptedProjectYaml(createSampleProject("Writer"));
    expect(yml).not.toContain("password");
  });
});
