"""2D overlay pass + encoding (system Python with Pillow/numpy + imageio-ffmpeg).

  python composite.py                 -> output/pcb_workflow.mp4, pcb_workflow_720p.mp4,
                                         poster.jpg, final_frame.jpg, storyboard.jpg
  python composite.py --preview T1 T2 -> writes preview_<t>.jpg to output/preview/

Reads frames/f_####.png (Blender), anchors.json (projected 3D anchor positions),
assets/renders/board_*_top.png (captured images), fonts from assets/fonts/ttf.
The UI is illustrative: no confidence scores, accuracy figures or measured performance.
"""
import json
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcb_layout as L  # noqa: E402
import timeline as T  # noqa: E402
import ui_common as U  # noqa: E402
from ui_common import tok, font, draw_tracked, tracked_width, reticle  # noqa: E402

ROOT = os.path.dirname(HERE)
FRAMES = os.path.join(HERE, "frames")
OUT = os.path.join(HERE, "output")
RENDERS = os.path.join(ROOT, "assets", "renders")
W, H = T.RES
N_TOTAL = int(round(T.T_END * T.FPS))
F3D_LAST = T.frame_of(T.T_3D_END)

ANCH = json.load(open(os.path.join(HERE, "anchors.json")))["frames"]

M = 56  # outer margin


# ------------------------------------------------------------------ easing helpers
def _bez(t, p1, p2):
    # cubic-bezier(.2,.7,.2,1) solve x(t)=u for parameter, return y
    x1, y1 = p1
    x2, y2 = p2
    lo, hi = 0.0, 1.0
    for _ in range(30):
        m = (lo + hi) / 2
        x = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3
        if x < t:
            lo = m
        else:
            hi = m
    m = (lo + hi) / 2
    return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3


def ease(u):
    u = max(0.0, min(1.0, u))
    return _bez(u, (0.2, 0.7), (0.2, 1.0))


def win(t, t0, t1, fin=0.5, fout=0.4):
    """Opacity for an element visible in [t0, t1] with fade in/out."""
    if t < t0 or t > t1 + fout:
        return 0.0
    a = ease((t - t0) / fin) if fin > 0 else 1.0
    if t > t1:
        a *= 1 - ease((t - t1) / fout)
    return max(0.0, min(1.0, a))


def lerp(a, b, u):
    return a + (b - a) * u


# ------------------------------------------------------------------ layers
class Layer:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def onto(self, base, opacity=1.0):
        if opacity <= 0.001:
            return base
        if opacity < 0.999:
            a = self.im.getchannel("A").point(lambda v: int(v * opacity))
            self.im.putalpha(a)
        return Image.alpha_composite(base, self.im)


def anchor(f, name):
    fr = ANCH[str(min(max(f, 1), F3D_LAST))]
    v = fr.get(name)
    return None if v is None else (v[0], v[1])


def board_box(f, board):
    pts = [anchor(f, f"anc_{board}_c{i}") for i in range(4)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


# ------------------------------------------------------------------ fonts
F_MONO28 = font("mono", 28, 500)
F_MONO28B = font("mono", 28, 650)
F_MONO30B = font("mono", 30, 650)
F_MONO36 = font("mono", 36, 500)
F_MONO36B = font("mono", 36, 700)
F_SANS30 = font("sans", 30, 500)
F_SANS28 = font("sans", 28, 400)
F_SANS44 = font("sans", 44, 600)
F_DISP64 = font("display", 64, 700)


def text_h(f):
    bb = f.getbbox("HXg")
    return bb[1], bb[3]


def chip(d, x, y, text, col, f=F_MONO28B, pad=(18, 10), fill=None, anchor_right=False, tracking=0.08):
    """Status chip: mono caps in rounded rect with 2px border. (x, y) = top-left."""
    tw = tracked_width(text, f, tracking)
    top, bot = f.getbbox("H")[1], f.getbbox("H")[3]
    ch = bot - top
    w = tw + 2 * pad[0]
    h = ch + 2 * pad[1] + 8
    if anchor_right:
        x -= w
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=fill or tok("ink900", 235), outline=col, width=2)
    draw_tracked(d, (x + pad[0], y + (h - ch) / 2 - top), text, f, col, tracking)
    return x, y, x + w, y + h


