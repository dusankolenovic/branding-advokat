// Builds the three Word templates. Usage: node templates.js <dopis|podnesak|opsti> out.docx
const fs = require('fs');
const { Packer, Paragraph, Table, TableRow, TableCell, WidthType, AlignmentType, TabStopType, HeadingLevel, LevelFormat } = require('docx');
const { C, W, t, dsp, sans, P, sp, line, signature, document, NB, CB } = require('./word');

const ph = x => t(x);                                    // placeholders stay ink, so typed text is ink
const H1 = x => new Paragraph({ heading: HeadingLevel.HEADING_1, numbering: { reference: 'redni', level: 0 }, children: [dsp(x)] });
const body = x => new Paragraph({ alignment: AlignmentType.JUSTIFIED, children: [ph(x)] });
const label = x => new Paragraph({ style: 'Oznaka', children: [sans(x)] });
const item = (x, inst = 1) => new Paragraph({ numbering: { reference: 'lista', level: 0, instance: inst }, ...sp(40, 0, 300), children: [t(x, { size: 19, color: C.GRAPHITE })] });

const predmetStyle = { id: 'Predmet', name: 'Predmet', basedOn: 'Normal', next: 'Normal', quickFormat: true,
  run: { font: 'Newsreader Display', size: 30, color: C.INK }, paragraph: { spacing: { before: 0, after: 400, line: 252 }, keepNext: true } };

// ---------- Dopis ----------
function dopis() {
  return document({ title: 'Dopis', extraStyles: [predmetStyle], children: [
    P([sans('Naš broj   '), t('[00/2026]', { size: 18, color: C.GRAPHITE }), t('\t'), t('Beograd, [00. decembar 2026.]', { size: 19, color: C.GRAPHITE })],
      { tabStops: [{ type: TabStopType.RIGHT, position: W }], ...sp(0, 360) }),
    P(ph('[Ime i prezime ili naziv firme]'), sp(20, 520, 288)),
    P(ph('[Ulica i broj]'), sp(20, 0, 288)),
    P(ph('[Poštanski broj i mesto]'), sp(0, 0, 288)),
    P(sans('Predmet'), { ...sp(40, 640), keepNext: true }),
    new Paragraph({ style: 'Predmet', children: [dsp('[Kratak opis predmeta dopisa]')] }),
    P(ph('Poštovani,'), sp(160, 0, 312)),
    body('[Prvi pasus: zašto pišete. Jedna jasna rečenica o predmetu i o tome šta tražite ili javljate.]'),
    body('[Drugi pasus: činjenice i obrazloženje. Kratko, bez ponavljanja.]'),
    body('[Treći pasus: šta je sledeći korak i do kada.]'),
    ...signature(),
    P([], sp(0, 480)),
    label('Prilozi'),
    item('[Naziv priloga]', 1),
    item('[Naziv priloga]', 1),
  ] });
}

