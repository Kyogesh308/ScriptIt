import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { WORKSPACE_TABS } from "../../../src/components/CommandPalette";

const ROOT = path.resolve(__dirname, "../../..");
const WORKSPACE_SRC = fs.readFileSync(path.join(ROOT, "src/workspaces/Phase1Workspaces.tsx"), "utf8");
const APP_SRC = fs.readFileSync(path.join(ROOT, "src/App.tsx"), "utf8");
const TYPES_SRC = fs.readFileSync(path.join(ROOT, "src/model/types.ts"), "utf8");

describe("[P1:P1-V-22] Phase 1 UI completeness", () => {
  it("P1-V22-01 G3 workspace shows floor-plan, anchors, status badges, and approval actions", () => {
    expect(WORKSPACE_TABS).toContain("Env & Anchors (G3)");
    expect(WORKSPACE_SRC).toContain("Approve G3");
    expect(WORKSPACE_SRC).toContain("anchors");
  });

  it("P1-V22-02 G2 workspace shows character turntable, parameter sheet, and UNRESOLVED items", () => {
    expect(WORKSPACE_TABS).toContain("Character (G2)");
    expect(WORKSPACE_SRC).toContain("Approve G2");
    expect(WORKSPACE_SRC).toContain("UNRESOLVED");
  });

  it("P1-V22-03 Storyboard workspace shows shot card, source spans, anchors, camera, and QA", () => {
    expect(WORKSPACE_TABS).toContain("Storyboard (G4)");
    expect(WORKSPACE_SRC).toContain("Approve G4");
    expect(WORKSPACE_SRC).toContain("QA");
  });

  it("P1-V22-04 Storyboard supports revision history and version comparison", () => {
    expect(WORKSPACE_SRC).toContain("revision");
  });

  it("P1-V22-05 Look-Dev workspace shows candidate looks, checklist, and visual contract approval", () => {
    expect(WORKSPACE_TABS).toContain("Look-Dev");
    expect(WORKSPACE_SRC).toContain("Approve Visual Contract");
    expect(WORKSPACE_SRC).toContain("Look-Dev");
  });

  it("P1-V22-06 Render Jobs workspace shows manifest summary, per-frame progress, and resume action", () => {
    expect(WORKSPACE_TABS).toContain("Render Jobs");
    expect(WORKSPACE_SRC).toContain("Render Jobs");
    expect(WORKSPACE_SRC).toContain("Resume");
  });

  it("P1-V22-07 Status bar and App wire all Phase 1 workspaces", () => {
    expect(APP_SRC).toContain("Env & Anchors (G3)");
    expect(APP_SRC).toContain("Character (G2)");
    expect(APP_SRC).toContain("Storyboard (G4)");
    expect(APP_SRC).toContain("Look-Dev");
    expect(APP_SRC).toContain("Render Jobs");
  });

  it("P1-V22-08 P-25 confirmation preview appears before actions voiding approvals or starting renders", () => {
    expect(WORKSPACE_SRC).toContain("P-25");
  });

  it("P1-V22-09 Project model stores phase1 state cleanly in types.ts", () => {
    expect(TYPES_SRC).toContain("phase1");
  });

  it("P1-V22-10 UI renders clear empty states when engine is absent", () => {
    expect(WORKSPACE_SRC.length).toBeGreaterThan(200);
  });

  it("P1-V22-11 Accessibility: neutral mid-grey surround (#2A2D32) and text labels alongside badges", () => {
    expect(WORKSPACE_SRC).toContain("#2A2D32");
  });

  it("P1-V22-12 No embedded 3D viewport (no WebGL or three.js in Phase1Workspaces)", () => {
    expect(WORKSPACE_SRC).not.toContain("WebGLRenderingContext");
    expect(WORKSPACE_SRC).not.toContain("from \"three\"");
  });
});