def square_bullet(d, x, y, col, s=10):
    d.rectangle([x, y, x + s, y + s], fill=col)


# ------------------------------------------------------------------ static assets
def load_top(name):
    im = Image.open(os.path.join(RENDERS, f"board_{name}_top.png")).convert("RGBA")
    # Tops scene: ortho 1.664 units over 1664 px -> board = central 1600 x 1000
    ox = (im.width - 1600) // 2
    oy = (im.height - 1000) // 2
    im = im.crop((ox, oy, ox + 1600, oy + 1000))
    bg = Image.new("RGBA", im.size, tok("ink950", 255))
    return Image.alpha_composite(bg, im)


TOP_GOOD = load_top("good")
TOP_DEF = load_top("defect")

PANEL = (840, 112, 1864, 972)
IMG_W, IMG_H = 960, 600
IMG_XY = (PANEL[0] + 32, PANEL[1] + 130)
TOP_GOOD_S = TOP_GOOD.resize((IMG_W, IMG_H), Image.LANCZOS)
TOP_DEF_S = TOP_DEF.resize((IMG_W, IMG_H), Image.LANCZOS)
DX, DY = L.defect_center()
DEF_PX = ((DX + L.BOARD_L / 2) / L.BOARD_L, (L.BOARD_W / 2 - DY) / L.BOARD_W)  # normalised


INSET_SIZE = 300


def defect_inset(size=INSET_SIZE, zoom_src=120):
    cx, cy = DEF_PX[0] * 1600, DEF_PX[1] * 1000
    crop = TOP_DEF.crop((int(cx - zoom_src / 2), int(cy - zoom_src / 2),
                         int(cx + zoom_src / 2), int(cy + zoom_src / 2)))
    return crop.resize((size, size), Image.LANCZOS)


INSET = defect_inset()


# ------------------------------------------------------------------ overlay pieces
def draw_corner_tag(base, t):
    lay = Layer()
    d = lay.d
    # gentle top gradient for legibility
    grad = np.zeros((150, W, 4), np.uint8)
    grad[..., :3] = tok("ink950")
    grad[..., 3] = (np.linspace(150, 0, 150)[:, None]).astype(np.uint8)
    lay.im.paste(Image.fromarray(grad, "RGBA"), (0, 0))
    square_bullet(d, M, M + 9, tok("teal"), 10)
    draw_tracked(d, (M + 24, M - 3), "CONCEPT ANIMATION · PROPOSED PILOT WORKFLOW", F_MONO28, tok("fog"), 0.08)
    return lay.onto(base, 1.0)


def draw_caption(base, t):
    if t >= T.T_OVERVIEW:
        return base
    lay = Layer()
    d = lay.d
    grad = np.zeros((230, 900, 4), np.uint8)
    grad[..., :3] = tok("ink950")
    gy = np.linspace(0, 1, 230)[:, None]
    gx = np.linspace(1, 0, 900)[None, :]
    grad[..., 3] = (170 * np.clip(gy * 1.4, 0, 1) * np.clip(gx * 1.6, 0, 1)).astype(np.uint8)
    lay.im.paste(Image.fromarray(grad, "RGBA"), (0, H - 230))
    base = lay.onto(base, 1.0)
    # current phase + crossfade
    for (t0, t1, num, cap) in T.PHASES:
        op = win(t, t0, t1 - 0.25, fin=0.55, fout=0.25)
        if t0 == 0.0:
            op = 1.0 if t <= t1 - 0.25 else op
        if op <= 0:
            continue
        lay = Layer()
        d = lay.d
        dy = (1 - ease((t - t0) / 0.55)) * 12 if t0 > 0 else 0
        y = H - M - 46 + dy
        # 4-step progress bar
        idx = int(num) - 1
        for i in range(4):
            col = tok("teal") if i == idx else (tok("fog", 200) if i < idx else tok("line", 255))
            d.rectangle([M + i * 64, y - 26, M + i * 64 + 54, y - 22], fill=col)
        top = F_MONO36B.getbbox("H")[1]
        x = draw_tracked(d, (M, y - top), num, F_MONO36B, tok("teal"), 0.06)
        d.line([(x + 18, y + 2), (x + 18, y + 26)], fill=tok("line"), width=2)
        draw_tracked(d, (x + 36, y - top), cap, F_MONO36, tok("fog"), 0.1)
        base = lay.onto(base, op)
    return base


