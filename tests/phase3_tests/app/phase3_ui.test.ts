import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { WORKSPACE_TABS } from "../../../src/components/CommandPalette";

const ROOT = path.resolve(__dirname, "../../..");
const P3_UI = fs.readFileSync(path.join(ROOT, "src/workspaces/Phase3Workspaces.tsx"), "utf8");

describe("[P3:P3-V-25] Phase 3 UI completeness", () => {
  it("P3-V25-01 registers Blocking & Actions, Motion Library, Path Preview, Scene Review (G7), Impact Viewer", () => {
    expect(WORKSPACE_TABS).toContain("Blocking & Actions");
    expect(WORKSPACE_TABS).toContain("Motion Library");
    expect(WORKSPACE_TABS).toContain("Path Preview");
    expect(WORKSPACE_TABS).toContain("Scene Review (G7)");
    expect(WORKSPACE_TABS).toContain("Impact Viewer");
  });

  it("P3-V25-02 Phase 3 workspaces expose G7 approval, CON-001..007, and INV-001", () => {
    expect(P3_UI).toContain("Approve G7");
    expect(P3_UI).toContain("CON-001..007");
    expect(P3_UI).toContain("INV-001");
  });

  it("P3-V25-03 No embedded 3D viewport in Phase 3 workspaces", () => {
    expect(P3_UI).not.toContain("WebGLRenderingContext");
    expect(P3_UI).not.toContain('from "three"');
  });
});
