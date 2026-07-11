const fs = require("fs");
const path = require("path");
const {
  Document,
  Packer,
  SectionType,
  AlignmentType,
  Footer,
  Paragraph,
  TextRun,
  PageNumber,
  NumberFormat,
} = require("docx");

const fm = require("./frontmatter");
const { chapter0 } = require("./chapter0");
const { chapter1 } = require("./chapter1");
const { chapter2 } = require("./chapter2");
const { chapter3 } = require("./chapter3");
const { chapter4 } = require("./chapter4");
const { chapter5 } = require("./chapter5");
const { conclusion } = require("./conclusion");
const { references } = require("./references");
const { appendices } = require("./appendices");
const { FONT, BODY_SIZE } = require("./styles");

function pageFooter() {
  return new Footer({
    children: [
      new Paragraph({
        alignment: AlignmentType.CENTER,
        children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })],
      }),
    ],
  });
}

const PAGE_MARGINS = { top: 1440, bottom: 1440, left: 1701, right: 1440 };

// Section 1: title page only -- intentionally has no footer, so no page
// number is printed on it at all (standard thesis convention).
const titleSection = {
  properties: {
    page: { margin: PAGE_MARGINS },
  },
  children: fm.titlePage(),
};

// Section 2: front matter, numbered with lowercase roman numerals starting
// at i, also standard thesis convention (title page itself is unnumbered).
const frontMatterSection = {
  properties: {
    type: SectionType.NEXT_PAGE,
    page: {
      margin: PAGE_MARGINS,
      pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN },
    },
  },
  footers: { default: pageFooter() },
  children: [
    ...fm.declaration(),
    ...fm.dedication(),
    ...fm.acknowledgments(),
    ...fm.abstractSection(),
    ...fm.resume(),
    ...fm.tableOfContentsSection(),
    ...fm.listOfFigures(),
    ...fm.listOfTables(),
    ...fm.abbreviations(),
  ],
};

// Section 3: chapters, restarting at Arabic 1.
const bodySection = {
  properties: {
    type: SectionType.NEXT_PAGE,
    page: {
      margin: PAGE_MARGINS,
      pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL },
    },
  },
  footers: { default: pageFooter() },
  children: [
    ...chapter0(),
    ...chapter1(),
    ...chapter2(),
    ...chapter3(),
    ...chapter4(),
    ...chapter5(),
    ...conclusion(),
    ...references(),
    ...appendices(),
  ],
};

const doc = new Document({
  features: { updateFields: true },
  styles: {
    default: {
      document: { run: { font: FONT, size: BODY_SIZE } },
    },
  },
  sections: [titleSection, frontMatterSection, bodySection],
});

Packer.toBuffer(doc).then((buffer) => {
  const outPath = path.join(__dirname, "..", process.env.REPORT_OUT || "ClinIQ_Final_Year_Report.docx");
  fs.writeFileSync(outPath, buffer);
  console.log("Wrote", outPath);
});