def draw_capture_reticle(base, f, t):
    for (c0, c1), board, label in ((T.CAPTURE_A, "BoardA", "IMAGE CAPTURE · BOARD 01"),
                                    (T.CAPTURE_B, "BoardB", "IMAGE CAPTURE · BOARD 02")):
        op = win(t, c0 - 0.2, c1 + 0.2, fin=0.45, fout=0.45)
        if op <= 0:
            continue
        x0, y0, x1, y1 = board_box(f, board)
        if x1 < 0 or x0 > W:
            continue
        pad = 14
        lay = Layer()
        d = lay.d
        reticle(d, (x0 - pad, y0 - pad, x1 + pad, y1 + pad), tok("fog"), 2, 28)
        chip(d, x0 - pad, y0 - pad - 14 - 54, label, tok("fog"), F_MONO28B)
        base = lay.onto(base, op)
    return base


def draw_scan(lay, t, s0, s1):
    """Thin teal scan sweep across the captured image."""
    if not (s0 <= t <= s1 + 0.3):
        return
    u = ease((t - s0) / (s1 - s0))
    x = IMG_XY[0] + u * IMG_W
    op = 1.0 if t <= s1 else 1 - (t - s1) / 0.3
    trail = 140
    arr = np.zeros((IMG_H, trail, 4), np.uint8)
    arr[..., :3] = tok("teal")
    arr[..., 3] = (np.linspace(0, 60, trail)[None, :] * op).astype(np.uint8)
    tr = Image.fromarray(arr, "RGBA")
    x0 = int(x) - trail
    clip_l = max(0, IMG_XY[0] - x0)
    if clip_l < trail:
        lay.im.alpha_composite(tr.crop((clip_l, 0, trail, IMG_H)), (x0 + clip_l, IMG_XY[1]))
    lay.d.line([(x, IMG_XY[1]), (x, IMG_XY[1] + IMG_H)], fill=tok("teal", int(255 * op)), width=2)


