"""Scroll-film for the deck: one continuous camera journey through the inspection line.

The deck's scroll position scrubs through these frames (like the 'pear' scroll-story sites).
Usage (headless):
  blender -b pcb_inspection.blend -P render_journey.py -- keys  [OUTDIR]      # one test frame per key, 25 %
  blender -b pcb_inspection.blend -P render_journey.py -- frames START END [OUTDIR] [SAMPLES]
Journey keys below: (u 0..1, camera offset/location, target, lens, scene time s, f-stop or None).
"""
import bpy, os, sys, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as T  # noqa: E402
import pcb_layout as L  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
mode = argv[0] if argv else "keys"
N = 360                                  # frames in the journey
RES = (1600, 900)
MAIN = bpy.data.scenes["Main"]

# defect point on board B while it sits under the camera (t = 22 s)
MAIN.frame_set(T.frame_of(22.0))
dx, dy = L.defect_center()
b = bpy.data.objects["BoardB"].matrix_world.translation
P = Vector((b.x + dx, b.y + dy, b.z + L.BOARD_T + 0.004))


def rel(x, y, z):
    return tuple(P + Vector((x, y, z)))


KEYS = [
    # u     camera location            target                    lens  t     fstop
    (0.00, rel(-0.32, -0.78, 0.36), rel(-0.075, 0.015, 0.0),     100, 22.0, 5.6),
    (0.09, rel(-0.55, -1.35, 0.70), rel(-0.02, 0.0, 0.0),         70, 22.0, 8.0),
    (0.18, (-0.35, -2.7, 1.55),     (0.0, 0.0, 0.95),             35, 22.0, None),
    (0.30, (-2.9, -5.6, 2.12),      (-1.0, 0.1, 1.48),            38, 22.4, None),
    (0.42, (-3.0, -2.7, 2.0),       (-1.45, 0.6, 1.62),           42, 23.0, None),
    (0.55, (1.0, -4.8, 2.5),        (3.0, -0.6, 0.95),            36, 29.4, None),
    (0.67, (2.1, -4.5, 2.25),       (3.4, -1.4, 0.92),            42, 32.5, None),
    (0.80, (4.4, -4.4, 2.1),        (7.2, 0.0, 1.0),              36, 33.6, None),
    (1.00, (-2.2, -12.5, 6.4),      (3.2, 0.0, 0.9),              30, 34.6, None),
]


def smooth(k):
    return k * k * (3 - 2 * k)


def catmull(p0, p1, p2, p3, s):
    s2, s3 = s * s, s * s * s
    return 0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s2 + (-p0 + 3 * p1 - 3 * p2 + p3) * s3)


def sample(u):
    u = max(0.0, min(1.0, u))
    i = max(k for k in range(len(KEYS) - 1) if KEYS[k][0] <= u) if u < 1 else len(KEYS) - 2
    a, c = KEYS[i], KEYS[i + 1]
    s = smooth((u - a[0]) / (c[0] - a[0]))
    g = lambda j: KEYS[max(0, min(len(KEYS) - 1, j))]
    loc = catmull(*(Vector(g(j)[1]) for j in (i - 1, i, i + 1, i + 2)), s)
    tgt = catmull(*(Vector(g(j)[2]) for j in (i - 1, i, i + 1, i + 2)), s)
    lens = a[3] + (c[3] - a[3]) * s
    t = a[4] + (c[4] - a[4]) * s
    fa = a[5] or 22.0
    fc = c[5] or 22.0
    return loc, tgt, lens, t, fa + (fc - fa) * s, (a[5] is not None or c[5] is not None)


cd = bpy.data.cameras.new("JourneyCam")
cd.sensor_width = 36
cd.clip_start = 0.005
cd.clip_end = 200
cam = bpy.data.objects.new("JourneyCam", cd)
MAIN.collection.objects.link(cam)
MAIN.camera = cam
MAIN.render.resolution_x, MAIN.render.resolution_y = RES
MAIN.render.resolution_percentage = 100
s_ = MAIN.render.image_settings
s_.file_format = "JPEG"; s_.color_mode = "RGB"; s_.quality = 88


def setup(u):
    loc, tgt, lens, t, fstop, dof = sample(u)
    MAIN.frame_set(T.frame_of(t))
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.dof.use_dof = dof
    cd.dof.aperture_fstop = fstop
    cd.dof.focus_distance = (tgt - loc).length


if mode == "keys":
    out = os.path.abspath(argv[1]) if len(argv) > 1 else os.path.join(HERE, "journey_test")
    os.makedirs(out, exist_ok=True)
    MAIN.render.resolution_percentage = 30
    MAIN.eevee.taa_render_samples = 16
    us = [k[0] for k in KEYS] + [0.04, 0.14, 0.24, 0.36, 0.48, 0.61, 0.74, 0.9]
    for u in sorted(us):
        setup(u)
        MAIN.render.filepath = os.path.join(out, f"u_{u:.2f}.jpg")
        bpy.ops.render.render(write_still=True, scene=MAIN.name)
        print("KEY", u, flush=True)
elif mode == "frames":
    a, z = int(argv[1]), int(argv[2])
    out = os.path.abspath(argv[3]) if len(argv) > 3 else os.path.join(HERE, "journey_frames")
    MAIN.eevee.taa_render_samples = int(argv[4]) if len(argv) > 4 else 32
    os.makedirs(out, exist_ok=True)
    for f in range(a, z + 1):
        p = os.path.join(out, f"j_{f:04d}.jpg")
        if os.path.exists(p) and os.path.getsize(p) > 0:
            continue
        setup((f - 1) / (N - 1))
        MAIN.render.filepath = p
        bpy.ops.render.render(write_still=True, scene=MAIN.name)
        print("FRAME", f, flush=True)
