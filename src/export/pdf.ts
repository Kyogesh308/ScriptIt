import { PDFDocument, StandardFonts, rgb } from "pdf-lib";
import { Project } from "../model/types";

function wrapText(text: string, maxChars: number): string[] {
  const result: string[] = [];
  for (const rawLine of text.split("\n")) {
    if (!rawLine.trim()) {
      result.push("");
      continue;
    }
    const words = rawLine.split(/\s+/);
    let current = "";
    for (const word of words) {
      if ((current + " " + word).trim().length > maxChars) {
        if (current) result.push(current);
        current = word;
      } else {
        current = current ? `${current} ${word}` : word;
      }
    }
    if (current) result.push(current);
  }
  return result;
}

export async function generateScreenplayPdf(project: Project): Promise<Uint8Array> {
  const pdfDoc = await PDFDocument.create();
  const courier = await pdfDoc.embedFont(StandardFonts.Courier);
  const courierBold = await pdfDoc.embedFont(StandardFonts.CourierBold);
  const courierItalic = await pdfDoc.embedFont(StandardFonts.CourierOblique);

  const isA4 = project.config.paperSize === "A4";
  const pageWidth = isA4 ? 595.28 : 612;
  const pageHeight = isA4 ? 841.89 : 792;
  const marginLeft = 108; // 1.5 in
  const marginTop = 72; // 1 in
  const marginBottom = 72; // 1 in
  const lineHeight = 12; // 6 lines per inch
  const fontSize = 12;

  // 1. Title Page
  const titlePage = pdfDoc.addPage([pageWidth, pageHeight]);
  const titleText = (project.title || "UNTITLED").toUpperCase();
  const titleW = courierBold.widthOfTextAtSize(titleText, 16);
  titlePage.drawText(titleText, {
    x: (pageWidth - titleW) / 2,
    y: pageHeight * 0.62,
    size: 16,
    font: courierBold,
    color: rgb(0.1, 0.1, 0.1),
  });

  const creditText = "Written by";
  titlePage.drawText(creditText, {
    x: (pageWidth - courier.widthOfTextAtSize(creditText, 12)) / 2,
    y: pageHeight * 0.54,
    size: 12,
    font: courier,
  });

  const authorText = project.author || "Writer";
  titlePage.drawText(authorText, {
    x: (pageWidth - courier.widthOfTextAtSize(authorText, 12)) / 2,
    y: pageHeight * 0.50,
    size: 12,
    font: courier,
  });

  if (project.titlePage.draft || project.titlePage.date) {
    const draftLine = `${project.titlePage.draft} ${project.titlePage.date}`.trim();
    titlePage.drawText(draftLine, {
      x: marginLeft,
      y: marginBottom + 24,
      size: 10,
      font: courier,
    });
  }
  if (project.titlePage.contact) {
    titlePage.drawText(project.titlePage.contact, {
      x: marginLeft,
      y: marginBottom,
      size: 10,
      font: courier,
    });
  }

  // 2. Script Pages
  let pageNumber = 1;
  let page = pdfDoc.addPage([pageWidth, pageHeight]);
  let y = pageHeight - marginTop;

  const drawWatermark = (targetPage: typeof page) => {
    if (!project.config.watermark.trim()) return;
    targetPage.drawText(project.config.watermark.trim().toUpperCase(), {
      x: pageWidth * 0.25,
      y: pageHeight * 0.5,
      size: 36,
      font: courierBold,
      color: rgb(0.88, 0.88, 0.88),
    });
  };

  const newPage = () => {
    pageNumber += 1;
    page = pdfDoc.addPage([pageWidth, pageHeight]);
    drawWatermark(page);
    y = pageHeight - marginTop;
    const numStr = `${pageNumber}.`;
    page.drawText(numStr, {
      x: pageWidth - 72 - courier.widthOfTextAtSize(numStr, 12),
      y: pageHeight - 40,
      size: 12,
      font: courier,
    });
  };

  drawWatermark(page);

  for (const scene of project.scenes) {
    let lastSpeaker = "";
    for (const el of scene.elements) {
      if (
        el.type === "note" ||
        el.type === "boneyard" ||
        el.type === "shot_marker" ||
        el.type === "section" ||
        el.type === "synopsis"
      ) {
        continue;
      }
      if (el.type === "page_break") {
        newPage();
        continue;
      }

      let x = marginLeft;
      let maxChars = 60;
      let font = courier;
      let text = el.text;

      if (el.type === "scene") {
        font = courierBold;
        const num = project.config.includeSceneNumbersInExport && scene.numberDisplay
          ? `${scene.numberDisplay}  `
          : "";
        text = `${num}${el.text.toUpperCase()}`;
        if (y - lineHeight * 3 < marginBottom) newPage();
      } else if (el.type === "character" || el.type === "dual_dialogue") {
        font = courierBold;
        x = marginLeft + 158;
        text = el.text.toUpperCase();
        lastSpeaker = text;
        if (y - lineHeight * 3 < marginBottom) newPage();
      } else if (el.type === "parenthetical") {
        font = courierItalic;
        x = marginLeft + 110;
        maxChars = 28;
      } else if (el.type === "dialogue") {
        x = marginLeft + 72;
        maxChars = 35;
      } else if (el.type === "transition") {
        font = courierBold;
        text = el.text.toUpperCase();
        x = Math.max(marginLeft, pageWidth - 72 - font.widthOfTextAtSize(text, fontSize));
      } else if (el.type === "centered") {
        x = Math.max(marginLeft, (pageWidth - font.widthOfTextAtSize(text, fontSize)) / 2);
      }

      const wrapped = wrapText(text, maxChars);
      for (let wi = 0; wi < wrapped.length; wi++) {
        if (y < marginBottom) {
          if (el.type === "dialogue" && lastSpeaker) {
            page.drawText("(MORE)", { x: marginLeft + 158, y: marginBottom - lineHeight, size: 12, font: courier });
            newPage();
            page.drawText(`${lastSpeaker} (CONT'D)`, { x: marginLeft + 158, y, size: 12, font: courierBold });
            y -= lineHeight;
          } else {
            newPage();
          }
        }
        page.drawText(wrapped[wi], {
          x,
          y,
          size: fontSize,
          font,
          color: rgb(0.1, 0.1, 0.1),
        });
        y -= lineHeight;
      }

      if (el.type !== "character" && el.type !== "parenthetical") {
        y -= lineHeight;
      }
    }
  }

  return await pdfDoc.save();
}
