"""Station-to-station dolly along the inspection line, for the deck's 'line' mode.

The camera starts at the head of the line and travels to a series of stops (stations).
The deck plays the frames between two stops when the speaker moves on, stops, and pops out
that station's slides. Stop k is frame k*SEG+1.
Usage (headless):
  blender -b pcb_inspection.blend -P render_line.py -- keys  OUTDIR
  blender -b pcb_inspection.blend -P render_line.py -- frames START END OUTDIR [SAMPLES]
"""
import bpy, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as T  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
mode = argv[0] if argv else "keys"
SEG = 60                    # frames per travel segment (2 s at 30 fps)
RES = (1600, 900)
MAIN = bpy.data.scenes["Main"]

# stops: camera location, look-at target, lens, scene time (s) — boards move along with us
STOPS = [
    ((-11.6, -5.6, 2.5), (-8.4, 0.0, 0.95), 30, 0.0),     # 0 head of the line (title)
    ((-7.2, -4.7, 2.0), (-4.8, 0.0, 1.0), 33, 2.2),       # 1 boards coming in (opening)
    ((-3.3, -4.5, 2.05), (-1.1, 0.25, 1.2), 33, 12.0),    # 2 inspection machine + monitor (problem)
    ((-0.9, -3.5, 1.95), (0.5, 0.15, 1.2), 31, 19.7),     # 3 inside the station, ring light on (solution)
    ((1.7, -4.7, 2.15), (3.7, -1.0, 0.95), 35, 32.6),     # 4 manual-review tray with the flagged board (benefits)
    ((5.2, -5.4, 2.35), (7.7, 0.0, 1.0), 32, 34.4),       # 5 QA gate and next stage (conclusion)
    ((1.6, -13.0, 6.2), (2.8, 0.0, 0.9), 28, 35.0),       # 6 pull up: the whole line (thank you)
]
N = SEG * (len(STOPS) - 1) + 1


def smooth(k):
    return k * k * (3 - 2 * k)


def catmull(p0, p1, p2, p3, s):
    s2, s3 = s * s, s * s * s
    return 0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s2 + (-p0 + 3 * p1 - 3 * p2 + p3) * s3)


def sample(f):
    """frame f (1-based) -> camera loc, target, lens, scene time"""
    q = (f - 1) / SEG
    i = min(int(q), len(STOPS) - 2)
    s = smooth(q - i)
    g = lambda j: STOPS[max(0, min(len(STOPS) - 1, j))]
    loc = catmull(*[Vector(g(j)[0]) for j in (i - 1, i, i + 1, i + 2)], s)
    tgt = catmull(*[Vector(g(j)[1]) for j in (i - 1, i, i + 1, i + 2)], s)
    a, c = STOPS[i], STOPS[i + 1]
    return loc, tgt, a[2] + (c[2] - a[2]) * s, a[3] + (c[3] - a[3]) * s


cd = bpy.data.cameras.new("LineCam")
cd.sensor_width = 36
cd.clip_start = 0.02
cd.clip_end = 300
cd.dof.use_dof = False
cam = bpy.data.objects.new("LineCam", cd)
MAIN.collection.objects.link(cam)
MAIN.camera = cam
MAIN.render.resolution_x, MAIN.render.resolution_y = RES
MAIN.render.resolution_percentage = 100
st = MAIN.render.image_settings
st.file_format = "JPEG"; st.color_mode = "RGB"; st.quality = 88


def setup(f):
    loc, tgt, lens, t = sample(f)
    MAIN.frame_set(T.frame_of(t))
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens


def render(path):
    MAIN.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=MAIN.name)


if mode == "keys":
    out = os.path.abspath(argv[1]) if len(argv) > 1 else os.path.join(HERE, "line_test")
    os.makedirs(out, exist_ok=True)
    MAIN.render.resolution_percentage = 30
    MAIN.eevee.taa_render_samples = 16
    for k in range(len(STOPS)):
        f = k * SEG + 1
        setup(f); render(os.path.join(out, f"stop_{k}.jpg")); print("KEY", k, flush=True)
        if k < len(STOPS) - 1:
            setup(f + SEG // 2); render(os.path.join(out, f"stop_{k}_mid.jpg"))
elif mode == "frames":
    a, z = int(argv[1]), int(argv[2])
    out = os.path.abspath(argv[3])
    MAIN.eevee.taa_render_samples = int(argv[4]) if len(argv) > 4 else 32
    os.makedirs(out, exist_ok=True)
    for f in range(a, min(z, N) + 1):
        p = os.path.join(out, f"l_{f:04d}.jpg")
        if os.path.exists(p) and os.path.getsize(p) > 0:
            continue
        setup(f); render(p); print("FRAME", f, flush=True)
