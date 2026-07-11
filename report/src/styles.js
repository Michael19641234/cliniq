const {
  Paragraph,
  TextRun,
  HeadingLevel,
  AlignmentType,
  ImageRun,
  Table,
  TableRow,
  TableCell,
  WidthType,
  ShadingType,
  PageBreak,
} = require("docx");
const fs = require("fs");
const path = require("path");

const FONT = "Times New Roman";
const BODY_SIZE = 24; // 12pt
const DIAGRAMS_DIR = path.join(__dirname, "..", "diagrams");

// ---------------------------------------------------------------------------
// Typography helpers
// ---------------------------------------------------------------------------

// Converts straight quotes/apostrophes to their typographic (curly)
// equivalents so programmatically-generated text reads as properly
// typeset prose rather than plain-ASCII output.
function sq(text) {
  if (!text) return text;
  let t = text;
  t = t.replace(/(^|[\s([{—-])"/g, "$1“");
  t = t.replace(/"/g, "”");
  t = t.replace(/(^|[\s([{—-])'/g, "$1‘");
  t = t.replace(/'/g, "’");
  return t;
}

// ---------------------------------------------------------------------------
// Text building blocks
// ---------------------------------------------------------------------------

function body(text, opts = {}) {
  return new Paragraph({
    alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { after: 200, line: 360, ...opts.spacing },
    indent: opts.indent,
    children: [
      new TextRun({ text: sq(text), font: FONT, size: BODY_SIZE, italics: opts.italics, bold: opts.bold }),
    ],
  });
}

// A paragraph made of multiple runs with different formatting, e.g.
// bodyRuns([{text: "bold bit", bold: true}, {text: "normal bit"}])
function bodyRuns(parts, opts = {}) {
  return new Paragraph({
    alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { after: 200, line: 360, ...opts.spacing },
    children: parts.map(
      (p) =>
        new TextRun({
          text: sq(p.text),
          font: FONT,
          size: BODY_SIZE,
          bold: p.bold,
          italics: p.italics,
        })
    ),
  });
}

function h1(text, opts = {}) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    pageBreakBefore: opts.pageBreakBefore !== false,
    spacing: { before: 200, after: 300 },
    children: [new TextRun({ text: sq(text), font: FONT, bold: true, size: 34 })],
  });
}

function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 300, after: 200 },
    children: [new TextRun({ text: sq(text), font: FONT, bold: true, size: 28 })],
  });
}

function h3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    spacing: { before: 220, after: 160 },
    children: [new TextRun({ text: sq(text), font: FONT, bold: true, size: 25 })],
  });
}

function bullet(text, level = 0) {
  return new Paragraph({
    bullet: { level },
    spacing: { after: 120, line: 360 },
    indent: { left: 460 + level * 360 },
    children: [new TextRun({ text: sq(text), font: FONT, size: BODY_SIZE })],
  });
}

function numbered(text, refNum) {
  return new Paragraph({
    numbering: { reference: refNum, level: 0 },
    spacing: { after: 120, line: 360 },
    children: [new TextRun({ text: sq(text), font: FONT, size: BODY_SIZE })],
  });
}

function pageBreak() {
  return new Paragraph({ children: [new PageBreak()] });
}

function caption(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 300 },
    children: [new TextRun({ text: sq(text), font: FONT, size: 22, bold: true })],
  });
}

// Short, monospaced illustrative code excerpt -- not smart-quoted, since
// code should be reproduced verbatim.
function code(lines) {
  const text = Array.isArray(lines) ? lines.join("\n") : lines;
  return text.split("\n").map(
    (line, i) =>
      new Paragraph({
        shading: { type: ShadingType.CLEAR, fill: "F1F5F9" },
        spacing: { after: 0, line: 264 },
        indent: { left: 200 },
        children: [new TextRun({ text: line || " ", font: "Courier New", size: 19 })],
      })
  );
}

// Embeds a PNG from the diagrams/ folder; widthPx/heightPx set the on-page
// display size (docx handles the EMU conversion internally).
function imageParagraph(filename, widthPx, heightPx) {
  const filePath = path.join(DIAGRAMS_DIR, filename);
  const data = fs.readFileSync(filePath);
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 200, after: 80 },
    children: [
      new ImageRun({
        data,
        transformation: { width: widthPx, height: heightPx },
        type: "png",
      }),
    ],
  });
}

function simpleTable(headerRow, rows, colWidths) {
  const totalWidth = colWidths.reduce((a, b) => a + b, 0);
  const mkCell = (text, width, bold, shade) =>
    new TableCell({
      width: { size: width, type: WidthType.DXA },
      shading: shade ? { type: ShadingType.CLEAR, fill: shade } : undefined,
      margins: { top: 80, bottom: 80, left: 100, right: 100 },
      children: [
        new Paragraph({
          children: [new TextRun({ text: sq(String(text)), font: FONT, size: 21, bold })],
        }),
      ],
    });

  const buildRow = (cells, isHeader) =>
    new TableRow({
      children: cells.map((c, i) => mkCell(c, colWidths[i], isHeader, isHeader ? "DBEAFE" : undefined)),
    });

  return new Table({
    width: { size: totalWidth, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: [buildRow(headerRow, true), ...rows.map((r) => buildRow(r, false))],
  });
}

module.exports = {
  FONT,
  BODY_SIZE,
  sq,
  body,
  bodyRuns,
  h1,
  h2,
  h3,
  bullet,
  numbered,
  pageBreak,
  caption,
  code,
  imageParagraph,
  simpleTable,
  AlignmentType,
  Paragraph,
  TextRun,
  HeadingLevel,
};
