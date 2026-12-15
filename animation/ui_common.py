"""Pillow helpers implementing docs/design-tokens.md motifs (fonts, chips, reticles)."""
import os
from functools import lru_cache
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(os.path.dirname(HERE), "assets", "fonts", "ttf")
FONT_FILES = {
    "mono": "JetBrainsMono[wght].ttf",
    "sans": "Inter[opsz,wght].ttf",
    "display": "InterTight[wght].ttf",
}

TOK = {
    "ink950": "#0B1620", "ink900": "#0B1A2A", "ink800": "#12263A", "line": "#21405A",
    "fog": "#E8EEF2", "fogm": "#93A6B6", "teal": "#57CC8F", "amber": "#F2B42A",
    "coral": "#FF5E52",
}


def hexrgb(h, a=None):
    h = h.lstrip("#")
    c = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return c if a is None else c + (int(a),)


def tok(name, a=None):
    return hexrgb(TOK[name], a)


@lru_cache(maxsize=64)
def font(kind, size, weight=500):
    f = ImageFont.truetype(os.path.join(FONT_DIR, FONT_FILES[kind]), size)
    axes = f.get_variation_axes()
    vals = []
    for ax in axes:
        nm = ax["name"]
        nm = nm.decode() if isinstance(nm, bytes) else nm
        if nm.lower().startswith("weight"):
            vals.append(weight)
        elif nm.lower().startswith("optical"):
            vals.append(max(ax["minimum"], min(ax["maximum"], size)))
        else:
            vals.append(ax["default"])
    f.set_variation_by_axes(vals)
    return f


def tracked_width(text, f, tracking):
    sp = f.size * tracking
    return sum(f.getlength(ch) for ch in text) + sp * max(0, len(text) - 1)


def draw_tracked(d, xy, text, f, fill, tracking=0.1):
    """Draw text with letter-spacing (em fraction). Returns end x."""
    x, y = xy
    sp = f.size * tracking
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + sp
    return x - sp


def text_box(f, text, tracking=0.0):
    """(width, ascent-to-baseline-ish height) using font metrics for cap-height layout."""
    w = tracked_width(text, f, tracking)
    bb = f.getbbox("HX")
    return w, bb[3] - bb[1], bb[1]


def reticle(d, box, col, width=2, arm=22):
    x0, y0, x1, y1 = box
    arm = min(arm, (x1 - x0) / 2.2, (y1 - y0) / 2.2)
    for (ax, ay, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(ax, ay + sy * arm), (ax, ay), (ax + sx * arm, ay)], fill=col, width=width,
               joint="curve")
