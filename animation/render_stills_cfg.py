# Executed inside render_blender.py (modes "stills" / "closeups"); shares its globals:
# bpy, os, json, math, Vector, world_to_camera_view, T, L, MAIN, RENDERS, argv, mode,
# render_to, set_jpg, set_png, BT.
# Hero stills: no overlays, no text. Close-ups: square, neutral studio light.

os.makedirs(RENDERS, exist_ok=True)
META_PATH = os.path.join(RENDERS, "renders_meta.json")
meta = json.load(open(META_PATH)) if os.path.exists(META_PATH) else {}


def cam_setup(scene, name, loc, target, lens, shift=(0.0, 0.0), fstop=None, focus=None):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_start = 0.005
    cd.clip_end = 200
    cd.shift_x, cd.shift_y = shift
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, cd)
        scene.collection.objects.link(ob)
    ob.animation_data_clear()
    ob.constraints.clear()
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = fstop is not None
    if fstop is not None:
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    scene.camera = ob
    return ob


def px_of(scene, cam, p):
    for vl in scene.view_layers:
        vl.update()
    co = world_to_camera_view(scene, cam, Vector(p))
    rx = scene.render.resolution_x * scene.render.resolution_percentage / 100
    ry = scene.render.resolution_y * scene.render.resolution_percentage / 100
    return round(co.x * rx, 1), round((1 - co.y) * ry, 1)


def hide(names, state=True):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            o.hide_render = state


def hide_prefix(prefix, state=True):
    for o in bpy.data.objects:
        if o.name.startswith(prefix):
            o.hide_render = state


sel = [a for a in argv[1:] if not a.startswith("--")]


def ring_level(k):
    """Set ring light explicitly (the macro still clears its animation)."""
    rl_ = bpy.data.objects["RingLight"]
    rl_.data.animation_data_clear()
    rl_.data.energy = 6 + 70 * k
    nt_ = bpy.data.materials["RingDiffuser"].node_tree
    nt_.animation_data_clear()
    nt_.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6 + 7.0 * k
    bpy.data.objects["StationFill"].data.energy = 25
MACRO_KEY, MACRO_RIM, MACRO_SPEC, MACRO_FSTOP = 45.0, 30.0, 12.0, 5.6
QUICK = "--quick" in argv

