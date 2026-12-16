"""Generate textures with Pillow (system Python, not Blender).

  python gen_textures.py pcb      -> textures/pcb_color.png, textures/pcb_data.png
  python gen_textures.py screens  -> textures/screen_idle.png, screen_a.png, screen_b.png
                                     (needs assets/renders/board_*_top.png from Blender)
"""
import os
import sys
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcb_layout as L  # noqa: E402
import ui_common as U  # noqa: E402

TEX = os.path.join(HERE, "textures")
RENDERS = os.path.join(os.path.dirname(HERE), "assets", "renders")

W, H = 4096, 2560
S = W / L.BOARD_L  # px per unit


def px(x, y):
    return ((x + L.BOARD_L / 2) * S, (L.BOARD_W / 2 - y) * S)


def rect_px(cx, cy, w, h):
    x0, y0 = px(cx - w / 2, cy + h / 2)
    x1, y1 = px(cx + w / 2, cy - h / 2)
    return [x0, y0, x1, y1]


def gen_pcb():
    os.makedirs(TEX, exist_ok=True)
    rng = np.random.default_rng(7)
    mask = (21, 98, 62)
    trace = (40, 138, 84)
    silk = (226, 232, 226)
    gold = (212, 176, 98)
    fr4 = (92, 98, 58)

    col = Image.new("RGB", (W, H), mask)
    dat = Image.new("RGB", (W, H), (0, 60, 0))  # R metal, G height
    dc, dd = ImageDraw.Draw(col), ImageDraw.Draw(dat)

    lines, vias = L.traces()
    for pts, w in lines:
        pp = [px(*p) for p in pts]
        wpx = max(2, int(w * S))
        dc.line(pp, fill=trace, width=wpx, joint="curve")
        dd.line(pp, fill=(0, 120, 0), width=wpx, joint="curve")
        for p in pp:
            r = wpx / 2
            dc.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=trace)
            dd.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(0, 120, 0))

    # silkscreen outlines + ref text
    font = U.font("mono", int(0.021 * S), 600)
    for c in L.COMPONENTS:
        ex, ey = L.footprint_extent(c)
        if c["rot"] % 180 == 90:
            ex, ey = ey, ex
        x0, y0, x1, y1 = rect_px(c["x"], c["y"], ex * 2, ey * 2)
        lw = max(3, int(0.0035 * S))
        if c["kind"] in ("qfp", "soic", "tssop", "qfn", "header", "xtal", "ind", "elec", "sot23"):
            # corner-bracket style outline (common on real silkscreens)
            arm = min(x1 - x0, y1 - y0) * 0.28
            for (ax, ay, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
                dc.line([(ax, ay + sy * arm), (ax, ay), (ax + sx * arm, ay)], fill=silk, width=lw)
                dd.line([(ax, ay + sy * arm), (ax, ay), (ax + sx * arm, ay)], fill=(0, 150, 0), width=lw)
            r = 0.007 * S
            cx, cy = x0 - r * 1.8, y0 - r * 1.8
            if c["kind"] in ("qfp", "soic", "tssop", "qfn"):
                dc.ellipse([cx - r, cy - r, cx + r, cy + r], fill=silk)
            if c["kind"] in ("qfp", "soic", "tssop", "qfn", "header", "elec", "xtal", "ind"):
                tx, ty = x0, y0 - 0.034 * S
                if c["kind"] == "header":
                    tx, ty = x0 - 0.045 * S, y0
                elif c["kind"] in ("soic", "tssop"):
                    tx, ty = x0 - 0.062 * S, (y0 + y1) / 2 - 0.012 * S
                elif c["kind"] == "qfn":
                    tx, ty = x1 + 0.012 * S, (y0 + y1) / 2 - 0.012 * S
                dc.text((tx, ty), c["ref"], font=font, fill=silk)
                dd.text((tx, ty), c["ref"], font=font, fill=(0, 150, 0))
        else:
            dc.rectangle([x0, y0, x1, y1], outline=silk, width=max(2, lw - 1))
            dd.rectangle([x0, y0, x1, y1], outline=(0, 150, 0), width=max(2, lw - 1))

    # pads (ENIG gold) — drawn after silk so silk never covers copper
    for c, (cx, cy, w, h) in L.all_pads():
        if c["kind"] == "header":
            p = px(cx, cy)
            r1, r2 = 0.016 * S, 0.008 * S
            dc.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=gold)
            dc.ellipse([p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2], fill=(18, 18, 16))
            dd.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=(255, 200, 0))
            continue
        b = rect_px(cx, cy, w, h)
        dc.rectangle(b, fill=gold)
        dd.rectangle(b, fill=(255, 200, 0))

    for (x, y) in vias:
        p = px(x, y)
        r1, r2 = 0.0085 * S, 0.0045 * S
        dc.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=trace)
        dc.ellipse([p[0] - r2 * 1.3, p[1] - r2 * 1.3, p[0] + r2 * 1.3, p[1] + r2 * 1.3], fill=gold)
        dc.ellipse([p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2], fill=(28, 34, 26))
        dd.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=(0, 130, 0))
        dd.ellipse([p[0] - r2 * 1.3, p[1] - r2 * 1.3, p[0] + r2 * 1.3, p[1] + r2 * 1.3], fill=(255, 140, 0))
        dd.ellipse([p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2], fill=(0, 10, 0))

    for (x, y) in L.MOUNT_HOLES:
        p = px(x, y)
        r1, r2 = 0.042 * S, 0.026 * S
        dc.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=gold)
        dc.ellipse([p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2], fill=(10, 12, 12))
        dd.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=(255, 200, 0))
        dd.ellipse([p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2], fill=(0, 0, 0))
    for (x, y) in L.FIDUCIALS:
        p = px(x, y)
        r1, r2 = 0.02 * S, 0.008 * S
        dc.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=fr4)
        dc.ellipse([p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2], fill=gold)
        dd.ellipse([p[0] - r1, p[1] - r1, p[0] + r1, p[1] + r1], fill=(0, 40, 0))
        dd.ellipse([p[0] - r2, p[1] - r2, p[0] + r2, p[1] + r2], fill=(255, 200, 0))

    # subtle solder-mask mottling
    a = np.asarray(col).astype(np.float32)
    noise = rng.normal(0, 1, (H // 16, W // 16)).astype(np.float32)
    noise = np.asarray(Image.fromarray(noise).resize((W, H), Image.BICUBIC))
    m = (np.asarray(dat)[:, :, 0] < 10)[..., None]
    a = np.where(m, a * (1 + 0.035 * noise[..., None]), a)
    col = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # soften height so the bump reads as rounded copper under mask
    dat = dat.filter(ImageFilter.GaussianBlur(1.2))
    col.save(os.path.join(TEX, "pcb_color.png"))
    dat.save(os.path.join(TEX, "pcb_data.png"))
    print("pcb textures written")


def gen_screens():
    """Monitor-screen textures: a simplified view of the concept HMI demo (same board
    images, same scripted flags and verdicts as presentation/js/hmi-data.js)."""
    import demo_flags as DF
    os.makedirs(TEX, exist_ok=True)
    SW, SH = 1600, 900
    C = dict(bg="#0D1620", bar="#152331", line="#26394B", fog="#E6EEF5", mut="#8FA3B5",
             false="#4FD6A0", defect="#FF6B57", unsure="#FFB238", aoi="#FFE27A")
    tops = {k: Image.open(os.path.join(RENDERS, f"board_{k}_top.png")).convert("RGBA")
            for k in ("good", "defect")}

    def base():
        im = Image.new("RGB", (SW, SH), U.hexrgb(C["bg"]))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, SW, 74], fill=U.hexrgb(C["bar"]))
        d.rectangle([36, 28, 54, 46], fill=U.hexrgb(C["aoi"]))
        U.draw_tracked(d, (74, 20), "AOI REVIEW  /  AI DOUBLE-CHECK", U.font("mono", 32, 600),
                       U.hexrgb(C["fog"]), 0.06)
        U.draw_tracked(d, (1236, 22), "LINE 1  PILOT", U.font("mono", 28, 500), U.hexrgb(C["mut"]), 0.08)
        return im, d

    im, d = base()
    U.draw_tracked(d, (520, 420), "WAITING FOR NEXT BOARD", U.font("mono", 44, 500), U.hexrgb(C["mut"]), 0.08)
    im.save(os.path.join(TEX, "screen_idle.png"))

    for key, bid in (("a", "01"), ("b", "02")):
        b = DF.BOARDS[bid]
        top = tops[b["top"]]
        im, d = base()
        iw = 1060
        ih = int(top.height * iw / top.width)
        ox, oy = 40, 112
        bg = Image.new("RGB", (iw, ih), U.hexrgb("#070D13"))
        bg.paste(top.resize((iw, ih), Image.LANCZOS), (0, 0), top.resize((iw, ih), Image.LANCZOS))
        im.paste(bg, (ox, oy))
        d.rectangle([ox - 2, oy - 2, ox + iw + 1, oy + ih + 1], outline=U.hexrgb(C["line"]), width=2)
        fnum = U.font("mono", 24, 700)
        for f in b["flags"]:
            u0, v0 = DF.uv(f["x"] - f["w"] / 2, f["y"] + f["h"] / 2)
            u1, v1 = DF.uv(f["x"] + f["w"] / 2, f["y"] - f["h"] / 2)
            box = [ox + u0 * iw, oy + v0 * ih, ox + u1 * iw, oy + v1 * ih]
            col = U.hexrgb(C[f["verdict"]])
            d.rectangle(box, outline=col, width=5)
            d.rectangle([box[0], box[1] - 30, box[0] + 30, box[1]], fill=col)
            d.text((box[0] + 7, box[1] - 30), str(f["id"]), font=fnum, fill=U.hexrgb(C["bg"]))
        x0 = 1136
        U.draw_tracked(d, (x0, 112), "BOARD " + bid, U.font("mono", 40, 700), U.hexrgb(C["fog"]), 0.06)
        U.draw_tracked(d, (x0, 170), f"AOI FLAGS  {len(b['flags'])}", U.font("mono", 26, 500), U.hexrgb(C["mut"]), 0.06)
        frow = U.font("mono", 26, 600)
        for i, f in enumerate(b["flags"]):
            y = 226 + i * 56
            col = U.hexrgb(C[f["verdict"]])
            d.rectangle([x0, y, x0 + 26, y + 26], fill=col)
            d.text((x0 + 40, y - 3), f"{f['id']}  {f['cls'].upper()}", font=frow, fill=U.hexrgb(C["fog"]))
        to_review = sum(1 for f in b["flags"] if f["verdict"] != "false")
        col = U.hexrgb(C["defect"] if to_review else C["false"])
        d.rectangle([x0, 700, SW - 40, 800], fill=col)
        label = "TO INSPECTOR" if to_review else "BACK TO LINE"
        U.draw_tracked(d, (x0 + 26, 728), label, U.font("mono", 40, 700), U.hexrgb(C["bg"]), 0.06)
        im.save(os.path.join(TEX, f"screen_{key}.png"))
    print("screen textures written")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "pcb"
    if what == "pcb":
        gen_pcb()
    elif what == "screens":
        gen_screens()
