"""Business card, 85 x 55 mm + 3 mm bleed. Page 1 front, page 2 back. All text as outlines."""
import cairocffi as cairo, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from typeset import *
import logo as L

MM = 72 / 25.4
TW, TH, BLEED = 85, 55, 3
PW, PH = (TW + 2 * BLEED) * MM, (TH + 2 * BLEED) * MM
M = 7 * MM                                   # safe margin inside trim

def front(c, ox, oy):
    # logo top-left, name size so the name is ~44 mm wide
    nx0, _, nx1, _ = glyph_bounds(L.NAME, 'display', 100)
    size = 100 * (44 * MM) / (nx1 - nx0)
    ops, (x0, top, x1, bot) = L.layout(size)
    L.paint(c, size, ox + M - x0, oy + M - top)
    # contacts bottom-left, sans, three lines, last baseline on the bottom margin
    fs = 6.2
    lines = ['Slavka Miljkovića 81, Beograd', '069/257-4541', 'adv.sanjabrkic@gmail.com']
    lead = fs * 1.55
    base = oy + TH * MM - M
    for i, s in enumerate(reversed(lines)):
        draw(c, s, 'sans', fs, ox + M, base - i * lead, GRAPHITE, 0.01)

def back(c, ox, oy):
    # one bordeaux full stop, the logo's own glyph, centred optically
    gx0, gy0, gx1, gy1 = glyph_bounds('.', 'display', 1000)
    k = (3.2 * MM) / (gx1 - gx0); fs = 1000 * k
    cx, cy = ox + TW * MM / 2, oy + TH * MM / 2
    draw(c, '.', 'display', fs, cx - (gx0 + gx1) / 2 * k, cy + (gy0 + gy1) / 2 * k, WINE)

def make_pdf(path):
    s = cairo.PDFSurface(path, PW, PH); c = cairo.Context(s)
    for fn in (front, back):
        c.set_source_rgb(1, 1, 1); c.rectangle(0, 0, PW, PH); c.fill()
        fn(c, BLEED * MM, BLEED * MM); c.show_page()
    s.finish()

def make_preview(path):
    # two cards side by side on a soft table colour, with a light shadow, for the brand book
    sc = 14; cw, ch = TW * MM * sc / 2.8346 * 2.8346 / MM * 1, TH
    W_, H_ = int((TW * 2 + 30) * sc), int((TH + 30) * sc)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W_, H_); c = cairo.Context(s)
    c.set_source_rgb(*rgb('EFECE7')); c.paint()
    for i, fn in enumerate((front, back)):
        x, y = (10 + i * (TW + 10)) * sc, 15 * sc
        c.save(); c.translate(x, y); c.scale(sc / MM, sc / MM)
        for d, a in ((2.2, 0.05), (1.2, 0.06), (0.5, 0.08)):
            c.set_source_rgba(0.2, 0.15, 0.1, a); c.rectangle(0, d * MM * 0.6, TW * MM, TH * MM); c.fill()
        c.set_source_rgb(1, 1, 1); c.rectangle(0, 0, TW * MM, TH * MM); c.fill()
        c.rectangle(0, 0, TW * MM, TH * MM); c.clip()
        fn(c, 0, 0); c.restore()
    s.write_to_png(path)

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    make_pdf(f'{out}/Vizitka - za stampu.pdf')
    make_preview(f'{out}/Vizitka - pregled.png')
    print('ok')
