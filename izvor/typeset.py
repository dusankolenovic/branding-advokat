"""Shared brand typesetting: shape text with HarfBuzz (real kerning), draw outlines with cairo.
Text becomes vector paths, so SVG/PDF output needs no fonts installed."""
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

FD = '/home/claude/fonts/'
FONTS = {
    'display': FD + 'NewsreaderDisplay.ttf',
    'display-italic': FD + 'NewsreaderDisplay-Italic.ttf',
    'text': FD + 'NewsreaderText-Regular.ttf',
    'text-italic': FD + 'NewsreaderText-Italic.ttf',
    'sans': FD + 'Geist-Regular.ttf',
    'sans-bold': FD + 'Geist-Bold.ttf',
}

# Brand colours (sRGB)
INK = '1D1B19'; WINE = '7A2A36'; GRAPHITE = '6E6964'; MUTED = 'ABA69F'; HAIR = 'E6E2DC'; PAPER = 'FFFFFF'; IVORY = 'F7F5F1'
WINE_ON_DARK = 'B5606D'   # bordeaux lifted for dark backgrounds

def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

_cache = {}
def _font(key):
    if key not in _cache:
        path = FONTS[key]
        blob = hb.Blob.from_file_path(path)
        face = hb.Face(blob); f = hb.Font(face)
        tt = TTFont(path)
        _cache[key] = (f, tt, tt.getGlyphSet(), tt['head'].unitsPerEm, tt.getGlyphOrder())
    return _cache[key]

class CairoPen(BasePen):
    def __init__(self, gs, ctx, x, y, s):
        super().__init__(gs); self.c, self.x, self.y, self.s = ctx, x, y, s
    def _p(self, p): return (self.x + p[0] * self.s, self.y - p[1] * self.s)
    def _moveTo(self, p): self.c.move_to(*self._p(p))
    def _lineTo(self, p): self.c.line_to(*self._p(p))
    def _curveToOne(self, a, b, d): self.c.curve_to(*self._p(a), *self._p(b), *self._p(d))
    def _closePath(self): self.c.close_path()

def shape(text, key, size, track_em=0.0):
    """Return list of (glyphname, x_offset, y_offset, advance) in px and total width."""
    f, tt, gs, upem, order = _font(key)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(f, buf, {"kern": True, "liga": True})
    s = size / upem; out = []; x = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        adv = pos.x_advance * s + track_em * size
        out.append((order[info.codepoint], x + pos.x_offset * s, pos.y_offset * s, adv)); x += adv
    return out, x - track_em * size

def width(text, key, size, track_em=0.0):
    return shape(text, key, size, track_em)[1]

def draw(ctx, text, key, size, x, y, color, track_em=0.0, colors=None):
    """Draw text with baseline at y. colors: optional {index: hex} to recolour single glyphs."""
    f, tt, gs, upem, order = _font(key)
    glyphs, w = shape(text, key, size, track_em)
    s = size / upem
    for i, (gname, gx, gy, adv) in enumerate(glyphs):
        ctx.new_path()
        gs[gname].draw(CairoPen(gs, ctx, x + gx, y - gy, s))
        ctx.set_source_rgb(*rgb((colors or {}).get(i, color))); ctx.fill()
    return w

def metrics(key, size):
    f, tt, gs, upem, order = _font(key)
    os2 = tt['OS/2']; s = size / upem
    return {'cap': os2.sCapHeight * s, 'x': os2.sxHeight * s, 'asc': tt['hhea'].ascent * s, 'desc': -tt['hhea'].descent * s}

def glyph_bounds(text, key, size):
    """Ink bounds (x0, y0_up, x1, y1_up) in px relative to origin/baseline."""
    from fontTools.pens.boundsPen import BoundsPen
    f, tt, gs, upem, order = _font(key)
    glyphs, w = shape(text, key, size)
    s = size / upem; xs, ys = [], []
    for gname, gx, gy, adv in glyphs:
        bp = BoundsPen(gs); gs[gname].draw(bp)
        if bp.bounds:
            a, b, c, d = bp.bounds; xs += [gx + a * s, gx + c * s]; ys += [gy + b * s, gy + d * s]
    return min(xs), min(ys), max(xs), max(ys)
