// Shared Word building blocks for Sanja Brkić brand templates.
const {
  Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle, AlignmentType, LineRuleType,
  TabStopType, Header, Footer, PageNumber, VerticalAlign, LevelFormat, Document,
} = require('docx');

const C = { INK: '1D1B19', GRAPHITE: '6E6964', MUTED: 'ABA69F', HAIR: 'E6E2DC', WINE: '7A2A36' };
const F = { DISP: 'Newsreader Display', TEXT: 'Newsreader Text', SANS: 'Geist' };
const W = 9360;                       // A4 text width with 0.88in sides
const A = LineRuleType.AUTO;
const ADDRESS = 'Slavka Miljkovića 81, Beograd', PHONE = '069/257-4541', EMAIL = 'adv.sanjabrkic@gmail.com';

const none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const NB = { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none };
const CB = { top: none, bottom: none, left: none, right: none };
const line = (c = C.HAIR, sz = 4, space = 0) => ({ style: BorderStyle.SINGLE, size: sz, color: c, space });

const t = (x, o = {}) => new TextRun({ text: x, font: F.TEXT, size: 21, color: C.INK, ...o });
const dsp = (x, o = {}) => new TextRun({ text: x, font: F.DISP, color: C.INK, ...o });
const sans = (x, o = {}) => new TextRun({ text: x, font: F.SANS, size: 14, color: C.GRAPHITE, ...o });
const P = (c, o = {}) => new Paragraph({ children: [].concat(c), ...o });
const sp = (after = 0, before = 0, l = 240) => ({ spacing: { before, after, line: l, lineRule: A } });
// The logo, set as live text: name in ink, full stop in bordeaux.
const logo = (size, track = -4) => [dsp('Sanja Brkić', { size, characterSpacing: track }), dsp('.', { size, color: C.WINE })];

function firstHeader() {
  const hw = [5200, W - 5200];
  return new Header({ children: [
    new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: hw, borders: NB, rows: [new TableRow({ children: [
      new TableCell({ width: { size: hw[0], type: WidthType.DXA }, borders: CB, verticalAlign: VerticalAlign.BOTTOM, margins: { left: 0 }, children: [
        P(logo(40), sp(20)), P(t('Advokat', { italics: true, size: 19, color: C.GRAPHITE }), sp(0)),
      ] }),
      new TableCell({ width: { size: hw[1], type: WidthType.DXA }, borders: CB, verticalAlign: VerticalAlign.BOTTOM, margins: { right: 0 }, children:
        [ADDRESS, PHONE, EMAIL].map((x, i) => P(sans(x), { alignment: AlignmentType.RIGHT, ...sp(i < 2 ? 30 : 0) })) }),
    ] })] }),
    P([], { ...sp(0, 260), border: { bottom: line(C.HAIR, 4) } }),
  ] });
}
const runHeader = (right) => new Header({ children: [
  P([...logo(20, -2), ...(right ? [t('\t'), t(right, { italics: true, size: 17, color: C.MUTED })] : [])],
    { tabStops: [{ type: TabStopType.RIGHT, position: W }], ...sp(0), border: { bottom: line(C.HAIR, 4, 8) } }),
] });
const footer = () => new Footer({ children: [
  P([sans('Sanja Brkić, advokat', { size: 13, color: C.MUTED }), t('\t'),
     new TextRun({ children: [PageNumber.CURRENT], font: F.TEXT, size: 17, color: C.INK }),
     t(' od ', { size: 17, color: C.MUTED }),
     new TextRun({ children: [PageNumber.TOTAL_PAGES], font: F.TEXT, size: 17, color: C.MUTED })],
    { tabStops: [{ type: TabStopType.RIGHT, position: W }] }),
] });

function signature({ closing = 'S poštovanjem,', role = 'Advokat', withLogo = true, indentLeft = 0 } = {}) {
  const ind = indentLeft ? { indent: { left: indentLeft } } : {};
  return [
    ...(closing ? [P(t(closing, { italics: true }), { ...sp(700, 480), ...ind, keepNext: true })] : [P([], { ...sp(700, 480), keepNext: true })]),
    P([], { ...sp(60), border: { bottom: line(C.INK, 4) }, indent: { left: indentLeft, right: W - indentLeft - 3200 }, keepNext: true }),
    P(withLogo ? logo(26, -2) : [dsp('Sanja Brkić', { size: 26 })], { ...sp(20, 140), ...ind, keepNext: true }),
    P(t(role, { italics: true, size: 18, color: C.GRAPHITE }), { ...sp(0), ...ind }),
  ];
}

function styles(extraParagraphStyles = []) {
  return {
    default: {
      document: { run: { font: F.TEXT, size: 21, color: C.INK, kern: 16 }, paragraph: { spacing: { after: 160, line: 312, lineRule: A } } },
      title: { run: { font: F.DISP, size: 52, color: C.INK, characterSpacing: -12 },
        paragraph: { spacing: { before: 600, after: 120, line: 252, lineRule: A }, keepNext: true } },
      heading1: { run: { font: F.DISP, size: 30, bold: false, color: C.INK },
        paragraph: { spacing: { before: 440, after: 160, line: 252, lineRule: A }, keepNext: true, keepLines: true } },
      heading2: { run: { font: F.DISP, size: 24, bold: false, color: C.INK },
        paragraph: { spacing: { before: 280, after: 100, line: 252, lineRule: A }, keepNext: true, keepLines: true } },
    },
    paragraphStyles: [
      { id: 'Podnaslov', name: 'Podnaslov', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: F.TEXT, size: 22, italics: true, color: C.GRAPHITE },
        paragraph: { spacing: { before: 0, after: 520 }, border: { bottom: line(C.HAIR, 4, 18) } } },
      { id: 'Oznaka', name: 'Oznaka', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: F.SANS, size: 14, color: C.GRAPHITE }, paragraph: { spacing: { before: 0, after: 40 }, keepNext: true } },
      ...extraParagraphStyles,
    ],
  };
}

const numbering = (fmt = LevelFormat.DECIMAL, text = '%1.') => ({ config: [
  { reference: 'redni', levels: [
    { level: 0, format: fmt, text, alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 560, hanging: 560 } }, run: { font: F.DISP, color: C.INK } } },
    { level: 1, format: LevelFormat.DECIMAL, text: fmt === LevelFormat.DECIMAL ? '%1.%2.' : '%2.', alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 560, hanging: 560 } }, run: { font: F.DISP, color: C.INK } } },
  ] },
  { reference: 'lista', levels: [
    { level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 360 } }, run: { font: F.TEXT, color: C.GRAPHITE } } },
  ] },
] });

function document({ title, children, runRight, numFmt, numText, extraStyles }) {
  return new Document({
    creator: 'Sanja Brkić, advokat', title,
    numbering: numbering(numFmt, numText),
    styles: styles(extraStyles),
    sections: [{
      properties: { titlePage: true, page: { size: { width: 11906, height: 16838 },
        margin: { top: 1500, bottom: 1250, left: 1273, right: 1273, header: 620, footer: 600 } } },
      headers: { first: firstHeader(), default: runHeader(runRight) },
      footers: { first: footer(), default: footer() },
      children,
    }],
  });
}

module.exports = { C, F, W, A, t, dsp, sans, P, sp, line, logo, signature, document, NB, CB, ADDRESS };