// ---------- Podnesak ----------
function parties() {
  const cw = [1900, W - 1900];
  const r = (k, lines, last) => new TableRow({ cantSplit: true, children: [
    new TableCell({ width: { size: cw[0], type: WidthType.DXA }, borders: { ...CB, top: line(C.HAIR, 4), bottom: last ? line(C.HAIR, 4) : CB.bottom },
      margins: { top: 120, bottom: 120, left: 0, right: 200 }, children: [P(sans(k), sp(0, 30))] }),
    new TableCell({ width: { size: cw[1], type: WidthType.DXA }, borders: { ...CB, top: line(C.HAIR, 4), bottom: last ? line(C.HAIR, 4) : CB.bottom },
      margins: { top: 120, bottom: 120, left: 0, right: 0 },
      children: lines.map((x, i) => P(typeof x === 'string' ? ph(x) : x, sp(i < lines.length - 1 ? 30 : 0, 0, 276))) }),
  ] });
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cw, borders: NB, rows: [
    r('[Tužilac]', ['[Ime i prezime], [adresa]', '[JMBG ili matični broj]',
      t('koga zastupa Sanja Brkić, advokat iz Beograda, Slavka Miljkovića 81', { size: 19, color: C.GRAPHITE, italics: true })]),
    r('[Tuženi]', ['[Ime i prezime ili naziv], [adresa]', '[JMBG ili matični broj]']),
    r('Radi', ['[npr. naknade štete]']),
    r('Vrednost spora', ['[000.000,00] dinara'], true),
  ] });
}
function closingRow() {
  const cw = [W - 3400, 3400];
  const cell = (w, kids, va) => new TableCell({ width: { size: w, type: WidthType.DXA }, borders: CB, verticalAlign: va,
    margins: { top: 0, bottom: 0, left: 0, right: 0 }, children: kids });
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cw, borders: NB, rows: [new TableRow({ cantSplit: true, children: [
    cell(cw[0], [P(t('U Beogradu, [00. decembar 2026.]', { size: 19, color: C.GRAPHITE }), sp(0))], 'bottom'),
    cell(cw[1], [
      P(t('Punomoćnik [tužioca]', { italics: true }), sp(560, 0)),
      P([], { ...sp(60), border: { bottom: line(C.INK, 4) } }),
      P(dsp('Sanja Brkić', { size: 26 }), sp(20, 140)),
      P(t('Advokat', { italics: true, size: 18, color: C.GRAPHITE }), sp(0)),
    ], 'bottom'),
  ] })], margins: undefined });
}
function twoLists() {
  const cw = [W / 2, W / 2];
  const cell = (w, kids) => new TableCell({ width: { size: w, type: WidthType.DXA }, borders: CB, margins: { top: 0, bottom: 0, left: 0, right: 200 }, children: kids });
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cw, borders: NB, rows: [new TableRow({ cantSplit: true, children: [
    cell(cw[0], [label('Dokazi'), item('[Naziv dokaza]', 2), item('[Naziv dokaza]', 2), item('[Saslušanje stranaka]', 2)]),
    cell(cw[1], [label('Prilozi'), item('[Punomoćje]', 3), item('[Dokazi po spisku]', 3)]),
  ] })] });
}
function podnesak() {
  return document({ title: 'Podnesak', numFmt: LevelFormat.UPPER_ROMAN, numText: '%1.', children: [
    P(dsp('[Osnovnom sudu u Beogradu]', { size: 30 }), sp(60, 160, 252)),
    P([sans('Poslovni broj   '), t('[P. 000/2026]', { size: 19, color: C.GRAPHITE })], sp(360)),
    parties(),
    new Paragraph({ heading: HeadingLevel.TITLE, spacing: { before: 440, after: 100 }, children: [dsp('[Naziv podneska]')] }),
    new Paragraph({ style: 'Podnaslov', children: [t('[npr. tužba radi naknade štete]', { italics: true, color: C.GRAPHITE, size: 22 })] }),
    H1('[Činjenično stanje]'),
    body('[Šta se dogodilo, kada i između koga. Hronološki, kratkim pasusima.]'),
    H1('[Pravni osnov]'),
    body('[Na kojim propisima se zahtev zasniva i zašto.]'),
    H1('[Predlog]'),
    body('[Šta tačno predlažete sudu da odluči. Precizno, kao što će stajati u odluci.]'),
    P([], sp(0, 360)),
    twoLists(),
    P([], sp(0, 200)),
    closingRow(),
  ] });
}

// ---------- Opšti dokument ----------
function opsti() {
  return document({ title: 'Dokument', children: [
    new Paragraph({ heading: HeadingLevel.TITLE, children: [dsp('[Naslov dokumenta]')] }),
    new Paragraph({ style: 'Podnaslov', children: [t('[Podnaslov: predmet, klijent ili datum]', { italics: true, color: C.GRAPHITE, size: 22 })] }),
    H1('[Naslov prvog dela]'),
    body('[Tekst. Za novi deo izaberite stil „Heading 1”, a broj se dodaje sam. Za pododeljak izaberite „Heading 2”.]'),
    body('[Drugi pasus istog dela.]'),
    H1('[Naslov drugog dela]'),
    body('[Tekst drugog dela.]'),
    H1('[Naslov trećeg dela]'),
    body('[Tekst trećeg dela.]'),
    ...signature(),
  ] });
}

const kind = process.argv[2];
const doc = { dopis, podnesak, opsti }[kind]();
Packer.toBuffer(doc).then(b => fs.writeFileSync(process.argv[3], b));
