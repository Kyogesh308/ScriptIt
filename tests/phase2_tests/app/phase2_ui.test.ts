import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { WORKSPACE_TABS } from "../../../src/components/CommandPalette";

const ROOT = path.resolve(__dirname, "../../..");
const P2_UI = fs.readFileSync(path.join(ROOT, "src/workspaces/Phase2Workspaces.tsx"), "utf8");

describe("[P2:P2-V-26] Phase 2 UI completeness", () => {
  it("P2-V26-01 registers Voice (G5), Performance (G6), Compare (X-02), Delivery Mapping", () => {
    expect(WORKSPACE_TABS).toContain("Voice (G5)");
    expect(WORKSPACE_TABS).toContain("Performance (G6)");
    expect(WORKSPACE_TABS).toContain("Compare (X-02)");
    expect(WORKSPACE_TABS).toContain("Delivery Mapping");
  });

  it("P2-V26-02 Voice (G5) includes Level C regeneration preview (P-25) and approval", () => {
    expect(P2_UI).toContain("Approve G5");
    expect(P2_UI).toContain("P-25 Preview");
  });

  it("P2-V26-03 Performance (G6) and Delivery Mapping expose LS-001..005 and W-DLV-001", () => {
    expect(P2_UI).toContain("Approve G6");
    expect(P2_UI).toContain("LS-001..005");
    expect(P2_UI).toContain("W-DLV-001");
  });

  it("P2-V26-04 No embedded 3D viewport in Phase 2 workspaces", () => {
    expect(P2_UI).not.toContain("WebGLRenderingContext");
    expect(P2_UI).not.toContain('from "three"');
  });
});