def panel_content(t):
    """Return RGBA layer with the full inspection-interface panel at time t."""
    lay = Layer()
    d = lay.d
    x0, y0, x1, y1 = PANEL
    d.rectangle([x0, y0, x1, y1], fill=tok("ink900", 240), outline=tok("line"), width=1)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 64], fill=tok("ink800", 255))
    d.line([(x0, y0 + 65), (x1, y0 + 65)], fill=tok("line"), width=1)
    square_bullet(d, x0 + 28, y0 + 27, tok("teal"), 10)
    top = F_MONO28.getbbox("H")[1]
    draw_tracked(d, (x0 + 52, y0 + 32 - 10 - top + 1), "INSPECTION INTERFACE", F_MONO28, tok("fog"), 0.1)
    w = tracked_width("ILLUSTRATIVE UI", F_MONO28, 0.1)
    draw_tracked(d, (x1 - 28 - w, y0 + 32 - 10 - top + 1), "ILLUSTRATIVE UI", F_MONO28, tok("fogm"), 0.1)

    is_b = t >= T.UI_B[0]
    seg0 = T.UI_B[0] if is_b else T.UI_A[0]
    scan0, scan1 = seg0 + 0.35, seg0 + 2.05
    result_t = scan1 + 0.25
    board_lbl = "BOARD 02" if is_b else "BOARD 01"
    ix, iy = IMG_XY
    draw_tracked(d, (ix, y0 + 86 - top), board_lbl, F_MONO28B, tok("fog"), 0.08)
    bx = ix + tracked_width(board_lbl, F_MONO28B, 0.08) + 16
    draw_tracked(d, (bx, y0 + 86 - top), "· CAPTURED IMAGE", F_MONO28, tok("fogm"), 0.06)
    w2 = tracked_width("AI-ASSISTED ASSESSMENT", F_MONO28, 0.06)
    draw_tracked(d, (ix + IMG_W - w2, y0 + 86 - top), "AI-ASSISTED ASSESSMENT", F_MONO28, tok("fogm"), 0.06)
    img = TOP_DEF_S if is_b else TOP_GOOD_S
    lay.im.paste(img, (ix, iy))
    d.rectangle([ix - 1, iy - 1, ix + IMG_W, iy + IMG_H], outline=tok("line"), width=1)
    draw_scan(lay, t, scan0, scan1)

    # status row
    sy = iy + IMG_H + 22
    stop = F_SANS28.getbbox("H")[1]
    if t < result_t:
        if t >= scan0:
            draw_tracked(d, (ix, sy + 4 - top), "CHECKING IMAGE FOR DEFECTS", F_MONO28B, tok("fog"), 0.08)
            d.text((ix, sy + 46 - stop), "Looks for visible defects; flags candidate regions", font=F_SANS28,
                   fill=tok("fogm"))
            chip(d, ix + IMG_W, sy + 10, "ANALYSING", tok("fogm"), F_MONO30B, anchor_right=True)
        return lay, None
    res = Layer()
    rd = res.d
    if not is_b:
        chip(rd, ix + IMG_W, sy + 10, "NO DEFECT FOUND", tok("teal"), F_MONO30B, anchor_right=True)
        draw_tracked(rd, (ix, sy + 4 - top), "ROUTE → NEXT STAGE", F_MONO28B, tok("teal"), 0.08)
        rd.text((ix, sy + 46 - stop), "Existing QA gate still checks it downstream", font=F_SANS28,
                fill=tok("fogm"))
    else:
        col = tok("amber")
        cx = ix + DEF_PX[0] * IMG_W
        cy = iy + DEF_PX[1] * IMG_H
        bw, bh = 74, 52
        reticle(rd, (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), col, 3, 18)
        # zoom inset (same captured image, magnified) — lower-right of the image
        S_ = INSET_SIZE
        inx, iny = ix + IMG_W - S_ - 16, iy + IMG_H - S_ - 16 - 46
        res.im.paste(INSET, (int(inx), int(iny)))
        rd.rectangle([inx - 1, iny - 1, inx + S_, iny + S_], outline=col, width=2)
        rd.rectangle([inx - 1, iny + S_, inx + S_, iny + S_ + 46], fill=tok("ink900", 245), outline=col, width=2)
        lw = tracked_width("CANDIDATE REGION", F_MONO28B, 0.02)
        draw_tracked(rd, (inx + (S_ - lw) / 2, iny + S_ + 23 - (F_MONO28B.getbbox("H")[3] - top) / 2 - top),
                     "CANDIDATE REGION", F_MONO28B, col, 0.02)
        rd.line([(cx + bw / 2, cy), (inx - 1, iny + S_ / 2)], fill=col, width=2)
        chip(rd, ix + IMG_W, sy + 10, "REVIEW REQUIRED", col, F_MONO30B, anchor_right=True)
        draw_tracked(rd, (ix, sy + 4 - top), "ROUTE → MANUAL REVIEW", F_MONO28B, col, 0.08)
        rd.text((ix, sy + 46 - stop), "A human inspector makes the final call", font=F_SANS28,
                fill=tok("fogm"))
    return lay, (res, win(t, result_t, 99, fin=0.45))


