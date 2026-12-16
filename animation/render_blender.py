"""Blender-side render tasks. Usage (headless):

  blender -b pcb_inspection.blend -P render_blender.py -- tops
  blender -b pcb_inspection.blend -P render_blender.py -- anchors
  blender -b pcb_inspection.blend -P render_blender.py -- frames START END [SAMPLES]
  blender -b pcb_inspection.blend -P render_blender.py -- test OUTDIR F1 F2 ...
  blender -b pcb_inspection.blend -P render_blender.py -- stills [NAME ...]
  blender -b pcb_inspection.blend -P render_blender.py -- closeups
  blender -b pcb_inspection.blend -P render_blender.py -- demo      (HMI demo boards + flag close-ups)
"""
import bpy
import json
import math
import os
import sys
import time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as T  # noqa: E402
import pcb_layout as L  # noqa: E402

ROOT = os.path.dirname(HERE)
RENDERS = os.path.join(ROOT, "assets", "renders")
FRAMES = os.path.join(HERE, "frames")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
mode = argv[0] if argv else "test"
MAIN = bpy.data.scenes["Main"]
BT = T.BELT_TOP


def render_to(scene, path, still=True):
    scene.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=still, scene=scene.name)
    print(f"RENDERED {path} in {time.time() - t0:.1f}s", flush=True)


def set_png(scene, rgba=False):
    s = scene.render.image_settings
    s.file_format = "PNG"
    s.color_mode = "RGBA" if rgba else "RGB"
    s.color_depth = "8"
    s.compression = 15


def set_jpg(scene, q=92):
    s = scene.render.image_settings
    s.file_format = "JPEG"
    s.color_mode = "RGB"
    s.quality = q


if mode == "tops":
    os.makedirs(RENDERS, exist_ok=True)
    sc = bpy.data.scenes["Tops"]
    set_png(sc, rgba=True)
    cam = sc.camera
    for name, y in (("good", 0.0), ("defect", 3.0)):
        cam.location = (0, y, 5)
        render_to(sc, os.path.join(RENDERS, f"board_{name}_top.png"))

elif mode == "demo":
    # Top-down "AOI camera" images for the concept HMI demo: both boards at 2x, plus an
    # orthographic close-up of every scripted flag (demo_flags.py). RGBA PNG; the
    # system-Python step build_demo_assets.py composites and exports JPEGs.
    import demo_flags as DF
    out = os.path.join(HERE, "demo_raw")
    os.makedirs(out, exist_ok=True)
    sc = bpy.data.scenes["Tops"]
    set_png(sc, rgba=True)
    cam = sc.camera
    rx0, ry0, os0 = sc.render.resolution_x, sc.render.resolution_y, cam.data.ortho_scale
    sc.render.resolution_x, sc.render.resolution_y = 3328, 2080
    sc.eevee.taa_render_samples = 128
    for key, y in DF.TOP_Y.items():
        cam.location = (0, y, 5)
        cam.data.ortho_scale = os0
        render_to(sc, os.path.join(out, f"top_{key}.png"))
    sc.render.resolution_x, sc.render.resolution_y = 720, 720
    for bid, b in DF.BOARDS.items():
        y0 = DF.TOP_Y[b["top"]]
        for f in b["flags"]:
            cam.location = (f["x"], y0 + f["y"], 5)
            cam.data.ortho_scale = max(f["w"], f["h"]) * 1.4
            render_to(sc, os.path.join(out, f"b{bid}_f{f['id']}.png"))
    sc.render.resolution_x, sc.render.resolution_y = rx0, ry0
    cam.data.ortho_scale = os0
    cam.location = (0, 0, 5)

elif mode == "anchors":
    sc = MAIN
    cam = sc.camera
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    anchors = [o for o in bpy.data.objects if o.name.startswith("anc_") and o.users_scene
               and sc in o.users_scene]
    data = {"fps": T.FPS, "res": [rx, ry], "frames": {}}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        fr = {}
        for o in anchors:
            p = o.matrix_world.translation
            co = world_to_camera_view(sc, cam, p)
            fr[o.name] = [round(co.x * rx, 2), round((1 - co.y) * ry, 2), round(co.z, 3)]
        data["frames"][f] = fr
    with open(os.path.join(HERE, "anchors.json"), "w") as fh:
        json.dump(data, fh)
    print("ANCHORS", len(anchors), "objects", sc.frame_end, "frames")

elif mode == "frames":
    start, end = int(argv[1]), int(argv[2])
    if len(argv) > 3:
        MAIN.eevee.taa_render_samples = int(argv[3])
    os.makedirs(FRAMES, exist_ok=True)
    set_png(MAIN)
    for f in range(start, end + 1):
        out = os.path.join(FRAMES, f"f_{f:04d}.png")
        if os.path.exists(out) and os.path.getsize(out) > 0:
            continue
        MAIN.frame_set(f)
        render_to(MAIN, out)

elif mode == "test":
    outdir = argv[1]
    os.makedirs(outdir, exist_ok=True)
    set_jpg(MAIN, 90)
    MAIN.eevee.taa_render_samples = 24
    for fs in argv[2:]:
        f = int(fs)
        MAIN.frame_set(f)
        render_to(MAIN, os.path.join(outdir, f"test_{f:04d}.jpg"))

elif mode in ("stills", "closeups"):
    exec(open(os.path.join(HERE, "render_stills_cfg.py"), encoding="utf-8").read())