if mode == "stills":
    sc = MAIN
    sc.render.resolution_x, sc.render.resolution_y = 2400, 1350
    sc.eevee.taa_render_samples = 128
    if QUICK:
        sc.render.resolution_percentage = 40
        sc.eevee.taa_render_samples = 24
    set_jpg(sc, 93)
    jobs = sel or ["hero_macro_defect", "hero_station", "closing_wide"]

    if "hero_macro_defect" in jobs:
        # board B inside the (dark) inspection hood; ring light off, low raking key from the
        # right so the left ~40% falls into navy shadow; solder bridge = focal point.
        sc.frame_set(T.frame_of(19.8))
        rl = bpy.data.objects["RingLight"]
        rl.data.animation_data_clear()
        rl.data.energy = 0.0
        dmat = bpy.data.materials["RingDiffuser"]
        dmat.node_tree.animation_data_clear()
        dmat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
        bpy.data.objects["StationFill"].data.energy = 0.0
        saved_e = {}
        for nm in ("Key", "Rim", "Fill", "Top"):
            o = bpy.data.objects[nm]
            saved_e[nm] = o.data.energy
            o.data.energy *= 0.16
        bpy.data.materials["SolderBridge"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.2
        dx, dy = L.defect_center()
        b = bpy.data.objects["BoardB"].matrix_world.translation
        p = Vector((b.x + dx, b.y + dy, b.z + L.BOARD_T + 0.004))
        added = []

        def spot(name, off, energy, size_deg, color, blend=0.7, radius=0.02):
            ld = bpy.data.lights.new(name, "SPOT")
            ld.energy = energy
            ld.spot_size = math.radians(size_deg)
            ld.spot_blend = blend
            ld.shadow_soft_size = radius
            ld.color = color
            ld.use_contact_shadow = True
            ld.contact_shadow_distance = 0.02
            ob = bpy.data.objects.new(name, ld)
            sc.collection.objects.link(ob)
            ob.location = p + Vector(off)
            ob.rotation_euler = (p - ob.location).to_track_quat("-Z", "Y").to_euler()
            added.append(ob)

        spot("MacroKey", (0.6, -0.42, 0.2), MACRO_KEY, 26, (1.0, 0.95, 0.88), 1.0, 0.08)
        spot("MacroRim", (0.1, 0.7, 0.2), MACRO_RIM, 16, (0.62, 0.78, 1.0), 1.0, 0.05)
        spot("MacroSpec", (-0.2, -0.5, 0.28), MACRO_SPEC, 5, (1.0, 1.0, 1.0), 1.0, 0.06)
        cam = cam_setup(sc, "StillCam", (p.x - 0.32, p.y - 0.78, p.z + 0.36), (p.x - 0.075, p.y + 0.015, p.z),
                        lens=100, shift=(0.0, 0.0), fstop=MACRO_FSTOP, focus=p)
        render_to(sc, os.path.join(RENDERS, "hero_macro_defect.jpg"))
        meta["hero_macro_defect.jpg"] = {"size": [2400, 1350], "defect_centre_px": px_of(sc, cam, p),
                                         "note": "pixel position of the solder-bridge centre"}
        for ob in added:
            bpy.data.objects.remove(ob)
        for nm, e in saved_e.items():
            bpy.data.objects[nm].data.energy = e

    if "hero_station" in jobs:
        sc.frame_set(T.frame_of(10.4))
        ring_level(1.0)
        hide(["BoardB"] + [o.name for o in bpy.data.objects if o.name.startswith("BoardB_")])
        hide_prefix("Mon_")
        cam_setup(sc, "StillCam", (-2.9, -5.6, 2.12), (-1.0, 0.1, 1.48), lens=38, shift=(0.0, 0.0),
                  fstop=8.0, focus=(0.0, 0.0, 1.1))
        render_to(sc, os.path.join(RENDERS, "hero_station.jpg"))
        hide(["BoardB"] + [o.name for o in bpy.data.objects if o.name.startswith("BoardB_")], False)
        hide_prefix("Mon_", False)

    if "closing_wide" in jobs:
        sc.frame_set(T.frame_of(34.0))
        ring_level(0.15)
        cam_setup(sc, "StillCam", (-2.2, -12.5, 6.4), (3.2, 0.0, 0.9), lens=30, shift=(-0.17, 0.02),
                  fstop=None)
        render_to(sc, os.path.join(RENDERS, "closing_wide.jpg"))

elif mode == "closeups":
    sc = bpy.data.scenes["Tops"]
    sc.render.resolution_x, sc.render.resolution_y = 1200, 1200
    sc.render.film_transparent = False
    sc.eevee.taa_render_samples = 128
    set_jpg(sc, 93)
    u1 = L.comp("U1")
    r4 = L.comp("R4")
    c22 = L.comp("C22")
    a = L.qfp_lead_foot(u1, "S", 4)
    b_ = L.qfp_lead_foot(u1, "S", 5)
    bridge = ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2)
    VAR_Y, GOOD_Y = 6.0, 0.0
    tilt = math.radians(20)

    def closeup(fname, board_y, cx, cy, width):
        lens = 50
        dist = width / (36 / lens)
        tgt = Vector((cx, board_y + cy, L.BOARD_T + 0.004))
        loc = tgt + Vector((0, -math.sin(tilt) * dist, math.cos(tilt) * dist))
        cam = cam_setup(sc, "CloseCam", loc, tgt, lens=lens, fstop=16.0, focus=tgt)
        render_to(sc, os.path.join(RENDERS, fname))
        meta[fname] = {"size": [1200, 1200], "aoi_centre_px": px_of(sc, cam, tgt)}

    jobs = sel or ["missing", "shifted", "bridge", "ok"]
    if "missing" in jobs:
        closeup("defect_missing_component.jpg", VAR_Y, r4["x"], r4["y"], 0.2)
    if "shifted" in jobs:
        closeup("defect_shifted_component.jpg", VAR_Y, c22["x"] + 0.005, c22["y"] + 0.004, 0.2)
    if "bridge" in jobs:
        closeup("defect_solder_bridge.jpg", VAR_Y, bridge[0], bridge[1], 0.14)
    if "ok" in jobs:
        closeup("ok_reference_closeup.jpg", GOOD_Y, r4["x"], r4["y"], 0.2)

with open(META_PATH, "w") as fh:
    json.dump(meta, fh, indent=2)
print("META", json.dumps(meta))