def draw_panel(base, f, t):
    if t < T.UI_IN or t > T.UI_OUT + 0.6:
        return base
    # dim the 3D background a little
    dim_op = win(t, T.UI_IN, T.UI_OUT, fin=0.6, fout=0.5) * 0.45
    dim = Image.new("RGBA", (W, H), tok("ink950", int(255 * dim_op)))
    base = Image.alpha_composite(base, dim)
    # open from monitor screen rect -> panel rect, close back
    sc = [anchor(f, f"anc_screen_c{i}") for i in range(4)]
    mx0, my0 = min(p[0] for p in sc), min(p[1] for p in sc)
    mx1, my1 = max(p[0] for p in sc), max(p[1] for p in sc)
    open_u = ease((t - (T.UI_IN + 0.3)) / 0.6)
    close_u = ease((t - T.UI_OUT) / 0.5) if t > T.UI_OUT else 0.0
    u = open_u * (1 - close_u)
    rect = [lerp(m, p, u) for m, p in zip((mx0, my0, mx1, my1), PANEL)]
    frame_op = min(1.0, open_u * 3) * (1 - close_u)
    content_op = ease((t - (T.UI_IN + 0.88)) / 0.35) * (1 - ease((t - T.UI_OUT) / 0.25) if t > T.UI_OUT else 1)
    lay = Layer()
    if u < 0.999 and frame_op > 0:
        lay.d.rectangle(rect, fill=tok("ink900", int(200 * frame_op)), outline=tok("teal", int(255 * frame_op)), width=2)
        base = lay.onto(base, 1.0)
    if content_op > 0.001:
        # crossfade between board 01 and board 02 content
        if abs(t - T.UI_B[0]) < 0.2:
            la, _ = panel_content(T.UI_B[0] - 0.01)
            lb, _ = panel_content(T.UI_B[0] + 0.001)
            k = (t - (T.UI_B[0] - 0.2)) / 0.4
            base = la.onto(base, content_op * (1 - k))
            base = lb.onto(base, content_op * k)
        else:
            lay, res = panel_content(t)
            base = lay.onto(base, content_op)
            if res:
                base = res[0].onto(base, res[1] * content_op)
    return base


def label_tag(d, ax, ay, text, col, above=True, dist=70, bullet=None, border=None):
    """Hairline leader from a 3D anchor to a tag box."""
    tw = tracked_width(text, F_MONO28B, 0.08)
    bw = tw + 36 + (22 if bullet else 0)
    bh = 50
    bx = ax - bw / 2
    by = ay - dist - bh if above else ay + dist
    bx = max(M, min(W - M - bw, bx))
    d.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], outline=col, width=2)
    if above:
        d.line([(ax, ay - 6), (ax, by + bh)], fill=col, width=2)
    else:
        d.line([(ax, ay + 6), (ax, by)], fill=col, width=2)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 8, fill=tok("ink900", 230), outline=border or col, width=2)
    top = F_MONO28B.getbbox("H")[1]
    hh = F_MONO28B.getbbox("H")[3] - top
    tx = bx + 18
    if bullet:
        square_bullet(d, tx, by + bh / 2 - 5, bullet, 10)
        tx += 22
    draw_tracked(d, (tx, by + (bh - hh) / 2 - top), text, F_MONO28B, col, 0.08)


def draw_routing(base, f, t):
    if t < 24.0 or t >= T.T_OVERVIEW:
        return base
    items = []
    # board tags following the boards
    a_op = win(t, 24.4, 26.6, 0.5, 0.4)
    if a_op > 0:
        x0, y0, x1, y1 = board_box(f, "BoardA")
        items.append((a_op, lambda d, x0=x0, y0=y0, x1=x1: chip(
            d, (x0 + x1) / 2 - tracked_width("NO DEFECT FOUND", F_MONO28B, 0.08) / 2 - 18, y0 - 66,
            "NO DEFECT FOUND", tok("teal"))))
    b_op = win(t, 27.3, 40, 0.5, 0.4)
    if b_op > 0:
        x0, y0, x1, y1 = board_box(f, "BoardB")
        items.append((b_op, lambda d, x0=x0, y0=y0, x1=x1: chip(
            d, (x0 + x1) / 2 - tracked_width("REVIEW REQUIRED", F_MONO28B, 0.08) / 2 - 18, y0 - 66,
            "REVIEW REQUIRED", tok("amber"))))
    g_op = win(t, 25.0, 40, 0.5)
    if g_op > 0:
        ax, ay = anchor(f, "anc_qagate")
        items.append((g_op, lambda d, ax=ax, ay=ay: label_tag(d, ax, ay, "EXISTING QA GATE", tok("fog"),
                                                              dist=56, border=tok("fogm"))))
    n_op = win(t, 26.0, 40, 0.5)
    if n_op > 0:
        ax, ay = anchor(f, "anc_next")
        items.append((n_op, lambda d, ax=ax, ay=ay: label_tag(d, ax, ay, "NEXT STAGE →", tok("teal"),
                                                              above=False, dist=130, bullet=None)))
    r_op = win(t, 29.4, 40, 0.5)
    if r_op > 0:
        ax, ay = anchor(f, "anc_review")
        items.append((r_op, lambda d, ax=ax, ay=ay: label_tag(d, ax, ay, "MANUAL REVIEW", tok("amber"),
                                                              above=False, dist=60)))
    p_op = win(t, 30.6, 40, 0.6)
    if p_op > 0:
        def pilot(d):
            txt = "Existing quality gates stay active (pilot)"
            tw = F_SANS30.getlength(txt)
            bw, bh = tw + 40 + 22, 62
            bx, by = W - M - bw, H - M - bh
            d.rounded_rectangle([bx, by, bx + bw, by + bh], 8, fill=tok("ink900", 235), outline=tok("line"), width=2)
            square_bullet(d, bx + 20, by + bh / 2 - 5, tok("fog"), 10)
            top, bot = F_SANS30.getbbox("H")[1], F_SANS30.getbbox("H")[3]
            d.text((bx + 42, by + (bh - (bot - top)) / 2 - top), txt, font=F_SANS30, fill=tok("fog"))
        items.append((p_op, pilot))
    for op, fn in items:
        lay = Layer()
        fn(lay.d)
        base = lay.onto(base, op)
    return base


