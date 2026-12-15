"""Procedural PCB layout shared by the texture generator (Pillow) and the Blender
builder (bpy). Pure Python, deterministic.

Board-local coordinates: x in [-0.8, 0.8], y in [-0.5, 0.5] (units), origin = board
centre, +y = "north" (away from viewer in the iso shot). Rotation in degrees (0/90).
"""
import math

BOARD_L, BOARD_W, BOARD_T = 1.6, 1.0, 0.016

# --- component parameter sets --------------------------------------------------------
QFP = dict(body=0.24, n=16, pitch=0.0125, lead_len=0.042, lead_w=0.0062, h=0.028)
SOIC = dict(bx=0.205, by=0.08, n=8, pitch=0.025, lead_len=0.03, lead_w=0.009, h=0.03)
TSSOP = dict(bx=0.13, by=0.068, n=10, pitch=0.012, lead_len=0.024, lead_w=0.0055, h=0.02)
QFN = dict(body=0.14, n=10, pitch=0.011, h=0.017)
SOT23 = dict(bx=0.058, by=0.032, h=0.02, lead_len=0.016, lead_w=0.008)
CHIP_R = dict(lx=0.04, ly=0.024, h=0.011, cap=0.008)
CHIP_C = dict(lx=0.04, ly=0.024, h=0.019, cap=0.008)
CHIP_S = dict(lx=0.03, ly=0.016, h=0.01, cap=0.006)   # small 0603-ish
ELEC = dict(r=0.046, h=0.095, base=0.1)
XTAL = dict(bx=0.115, by=0.048, h=0.034)
IND = dict(b=0.105, h=0.052)
HEADER = dict(n=8, pitch=0.05, bx=0.43, by=0.115, h=0.075)

# --- the layout ----------------------------------------------------------------------
COMPONENTS = []


def add(kind, ref, x, y, rot=0, **kw):
    COMPONENTS.append(dict(kind=kind, ref=ref, x=x, y=y, rot=rot, **kw))


add("qfp", "U1", 0.02, 0.08)
add("soic", "U2", -0.47, 0.29)
add("tssop", "U3", -0.47, 0.03)
add("qfn", "U4", 0.45, 0.29)
add("xtal", "Y1", 0.43, 0.06)
add("sot23", "Q1", 0.34, -0.13)
add("sot23", "Q2", 0.45, -0.13)
add("elec", "C1", -0.64, -0.31)
add("elec", "C2", -0.51, -0.31)
add("ind", "L1", -0.36, -0.31)
add("header", "J1", 0.685, -0.02, rot=90)

# decoupling caps around U1
for i, (x, y, r) in enumerate([(-0.17, 0.27, 0), (0.21, 0.27, 0)]):
    add("chip_c", f"C{10 + i}", x, y, rot=r)
# resistor row below U1
for i in range(8):
    add("chip_r", f"R{1 + i}", -0.15 + i * 0.046, -0.235, rot=90)
# cap row below that
for i in range(6):
    add("chip_c", f"C{20 + i}", -0.12 + i * 0.058, -0.355, rot=0)
# resistors near U2
for i in range(5):
    add("chip_r", f"R{20 + i}", -0.64 + i * 0.045, 0.435, rot=90)
# small caps near U3 / U2
for i, (x, y, r) in enumerate([(-0.68, 0.03, 90), (-0.68, -0.08, 90), (-0.66, 0.15, 0),
                               (-0.56, 0.15, 0), (-0.29, 0.31, 90)]):
    add("chip_s", f"C{30 + i}", x, y, rot=r)
# passives around U4 / Y1 / Q
for i, (x, y, r) in enumerate([(0.33, 0.41, 0), (0.57, 0.41, 0), (0.33, 0.19, 90),
                               (0.33, 0.06, 90), (0.53, 0.06, 90), (0.34, -0.23, 0),
                               (0.45, -0.23, 0), (0.30, -0.40, 0), (0.42, -0.40, 0),
                               (0.54, -0.40, 0)]):
    add("chip_s" if i % 2 else "chip_r", f"R{40 + i}", x, y, rot=r)

# Defect on board 2: solder bridge across three adjacent leads on U1's south side.
DEFECT = dict(ref="U1", side="S", leads=(9, 10, 11))

MOUNT_HOLES = [(-0.73, 0.43), (0.73, 0.43), (-0.73, -0.43), (0.73, -0.43)]
FIDUCIALS = [(-0.74, 0.30), (0.60, -0.455), (-0.22, -0.455)]


