"""Logo kit: 'Sanja Brkić.' with a bordeaux full stop. Exports SVG, PDF, PNG (text as outlines)."""
import cairocffi as cairo, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from typeset import *

NAME = 'Sanja Brkić.'
DOT = len(NAME) - 1                  # index of the full stop glyph (no ligatures across it)
TRACK = -0.01                        # display tracking, em
SUB_RATIO, SUB_GAP = 0.34, 0.60      # 'Advokat' size and baseline drop, as share of name size

def layout(size, with_sub=True):
    """Return drawing ops and ink box for a lockup at a given name size, origin = name baseline at x=0."""
    nx0, ny0, nx1, ny1 = glyph_bounds(NAME, 'display', size)
    ops = [('name', -nx0, 0)]                        # optical left: ink of S starts at x=0
    box = [0, -ny1, nx1 - nx0, -ny0]                 # x0, top, x1, bottom (y down)
    if with_sub:
        ss = size * SUB_RATIO
        sx0, sy0, sx1, sy1 = glyph_bounds('Advokat', 'text-italic', ss)
        sb = size * SUB_GAP
        ops.append(('sub', -sx0 + size * 0.012, sb))   # italic A sits a hair right, optically
        box[2] = max(box[2], sx1 - sx0); box[3] = max(box[3], sb - sy0)
    return ops, box

def paint(ctx, size, ox, oy, ink=INK, dot=WINE, sub=GRAPHITE, with_sub=True):
    ops, box = layout(size, with_sub)
    for kind, dx, dy in ops:
        if kind == 'name':
            draw(ctx, NAME, 'display', size, ox + dx, oy + dy, ink, TRACK, colors={DOT: dot})
        else:
            draw(ctx, 'Advokat', 'text-italic', size * SUB_RATIO, ox + dx, oy + dy, sub)
    return box

def export(base, size=200, pad=None, **kw):
    ops, (x0, top, x1, bot) = layout(size, kw.get('with_sub', True))
    pad = pad if pad is not None else size * 0.18
    W, H = (x1 - x0) + 2 * pad, (bot - top) + 2 * pad
    ox, oy = pad - x0, pad - top
    for ext in ('svg', 'pdf', 'png'):
        if ext == 'svg': surf = cairo.SVGSurface(f'{base}.svg', W, H)
        elif ext == 'pdf': surf = cairo.PDFSurface(f'{base}.pdf', W, H)
        else:
            sc = 2400 / W
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(H * sc))
        c = cairo.Context(surf)
        if ext == 'png': c.scale(sc, sc)
        bg = kw.pop('_bg', None) if False else None
        paint(c, size, ox, oy, **kw)
        if ext == 'png': surf.write_to_png(f'{base}.png')
        surf.finish()

def export_dot(base, size=600):
    for ext in ('svg', 'png'):
        surf = cairo.SVGSurface(f'{base}.svg', size, size) if ext == 'svg' else cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
        c = cairo.Context(surf)
        # the brand dot is the actual full stop glyph of the logo, scaled up, centred
        gx0, gy0, gx1, gy1 = glyph_bounds('.', 'display', 1000)
        k = size * 0.5 / (gx1 - gx0)
        fs = 1000 * k
        draw(c, '.', 'display', fs, size / 2 - (gx0 + gx1) / 2 * k, size / 2 + (gy0 + gy1) / 2 * k, WINE)
        if ext == 'png': surf.write_to_png(f'{base}.png')
        surf.finish()

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    export(f'{out}/Logo - osnovni')
    export(f'{out}/Logo - osnovni, za tamnu podlogu', ink=IVORY, dot=WINE_ON_DARK, sub='B9B3AB')
    export(f'{out}/Logo - samo ime', with_sub=False)
    export(f'{out}/Logo - samo ime, za tamnu podlogu', ink=IVORY, dot=WINE_ON_DARK, with_sub=False)
    export_dot(f'{out}/Tacka')
    print('ok')