# ------------------------------------------------------------------ final overview
def icon(d, kind, x, y, col, s=88):
    w = 3
    if kind == "conveyor":
        d.rounded_rectangle([x, y + s * 0.42, x + s, y + s * 0.62], 10, outline=col, width=w)
        for cx in (x + s * 0.14, x + s * 0.86):
            d.ellipse([cx - 7, y + s * 0.52 - 7, cx + 7, y + s * 0.52 + 7], outline=col, width=w)
        d.rectangle([x + s * 0.3, y + s * 0.3, x + s * 0.7, y + s * 0.42], outline=col, width=w)
        d.line([(x + s * 0.05, y + s * 0.82), (x + s * 0.95, y + s * 0.82)], fill=col, width=w)
        d.line([(x + s * 0.78, y + s * 0.74), (x + s * 0.95, y + s * 0.82), (x + s * 0.78, y + s * 0.9)], fill=col, width=w)
    elif kind == "camera":
        d.rectangle([x + s * 0.32, y, x + s * 0.68, y + s * 0.3], outline=col, width=w)
        d.rectangle([x + s * 0.4, y + s * 0.3, x + s * 0.6, y + s * 0.46], outline=col, width=w)
        d.ellipse([x + s * 0.16, y + s * 0.46, x + s * 0.84, y + s * 0.6], outline=col, width=w)
        for k in range(3):
            xx = x + s * (0.3 + 0.2 * k)
            d.line([(xx, y + s * 0.66), (xx + (k - 1) * s * 0.08, y + s * 0.8)], fill=col, width=2)
        d.rectangle([x + s * 0.1, y + s * 0.86, x + s * 0.9, y + s * 0.96], outline=col, width=w)
    elif kind == "ai":
        reticle(d, (x + 4, y + 4, x + s - 4, y + s - 4), col, w, 22)
        d.line([(x + s * 0.62, y + 12), (x + s * 0.62, y + s - 12)], fill=col, width=2)
        d.rectangle([x + s * 0.3, y + s * 0.36, x + s * 0.52, y + s * 0.58], outline=tok("amber"), width=w)
    elif kind == "split":
        d.line([(x, y + s * 0.3), (x + s * 0.45, y + s * 0.3)], fill=tok("fog"), width=w)
        d.line([(x + s * 0.45, y + s * 0.3), (x + s * 0.95, y + s * 0.3)], fill=tok("teal"), width=w)
        d.line([(x + s * 0.8, y + s * 0.18), (x + s * 0.95, y + s * 0.3), (x + s * 0.8, y + s * 0.42)], fill=tok("teal"), width=w)
        d.line([(x + s * 0.45, y + s * 0.3), (x + s * 0.45, y + s * 0.92)], fill=tok("amber"), width=w)
        d.line([(x + s * 0.33, y + s * 0.78), (x + s * 0.45, y + s * 0.92), (x + s * 0.57, y + s * 0.78)], fill=tok("amber"), width=w)


_OV_BG = {}


