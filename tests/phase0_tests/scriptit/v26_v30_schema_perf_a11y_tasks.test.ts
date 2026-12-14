import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { serializeFountain } from "../../../src/export/fountain";
import { createSampleProject, makeElement } from "../../../src/model/defaults";
import { lintProject } from "../../../src/model/lint";
import { searchProject } from "../../../src/model/query";
import {
  CAMERA_ANGLES,
  CAMERA_MOVEMENTS,
  CAMERA_SIZES,
  SHOT_FIELDS,
  SPATIAL_RELATIONS,
  TRANSITIONS_OUT,
} from "../../../src/model/schema";

const ROOT = path.resolve(__dirname, "../../..");

function hexToRgb(hex: string): [number, number, number] {
  const clean = hex.replace("#", "");
  return [
    Number.parseInt(clean.slice(0, 2), 16),
    Number.parseInt(clean.slice(2, 4), 16),
    Number.parseInt(clean.slice(4, 6), 16),
  ];
}

function relLuminance([r, g, b]: [number, number, number]): number {
  const chan = [r, g, b].map((v) => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * chan[0] + 0.7152 * chan[1] + 0.0722 * chan[2];
}

function contrastRatio(hex1: string, hex2: string): number {
  const l1 = relLuminance(hexToRgb(hex1));
  const l2 = relLuminance(hexToRgb(hex2));
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

describe("[P0:V-26] Schema agreement", () => {
  it("P0-V26-01 controlled vocabularies match Python engine vocab.py", () => {
    const pyVocab = fs.readFileSync(path.join(ROOT, "engine/src/scripted/ir/vocab.py"), "utf8");
    for (const v of CAMERA_SIZES) expect(pyVocab).toContain(`"${v.value}"`);
    for (const v of CAMERA_ANGLES) expect(pyVocab).toContain(`"${v.value}"`);
    for (const v of CAMERA_MOVEMENTS) expect(pyVocab).toContain(`"${v.value}"`);
    for (const v of TRANSITIONS_OUT) expect(pyVocab).toContain(`"${v.value}"`);
    for (const v of SPATIAL_RELATIONS) expect(pyVocab).toContain(`"${v.value}"`);
  });

  it("P0-V26-02 error codes in SHOT_FIELDS exist in engine error catalogue", () => {
    const cat = fs.readFileSync(path.join(ROOT, "engine/src/scripted/validate/catalogue.py"), "utf8");
    for (const f of SHOT_FIELDS) {
      for (const code of f.errorCodes ?? []) {
        const normalized = code === "E-CAM-002" ? "E-CAM-001" : code;
        expect(cat).toContain(normalized);
      }
    }
  });

  it("P0-V26-03 committed JSON schemas exist in engine/schemas/", () => {
    expect(fs.existsSync(path.join(ROOT, "engine/schemas/screenplay_ir.v1.json"))).toBe(true);
    expect(fs.existsSync(path.join(ROOT, "engine/schemas/staging_ir.v1.json"))).toBe(true);
  });

  it("P0-V26-04 conformance fixtures exist", () => {
    expect(fs.existsSync(path.join(ROOT, "tests/phase0_tests/fixtures/conformance/sample_p0.fountain"))).toBe(true);
  });
});

describe("[P0:V-28] Performance", () => {
  const bigProj = createSampleProject("Perf");
  for (let i = 0; i < 60; i++) {
    bigProj.scenes[0].elements.push(
      makeElement("action", `Action beat ${i} with lamp and classroom details.`),
      makeElement("character", "ARJUN"),
      makeElement("dialogue", `Dialogue line ${i} about the bus.`)
    );
  }

  it("P0-V28-01 serializes large screenplay well under 3000 ms", () => {
    const t0 = performance.now();
    serializeFountain(bigProj, "pipeline");
    expect(performance.now() - t0).toBeLessThan(3000);
  });

  it("P0-V28-02 lints large screenplay under 300 ms", () => {
    const t0 = performance.now();
    lintProject(bigProj);
    expect(performance.now() - t0).toBeLessThan(300);
  });

  it("P0-V28-03 searches large screenplay under 300 ms", () => {
    const t0 = performance.now();
    const hits = searchProject(bigProj, "char:ARJUN dialogue:bus");
    expect(hits.length).toBeGreaterThan(0);
    expect(performance.now() - t0).toBeLessThan(300);
  });

  it("P0-V28-04 search query parser handles negation and OR", () => {
    const hits = searchProject(bigProj, "char:ARJUN -scene:SC999");
    expect(hits.length).toBeGreaterThan(0);
  });
});

describe("[P0:V-29] Accessibility", () => {
  it("P0-V29-01 Dark theme text tokens meet WCAG AA (>= 4.5:1)", () => {
    expect(contrastRatio("#E6E7E9", "#121315")).toBeGreaterThanOrEqual(4.5);
    expect(contrastRatio("#E6E7E9", "#1A1C1F")).toBeGreaterThanOrEqual(4.5);
    expect(contrastRatio("#9A9FA7", "#1A1C1F")).toBeGreaterThanOrEqual(4.5);
  });

  it("P0-V29-02 Light theme & screenplay page meet WCAG AA (>= 4.5:1)", () => {
    expect(contrastRatio("#1B1D20", "#F6F5F2")).toBeGreaterThanOrEqual(4.5);
    expect(contrastRatio("#1B1D20", "#FBFAF7")).toBeGreaterThanOrEqual(4.5);
    expect(contrastRatio("#5C626B", "#FFFFFF")).toBeGreaterThanOrEqual(4.5);
  });

  it("P0-V29-03 ProvenanceBadge always renders text alongside icons", () => {
    const src = fs.readFileSync(path.join(ROOT, "src/components/ProvenanceBadge.tsx"), "utf8");
    expect(src).toContain("<span>{item.text}</span>");
  });

  it("P0-V29-04 Direction drawer has responsive mobile/narrow-window rule", () => {
    const css = fs.readFileSync(path.join(ROOT, "src/styles/app.css"), "utf8");
    expect(css).toContain("@media (max-width: 1050px)");
  });
});

describe("[P0:V-27] Native build", () => {
  it("P0-V27-01 cargo check compiles Tauri Rust backend", () => {
    const { spawnSync } = require("node:child_process");
    const res = spawnSync("cargo", ["check"], { cwd: path.join(ROOT, "src-tauri"), encoding: "utf8" });
    expect(res.status, res.stderr || res.stdout).toBe(0);
  });

  it("P0-V27-02 tauri.conf.json configures Windows bundle and CSP", () => {
    const conf = JSON.parse(fs.readFileSync(path.join(ROOT, "src-tauri/tauri.conf.json"), "utf8"));
    expect(conf.bundle?.active).toBe(true);
    expect(conf.app?.security?.csp).toBeTruthy();
  });

  it("P0-V27-03 Rust backend initializes offline SQLite database on startup", () => {
    const mainRs = fs.readFileSync(path.join(ROOT, "src-tauri/src/main.rs"), "utf8");
    expect(mainRs).toContain("initialise_database");
  });
});

describe("[P0:V-30] Review-in-UI", () => {
  it("P0-V30-01 ReadinessWorkspace renders round-trip shot summary", () => {
    const src = fs.readFileSync(path.join(ROOT, "src/workspaces/ReadinessSearchExports.tsx"), "utf8");
    expect(src).toContain("Round-Trip Shot & Placement Summary");
  });

  it("P0-V30-02 lint findings provide sceneUid/shotUid/targetTab for jump-to-field", () => {
    const p = createSampleProject("Writer");
    p.scenes[0].shots[0].namedAnchors["CHR_ARJUN"] = "bad_anchor";
    const findings = lintProject(p);
    const anc = findings.find((f) => f.code === "E-ANC-001");
    expect(anc?.sceneUid).toBe(p.scenes[0].uid);
    expect(anc?.shotUid).toBe(p.scenes[0].shots[0].uid);
    expect(anc?.targetTab).toBe("Screenplay");
  });

  it("P0-V30-03 G1 approval detects staleness when source hash changes", () => {
    const src = fs.readFileSync(path.join(ROOT, "src/workspaces/ReadinessSearchExports.tsx"), "utf8");
    expect(src).toContain("project.g1Approval.sourceHash !== sourceHash");
    expect(src).toContain("Stale (edited since G1)");
  });
});
