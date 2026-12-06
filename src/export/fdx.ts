import { ElementType, Project } from "../model/types";

const FDX_TYPES: Partial<Record<ElementType, string>> = {
  scene: "Scene Heading",
  action: "Action",
  character: "Character",
  dialogue: "Dialogue",
  parenthetical: "Parenthetical",
  transition: "Transition",
  dual_dialogue: "Character",
  centered: "Action",
  lyrics: "Lyrics",
};

function escapeXml(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

export function exportFdx(project: Project): string {
  const paragraphs: string[] = [];
  for (const scene of project.scenes) {
    for (const el of scene.elements) {
      if (
        el.type === "note" ||
        el.type === "boneyard" ||
        el.type === "shot_marker" ||
        el.type === "section" ||
        el.type === "synopsis" ||
        el.type === "page_break"
      ) {
        continue;
      }
      const fdxType = FDX_TYPES[el.type] ?? "Action";
      const text =
        el.type === "scene" || el.type === "character" || el.type === "transition"
          ? el.text.toUpperCase()
          : el.text;
      paragraphs.push(
        `    <Paragraph Type="${fdxType}">\n      <Text>${escapeXml(text)}</Text>\n    </Paragraph>`
      );
    }
  }

  return [
    `<?xml version="1.0" encoding="UTF-8" standalone="no" ?>`,
    `<FinalDraft DocumentType="Script" Template="No" Version="5">`,
    `  <Content>`,
    ...paragraphs,
    `  </Content>`,
    `  <TitlePage>`,
    `    <Content>`,
    `      <Paragraph Alignment="Center"><Text>${escapeXml(project.title || "Untitled")}</Text></Paragraph>`,
    `      <Paragraph Alignment="Center"><Text>Written by ${escapeXml(project.author || "Writer")}</Text></Paragraph>`,
    `    </Content>`,
    `  </TitlePage>`,
    `</FinalDraft>`,
    "",
  ].join("\n");
}