# --- geometry helpers ------------------------------------------------------------------
def rot2(x, y, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def _rect(cx, cy, w, h):
    return (cx, cy, w, h)


def local_pads(c):
    """Pads in component-local coords (before rotation): list of (cx, cy, w, h)."""
    k = c["kind"]
    pads = []
    if k == "qfp":
        p = QFP
        half = p["body"] / 2
        for side in "NESW":
            for i in range(p["n"]):
                o = (i - (p["n"] - 1) / 2) * p["pitch"]
                d = half + p["lead_len"] * 0.62
                pl, pw = p["lead_len"] * 0.72, p["lead_w"] * 1.45
                if side == "S":
                    pads.append(_rect(o, -d, pw, pl))
                elif side == "N":
                    pads.append(_rect(-o, d, pw, pl))
                elif side == "E":
                    pads.append(_rect(d, o, pl, pw))
                else:
                    pads.append(_rect(-d, -o, pl, pw))
    elif k in ("soic", "tssop"):
        p = SOIC if k == "soic" else TSSOP
        for sgn in (-1, 1):
            for i in range(p["n"]):
                o = (i - (p["n"] - 1) / 2) * p["pitch"]
                d = p["by"] / 2 + p["lead_len"] * 0.6
                pads.append(_rect(o, sgn * d, p["lead_w"] * 1.5, p["lead_len"] * 0.8))
    elif k == "qfn":
        p = QFN
        half = p["body"] / 2
        for side in range(4):
            for i in range(p["n"]):
                o = (i - (p["n"] - 1) / 2) * p["pitch"]
                x, y = rot2(o, -(half + 0.004), side * 90)
                w, h = (0.006, 0.018) if side % 2 == 0 else (0.018, 0.006)
                pads.append(_rect(x, y, w, h))
    elif k == "sot23":
        p = SOT23
        d = p["by"] / 2 + p["lead_len"] * 0.55
        pads += [_rect(-0.019, -d, 0.014, 0.018), _rect(0.019, -d, 0.014, 0.018),
                 _rect(0.0, d, 0.014, 0.018)]
    elif k in ("chip_r", "chip_c", "chip_s"):
        p = {"chip_r": CHIP_R, "chip_c": CHIP_C, "chip_s": CHIP_S}[k]
        for sgn in (-1, 1):
            pads.append(_rect(sgn * (p["lx"] / 2 - p["cap"] / 2 + 0.002), 0,
                              p["cap"] * 1.7, p["ly"] * 1.15))
    elif k == "elec":
        p = ELEC
        pads += [_rect(0, p["base"] / 2 + 0.008, 0.03, 0.04), _rect(0, -p["base"] / 2 - 0.008, 0.03, 0.04)]
    elif k == "xtal":
        p = XTAL
        pads += [_rect(-p["bx"] / 2 + 0.012, 0, 0.032, 0.05), _rect(p["bx"] / 2 - 0.012, 0, 0.032, 0.05)]
    elif k == "ind":
        p = IND
        pads += [_rect(-p["b"] / 2 + 0.015, 0, 0.03, 0.08), _rect(p["b"] / 2 - 0.015, 0, 0.03, 0.08)]
    elif k == "header":
        p = HEADER
        for row in (-1, 1):
            for i in range(p["n"]):
                o = (i - (p["n"] - 1) / 2) * p["pitch"]
                pads.append(_rect(o, row * 0.025, 0.028, 0.028))
    return pads


def world_rect(c, r):
    cx, cy, w, h = r
    x, y = rot2(cx, cy, c["rot"])
    if c["rot"] % 180 == 90:
        w, h = h, w
    return (c["x"] + x, c["y"] + y, w, h)


def footprint_extent(c):
    """Half extents (local) of the body for silkscreen outline."""
    k = c["kind"]
    if k == "qfp":
        return QFP["body"] / 2 + 0.012, QFP["body"] / 2 + 0.012
    if k == "soic":
        return SOIC["bx"] / 2 + 0.008, SOIC["by"] / 2 + 0.004
    if k == "tssop":
        return TSSOP["bx"] / 2 + 0.008, TSSOP["by"] / 2 + 0.003
    if k == "qfn":
        return QFN["body"] / 2 + 0.016, QFN["body"] / 2 + 0.016
    if k == "sot23":
        return SOT23["bx"] / 2 + 0.008, SOT23["by"] / 2 + 0.026
    if k in ("chip_r", "chip_c", "chip_s"):
        p = {"chip_r": CHIP_R, "chip_c": CHIP_C, "chip_s": CHIP_S}[k]
        return p["lx"] / 2 + 0.012, p["ly"] / 2 + 0.01
    if k == "elec":
        return ELEC["base"] / 2 + 0.008, ELEC["base"] / 2 + 0.03
    if k == "xtal":
        return XTAL["bx"] / 2 + 0.01, XTAL["by"] / 2 + 0.01
    if k == "ind":
        return IND["b"] / 2 + 0.01, IND["b"] / 2 + 0.01
    if k == "header":
        return HEADER["bx"] / 2 + 0.008, HEADER["by"] / 2 + 0.008
    return 0.02, 0.02


def all_pads():
    out = []
    for c in COMPONENTS:
        for r in local_pads(c):
            out.append((c, world_rect(c, r)))
    return out


def qfp_lead_foot(c, side, i):
    """World (board-local) position of a QFP lead foot centre."""
    p = QFP
    o = (i - (p["n"] - 1) / 2) * p["pitch"]
    d = p["body"] / 2 + p["lead_len"] * 0.62
    lx, ly = {"S": (o, -d), "N": (-o, d), "E": (d, o), "W": (-d, -o)}[side]
    x, y = rot2(lx, ly, c["rot"])
    return c["x"] + x, c["y"] + y


def comp(ref):
    for c in COMPONENTS:
        if c["ref"] == ref:
            return c
    raise KeyError(ref)


def defect_center():
    c = comp(DEFECT["ref"])
    pts = [qfp_lead_foot(c, DEFECT["side"], i) for i in DEFECT["leads"]]
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


# --- traces --------------------------------------------------------------------------
def _bundle(starts, first_dir, dist0, step, shift, run, width=0.006):
    """Parallel traces with a 45-degree jog. starts: list of (x, y) ordered across the
    bundle; first_dir: unit (dx, dy) axis direction of travel; shift: signed lateral
    offset after the jog; the trace that is 'ahead' in the shift direction jogs first."""
    dx, dy = first_dir
    lx, ly = -dy, dx  # lateral unit
    out = []
    # order: traces whose lateral coordinate is furthest in shift direction jog first
    lat = [(s[0] * lx + s[1] * ly) for s in starts]
    order = sorted(range(len(starts)), key=lambda i: -lat[i] * (1 if shift > 0 else -1))
    for rank, i in enumerate(order):
        x, y = starts[i]
        d = dist0 + rank * step
        p1 = (x + dx * d, y + dy * d)
        a = abs(shift)
        sg = 1 if shift > 0 else -1
        p2 = (p1[0] + dx * a + lx * a * sg, p1[1] + dy * a + ly * a * sg)
        p3 = (p2[0] + dx * (run - rank * step), p2[1] + dy * (run - rank * step))
        out.append(([(x, y), p1, p2, p3], width))
    return out


def traces():
    """Return (polylines, vias). polylines: list of (points, width)."""
    lines, vias = [], []
    u1 = comp("U1")
    n = QFP["n"]
    # West side of U1 -> TSSOP U3 east area
    st = [qfp_lead_foot(u1, "W", i) for i in range(2, 12)]
    for pts, w in _bundle(st, (-1, 0), 0.02, 0.009, -0.06, 0.12):
        lines.append((pts, w))
        vias.append(pts[-1])
    # North side of U1 -> up then right towards U4
    st = [qfp_lead_foot(u1, "N", i) for i in range(1, 9)]
    for pts, w in _bundle(st, (0, 1), 0.015, 0.008, -0.07, 0.03):
        lines.append((pts, w))
        vias.append(pts[-1])
    st = [qfp_lead_foot(u1, "N", i) for i in range(10, 15)]
    for pts, w in _bundle(st, (0, 1), 0.02, 0.008, 0.05, 0.03):
        lines.append((pts, w))
        vias.append(pts[-1])
    # East side of U1 -> header J1
    st = [qfp_lead_foot(u1, "E", i) for i in range(3, 13)]
    for pts, w in _bundle(st, (1, 0), 0.02, 0.008, -0.05, 0.07):
        lines.append((pts, w))
        vias.append(pts[-1])
    # South side of U1 -> resistor row
    st = [qfp_lead_foot(u1, "S", i) for i in range(0, 16, 2)]
    for k, (pts, w) in enumerate(_bundle(st, (0, -1), 0.015, 0.006, 0.0001, 0.04)):
        lines.append((pts, w))
    # U2 / U3 vertical bus
    u2, u3 = comp("U2"), comp("U3")
    for i in range(6):
        x = u2["x"] - 0.06 + i * 0.025
        lines.append(([(x, u2["y"] - SOIC["by"] / 2 - 0.03), (x, u3["y"] + 0.07)], 0.006))
    # power traces (wider) from electrolytics
    for c in ("C1", "C2"):
        e = comp(c)
        lines.append(([(e["x"], e["y"] + 0.07), (e["x"], -0.12), (-0.25, -0.12),
                       (-0.16, -0.03)], 0.022))
    lines.append(([(-0.36, -0.27), (-0.36, -0.12)], 0.02))
    # header to Q1/Q2 and Y1
    lines.append(([(0.34, -0.1), (0.34, -0.03), (0.29, 0.02)], 0.008))
    lines.append(([(0.45, -0.1), (0.45, -0.03), (0.38, 0.0)], 0.008))
    lines.append(([(0.43, 0.09), (0.43, 0.2)], 0.008))
    # resistor row -> cap row
    for i in range(6):
        x = -0.12 + i * 0.058
        lines.append(([(x + 0.02, -0.26), (x + 0.02, -0.33)], 0.007))
    # ground stitching via field
    for i in range(9):
        for j in range(2):
            vias.append((-0.22 + i * 0.05, -0.44 + j * 0.022))
    for i in range(6):
        vias.append((0.3 + i * 0.05, 0.47))
    for (x, y) in [(-0.27, 0.42), (-0.08, 0.40), (0.12, 0.42), (0.26, -0.03),
                   (-0.66, -0.13), (-0.58, -0.13), (0.56, 0.16), (0.58, -0.3)]:
        vias.append((x, y))
    return lines, vias