def draw_overview(base, t):
    if t < T.T_OVERVIEW:
        return base
    k = ease((t - T.T_OVERVIEW) / 0.6)
    if "bg" not in _OV_BG:
        b = base.filter(ImageFilter.GaussianBlur(10))
        _OV_BG["bg"] = Image.alpha_composite(b, Image.new("RGBA", (W, H), tok("ink950", 215)))
    base = Image.blend(base, _OV_BG["bg"], k)
    steps = [("01", "Conveyor in", "conveyor"), ("02", "Camera capture", "camera"),
             ("03", "AI analysis", "ai"), ("04", "Pass / Human review", "split")]
    cw, ch, gap = 380, 330, 48
    total = 4 * cw + 3 * gap
    x0 = (W - total) / 2
    y0 = 372
    # heading
    lay = Layer()
    d = lay.d
    square_bullet(d, x0, 256 + 9, tok("teal"), 10)
    draw_tracked(d, (x0 + 24, 256 - F_MONO28.getbbox("H")[1] + 4), "PROPOSED PILOT WORKFLOW · OVERVIEW", F_MONO28, tok("fogm"), 0.1)
    d.text((x0, 290), "Four steps, with a human in the loop", font=F_DISP64, fill=tok("fog"))
    base = lay.onto(base, win(t, T.T_OVERVIEW + 0.1, 99, 0.5))
    for i, (num, title, ic) in enumerate(steps):
        op = win(t, T.T_OVERVIEW + 0.3 + i * 0.08 * 2, 99, 0.55)
        if op <= 0:
            continue
        dy = (1 - ease((t - (T.T_OVERVIEW + 0.3 + i * 0.16)) / 0.55)) * 16
        lay = Layer()
        d = lay.d
        cx = x0 + i * (cw + gap)
        cy = y0 + 40 + dy
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=tok("ink900", 235), outline=tok("line"), width=1)
        d.rectangle([cx, cy, cx + cw, cy + 4], fill=tok("teal") if i < 3 else tok("fog"))
        draw_tracked(d, (cx + 28, cy + 28 - F_MONO36B.getbbox("H")[1]), num, F_MONO36B, tok("teal"), 0.06)
        icon(d, ic, cx + cw - 28 - 88, cy + 28, tok("fog"))
        lines = title.split(" / ")
        if len(lines) == 2:
            lines = [lines[0] + " /", lines[1]]
        for j, ln in enumerate(lines):
            d.text((cx + 28, cy + 128 + j * 54), ln, font=F_SANS44, fill=tok("fog"))
        if i == 3:
            c1 = chip(d, cx + 28, cy + ch - 70, "PASS", tok("teal"), F_MONO28B)
            chip(d, c1[2] + 14, cy + ch - 70, "REVIEW", tok("amber"), F_MONO28B)
        if i < 3:
            ax = cx + cw + gap / 2
            ay = cy + ch / 2
            d.line([(ax - 10, ay - 12), (ax + 4, ay), (ax - 10, ay + 12)], fill=tok("fogm"), width=3)
        base = lay.onto(base, op)
    lay = Layer()
    d = lay.d
    txt = "Concept workflow for a proposed pilot. Existing quality gates stay active during the pilot."
    tw = F_SANS30.getlength(txt)
    d.text(((W - tw) / 2, y0 + 40 + ch + 56), txt, font=F_SANS30, fill=tok("fogm"))
    base = lay.onto(base, win(t, T.T_OVERVIEW + 0.8, 99, 0.6))
    return base


# ------------------------------------------------------------------ frame assembly
_LAST3D = {}


def frame_rgba(i):
    """i = 0-based output frame index."""
    t = i / T.FPS
    f = min(i + 1, F3D_LAST)
    path = os.path.join(FRAMES, f"f_{f:04d}.png")
    if f == F3D_LAST:
        if "im" not in _LAST3D:
            _LAST3D["im"] = Image.open(path).convert("RGBA")
        base = _LAST3D["im"].copy()
    else:
        base = Image.open(path).convert("RGBA")
    if t >= T.T_OVERVIEW:
        base = draw_overview(base, t)
        base = draw_corner_tag(base, t)
        return base
    base = draw_capture_reticle(base, f, t)
    base = draw_routing(base, f, t)
    base = draw_panel(base, f, t)
    base = draw_caption(base, t)
    base = draw_corner_tag(base, t)
    return base


def ffmpeg_exe():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def encode():
    os.makedirs(OUT, exist_ok=True)
    ff = ffmpeg_exe()
    mp4 = os.path.join(OUT, "pcb_workflow.mp4")
    cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-framerate", str(T.FPS), "-i", "-", "-an",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-level", "4.1",
           "-pix_fmt", "yuv420p", "-r", str(T.FPS), "-fps_mode", "cfr",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
           "-movflags", "+faststart", mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    keep = {}
    sb_times = [3.0, 10.4, 17.6, 22.6, 25.8, 31.8, 34.4, 37.4]
    sb_idx = {int(round(s * T.FPS)): s for s in sb_times}
    for i in range(N_TOTAL):
        im = frame_rgba(i).convert("RGB")
        p.stdin.write(im.tobytes())
        if i == 0:
            im.save(os.path.join(OUT, "poster.jpg"), quality=92)
        if i == N_TOTAL - 1:
            im.save(os.path.join(OUT, "final_frame.jpg"), quality=92)
        if i in sb_idx:
            keep[sb_idx[i]] = im.resize((600, 338), Image.LANCZOS)
        if i % 150 == 0:
            print(f"  composited {i}/{N_TOTAL} ({time.time() - t0:.0f}s)", flush=True)
    p.stdin.close()
    p.wait()
    print("encoded", mp4, f"{time.time() - t0:.0f}s")
    mp4s = os.path.join(OUT, "pcb_workflow_720p.mp4")
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", mp4, "-an",
                    "-vf", "scale=1280:720:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-profile:v", "high", "-level", "4.0",
                    "-r", str(T.FPS), "-fps_mode", "cfr",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
                    "-movflags", "+faststart", mp4s], check=True)
    print("encoded", mp4s)
    storyboard(keep)


def phase_of(t):
    if t >= T.T_OVERVIEW:
        return "FINAL HOLD · OVERVIEW"
    for t0, t1, num, cap in T.PHASES:
        if t0 <= t < t1:
            return f"{num} {cap}"
    return ""


def storyboard(thumbs):
    cols, tw_, th_ = 4, 600, 338
    gap = 32
    rows = (len(thumbs) + cols - 1) // cols
    sw = cols * tw_ + (cols + 1) * gap
    sh = 150 + rows * (th_ + 96) + gap
    sb = Image.new("RGB", (sw, sh), tok("ink950"))
    d = ImageDraw.Draw(sb)
    square_bullet(d, gap, 52, tok("teal"), 12)
    draw_tracked(d, (gap + 26, 40), "STORYBOARD · AI-POWERED PCB VISUAL INSPECTION · CONCEPT ANIMATION (PROPOSED PILOT)",
                 F_MONO28, tok("fog"), 0.08)
    d.text((gap, 88), "Offline fallback for pcb_workflow.mp4 (38 s, 1920×1080, silent). Illustrative UI; no performance figures.",
           font=F_SANS28, fill=tok("fogm"))
    for k, (ts, im) in enumerate(sorted(thumbs.items())):
        r, c = divmod(k, cols)
        x = gap + c * (tw_ + gap)
        y = 150 + r * (th_ + 96)
        sb.paste(im, (x, y))
        d.rectangle([x - 1, y - 1, x + tw_, y + th_], outline=tok("line"), width=1)
        mm, ss = divmod(int(ts), 60)
        tc = f"{mm:02d}:{ss:02d}.{int(round((ts % 1) * 10))}"
        draw_tracked(d, (x, y + th_ + 14), tc, F_MONO28B, tok("teal"), 0.06)
        draw_tracked(d, (x + 150, y + th_ + 14), phase_of(ts), font("mono", 24, 500), tok("fog"), 0.06)
    sb.save(os.path.join(OUT, "storyboard.jpg"), quality=92)
    print("storyboard written")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--preview":
        od = os.path.join(OUT, "preview")
        os.makedirs(od, exist_ok=True)
        for ts in sys.argv[2:]:
            i = int(round(float(ts) * T.FPS))
            im = frame_rgba(i).convert("RGB")
            im.save(os.path.join(od, f"preview_{float(ts):05.1f}.jpg"), quality=90)
            print("preview", ts)
    else:
        encode()
