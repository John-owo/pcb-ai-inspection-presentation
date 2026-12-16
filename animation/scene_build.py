"""Procedural Blender scene for the PCB inspection concept animation.

Run headless (Blender 4.0):
  blender -b -P scene_build.py
Writes animation/pcb_inspection.blend. Everything (geometry, materials, lights, cameras,
animation) is generated here; timings come from timeline.py, PCB layout from
pcb_layout.py, PCB artwork textures from textures/ (gen_textures.py).

Concept scene only: a PROPOSED pilot workflow, not a model of a real machine.
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcb_layout as L  # noqa: E402
import timeline as T  # noqa: E402

TEX = os.path.join(HERE, "textures")
BT = T.BELT_TOP
BELT_W = 1.2
FRAME_Y = BELT_W / 2 + 0.035  # centre of side-frame extrusion


# =====================================================================================
# helpers
# =====================================================================================
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


MATS = {}


def mat(name, color="#808080", metallic=0.0, rough=0.5, emit=None, estr=0.0, coat=0.0,
        spec=0.5, aniso=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(color), 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if aniso:
        b.inputs["Anisotropic"].default_value = aniso
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(emit), 1)
        b.inputs["Emission Strength"].default_value = estr
    else:
        b.inputs["Emission Strength"].default_value = 0.0
    MATS[name] = m
    return m


def add_noise_bump(m, scale=400.0, strength=0.08, distance=0.002):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 4
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])


def faces_of(verts):
    fs = set()
    for v in verts:
        fs.update(v.link_faces)
    return fs


def edges_of(verts):
    es = set()
    for v in verts:
        es.update(v.link_edges)
    return list(es)


def bm_box(bm, center, size, mi=0, rot=None, bevel=0.0, segs=2):
    m = Matrix.Translation(center)
    if rot is not None:
        m = m @ rot
    m = m @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    vs = r["verts"]
    for f in faces_of(vs):
        f.material_index = mi
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=edges_of(vs), offset=bevel, segments=segs, affect="EDGES",
                        profile=0.5, clamp_overlap=True)
    return vs


def bm_cyl(bm, center, r, depth, mi=0, axis="Z", segs=32, r2=None):
    m = Matrix.Translation(center)
    if axis == "X":
        m = m @ Matrix.Rotation(math.pi / 2, 4, "Y")
    elif axis == "Y":
        m = m @ Matrix.Rotation(math.pi / 2, 4, "X")
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r,
                                radius2=r if r2 is None else r2, depth=depth, matrix=m)
    for f in faces_of(res["verts"]):
        f.material_index = mi
    return res["verts"]


def mesh_obj(name, bm, mats, coll, smooth=False, angle=35, loc=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.radians(angle)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def box_obj(name, center, size, m, coll, bevel=0.0, segs=3, parent=None):
    """Simple box object with a bevel modifier (nice highlights on edges)."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0), size)
    ob = mesh_obj(name, bm, [m], coll, smooth=True, angle=30, loc=center, parent=parent)
    if bevel > 0:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = segs
        md.limit_method = "ANGLE"
        md.harden_normals = True
    return ob


def empty(name, loc, coll, parent=None, size=0.1):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    coll.objects.link(e)
    if parent:
        e.parent = parent
    return e


def new_coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)  # smootherstep


def interp(keys, t):
    """keys: list of (t, value-tuple). Eased per segment; returns tuple."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            return tuple(a + (b - a) * u for a, b in zip(v0, v1))
    return keys[-1][1]


def set_linear(ob):
    ad = ob.animation_data if hasattr(ob, "animation_data") else None
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


# =====================================================================================
# scene reset + settings
# =====================================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Main"
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = T.RES
scene.render.resolution_percentage = 100
scene.render.fps = T.FPS
scene.frame_start = 1
scene.frame_end = T.frame_of(T.T_3D_END)
ee = scene.eevee
ee.taa_render_samples = 48
ee.use_ssr = True
ee.use_ssr_halfres = False
ee.ssr_quality = 0.5
ee.ssr_max_roughness = 0.5
ee.ssr_thickness = 0.1
ee.use_gtao = True
ee.gtao_distance = 0.25
ee.gtao_factor = 1.0
ee.use_bloom = True
ee.bloom_threshold = 1.2
ee.bloom_intensity = 0.025
ee.bloom_radius = 5.0
ee.use_soft_shadows = True
ee.shadow_cube_size = "2048"
ee.shadow_cascade_size = "2048"
ee.use_shadow_high_bitdepth = True
scene.render.film_transparent = False
scene.render.filter_size = 1.2
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    scene.view_settings.view_transform = "Filmic"
scene.view_settings.exposure = 0.0

world = bpy.data.worlds.new("NavyStudio")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
BG_HEX = "#07111C"
bg.inputs["Color"].default_value = (*srgb(BG_HEX), 1)
bg.inputs["Strength"].default_value = 1.0

C_ENV = new_coll("Env")
C_LINE = new_coll("Line")
C_STATION = new_coll("Station")
C_BOARDS = new_coll("Boards")
C_ANCH = new_coll("Anchors")
C_LIGHTS = new_coll("Lights")

# =====================================================================================
# materials
# =====================================================================================
M_ALU = mat("Aluminium", "#B9C0C8", metallic=1.0, rough=0.32, aniso=0.4)
M_ALU_DARK = mat("AluminiumDark", "#5E6873", metallic=1.0, rough=0.4)
M_STEEL = mat("Steel", "#C9CDD2", metallic=1.0, rough=0.2)
M_BELT = mat("Belt", "#262C33", rough=0.78)
add_noise_bump(M_BELT, scale=260, strength=0.15)
M_RUBBER = mat("Rubber", "#15191E", rough=0.85)
M_PAINT = mat("PaintLight", "#A9B2BB", rough=0.48)
M_PAINT_MID = mat("PaintMid", "#5F6C78", rough=0.45, coat=0.1)
M_GRAPHITE = mat("Graphite", "#1B2530", rough=0.55)
M_INTERIOR = mat("Interior", "#0E1822", rough=0.75)
M_SLOT = mat("Slot", "#0B0F13", rough=0.8)
M_TEAL_EMIT = mat("TealEmit", "#0B1A2A", emit="#2DD4BF", estr=2.0)
M_AMBER_PAINT = mat("AmberPaint", "#F5A524", rough=0.45, coat=0.2)
M_AMBER_EMIT = mat("AmberEmit", "#3A2A10", emit="#F5A524", estr=0.0)
M_WHITE_EMIT = mat("WhiteEmit", "#202428", emit="#E8EEF2", estr=1.5)
M_CAM_BODY = mat("CamBody", "#2C333B", metallic=0.7, rough=0.38)
M_LENS_GLASS = mat("LensGlass", "#05070A", rough=0.05, spec=1.0, coat=1.0)
M_RING_HOUSING = mat("RingHousing", "#16191D", metallic=0.5, rough=0.4)
M_RING_DIFF = mat("RingDiffuser", "#DDE6EE", rough=0.3, emit="#EAF4FF", estr=1.0)
M_BEZEL = mat("Bezel", "#14181D", rough=0.45)
M_STACK_TEAL = mat("StackTeal", "#0E3B36", rough=0.2, emit="#2DD4BF", estr=1.2)
M_STACK_AMBER = mat("StackAmber", "#4A3410", rough=0.2, emit="#F5A524", estr=0.0)
M_STACK_OFF = mat("StackOff", "#8A939C", rough=0.25)
M_TRAY = mat("TrayFloor", "#1A2633", rough=0.6)
M_ESTOP_RED = mat("EStopRed", "#C9241B", rough=0.32, coat=0.4)
M_ESTOP_YEL = mat("EStopYellow", "#F2C230", rough=0.45)


def glass_material():
    """Smoked acrylic viewing window: mostly transparent, reflective at grazing angles (EEVEE blend)."""
    m = bpy.data.materials.new("WindowGlass")
    m.use_nodes = True
    m.blend_method = "HASHED"   # dithered: no sorting artefacts with SSR (BLEND smeared the hood)
    m.shadow_method = "NONE"
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb("#1C2A38"), 1)
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["Specular IOR Level"].default_value = 0.8
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.14
    mr.inputs["To Max"].default_value = 0.55
    # two soft diagonal glare streaks across the pane (what makes a flat pane read as glass)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    dg = nt.nodes.new("ShaderNodeMath"); dg.operation = "ADD"
    sc = nt.nodes.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = 1.6
    wv = nt.nodes.new("ShaderNodeMath"); wv.operation = "SINE"
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 10.0
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 0.22
    tot = nt.nodes.new("ShaderNodeMath"); tot.operation = "ADD"; tot.use_clamp = True
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], dg.inputs[0]); nt.links.new(sep.outputs["Z"], dg.inputs[1])
    nt.links.new(dg.outputs[0], sc.inputs[0]); nt.links.new(sc.outputs[0], wv.inputs[0])
    nt.links.new(wv.outputs[0], ab.inputs[0]); nt.links.new(ab.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], st.inputs[0])
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], tot.inputs[0]); nt.links.new(st.outputs[0], tot.inputs[1])
    b.inputs["Emission Color"].default_value = (*srgb("#C9DAEA"), 1)
    nt.links.new(st.outputs[0], b.inputs["Emission Strength"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tot.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(b.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


M_GLASS = glass_material()
# PCB parts
M_IC = mat("ICEpoxy", "#131416", rough=0.6, spec=0.4)
add_noise_bump(M_IC, scale=900, strength=0.05)
M_LEAD = mat("TinLead", "#D9DCDF", metallic=1.0, rough=0.22)
M_SOLDER = mat("SolderBridge", "#E4E7EA", metallic=1.0, rough=0.12)
M_RES = mat("ResistorBody", "#1C1C1E", rough=0.5)
M_CAPC = mat("CeramicCap", "#A9835A", rough=0.55)
M_CAN = mat("AlCan", "#C3C9CF", metallic=1.0, rough=0.28, aniso=0.6)
M_PLASTIC = mat("BlackPlastic", "#18191B", rough=0.5)
M_GOLD = mat("GoldPin", "#D4B062", metallic=1.0, rough=0.25)
M_IND = mat("InductorBody", "#33363A", rough=0.65)
M_MARK = mat("ICMark", "#3A3D41", rough=0.7)
M_FR4 = mat("FR4Edge", "#6C7048", rough=0.7)


def pcb_material():
    m = bpy.data.materials.new("PCB_Top")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = bpy.data.images.load(os.path.join(TEX, "pcb_color.png"))
    col.interpolation = "Cubic"
    dat = nt.nodes.new("ShaderNodeTexImage")
    dat.image = bpy.data.images.load(os.path.join(TEX, "pcb_data.png"))
    dat.image.colorspace_settings.name = "Non-Color"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(col.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(dat.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Red"], b.inputs["Metallic"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.30
    rmap.inputs["To Max"].default_value = 0.2
    nt.links.new(sep.outputs["Red"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.0015
    nt.links.new(sep.outputs["Green"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.12
    b.inputs["Emission Strength"].default_value = 0.0
    return m


M_PCB = pcb_material()

# =====================================================================================
# PCB component meshes (shared between boards)
# =====================================================================================
COMP_MESH = {}


def gull_leads(bm, positions, hb, lead_len, w, zmid, mi, t=0.0028):
    """Gull-wing leads exiting the -y face of a body with half-depth hb; positions = x
    offsets. Returns nothing (adds to bm)."""
    sh = 0.010
    drop_y = 0.012
    foot_y0 = hb + sh + drop_y
    foot_len = max(0.004, lead_len - sh - drop_y)
    for x in positions:
        bm_box(bm, (x, -(hb + sh / 2 - 0.001), zmid), (w, sh + 0.002, t), mi)
        dy, dz = drop_y, zmid - t / 2 - 0.0012
        ln = math.hypot(dy, dz)
        ang = math.atan2(dz, dy)
        bm_box(bm, (x, -(hb + sh + dy / 2), zmid - dz / 2), (w, ln + 0.002, t), mi,
               rot=Matrix.Rotation(-ang, 4, "X"))
        bm_box(bm, (x, -(foot_y0 + foot_len / 2), t / 2 + 0.0004), (w, foot_len, t), mi)


def rotate_bm(bm, verts, deg):
    bmesh.ops.rotate(bm, verts=verts, cent=(0, 0, 0),
                     matrix=Matrix.Rotation(math.radians(deg), 3, "Z"))


def build_comp_meshes():
    # --- QFP ---
    p = L.QFP
    bm = bmesh.new()
    hb = p["body"] / 2
    bm_box(bm, (0, 0, (p["h"] + 0.004) / 2), (p["body"], p["body"], p["h"] - 0.004), 0,
           bevel=0.004)
    bm_cyl(bm, (-hb + 0.025, hb - 0.025, p["h"] + 0.0001), 0.009, 0.0004, 2, segs=24)
    for k, deg in enumerate((0, 90, 180, 270)):
        before = set(bm.verts)
        offs = [(i - (p["n"] - 1) / 2) * p["pitch"] for i in range(p["n"])]
        gull_leads(bm, offs, hb, p["lead_len"], p["lead_w"], p["h"] * 0.42, 1)
        new = [v for v in bm.verts if v not in before]
        rotate_bm(bm, new, deg)
    COMP_MESH["qfp"] = (bm, [M_IC, M_LEAD, M_MARK])

    for kind, p in (("soic", L.SOIC), ("tssop", L.TSSOP)):
        bm = bmesh.new()
        bm_box(bm, (0, 0, (p["h"] + 0.004) / 2), (p["bx"], p["by"], p["h"] - 0.004), 0,
               bevel=0.0035)
        bm_cyl(bm, (-p["bx"] / 2 + 0.016, -p["by"] / 2 + 0.016, p["h"] + 0.0001), 0.006, 0.0004, 2)
        offs = [(i - (p["n"] - 1) / 2) * p["pitch"] for i in range(p["n"])]
        for deg in (0, 180):
            before = set(bm.verts)
            gull_leads(bm, offs, p["by"] / 2, p["lead_len"], p["lead_w"], p["h"] * 0.42, 1)
            rotate_bm(bm, [v for v in bm.verts if v not in before], deg)
        COMP_MESH[kind] = (bm, [M_IC, M_LEAD, M_MARK])

    p = L.QFN
    bm = bmesh.new()
    bm_box(bm, (0, 0, p["h"] / 2 + 0.001), (p["body"], p["body"], p["h"]), 0, bevel=0.002)
    bm_cyl(bm, (-p["body"] / 2 + 0.018, p["body"] / 2 - 0.018, p["h"] + 0.0011), 0.006, 0.0004, 2)
    for side in range(4):
        before = set(bm.verts)
        for i in range(p["n"]):
            o = (i - (p["n"] - 1) / 2) * p["pitch"]
            bm_box(bm, (o, -(p["body"] / 2 + 0.003), 0.0018), (0.0055, 0.007, 0.0034), 1,
                   bevel=0.0012)
        rotate_bm(bm, [v for v in bm.verts if v not in before], side * 90)
    COMP_MESH["qfn"] = (bm, [M_IC, M_LEAD, M_MARK])

    p = L.SOT23
    bm = bmesh.new()
    bm_box(bm, (0, 0, (p["h"] + 0.003) / 2), (p["bx"], p["by"], p["h"] - 0.003), 0, bevel=0.003)
    before = set(bm.verts)
    gull_leads(bm, [-0.019, 0.019], p["by"] / 2, p["lead_len"] + 0.012, p["lead_w"], p["h"] * 0.4, 1)
    before2 = set(bm.verts)
    gull_leads(bm, [0.0], p["by"] / 2, p["lead_len"] + 0.012, p["lead_w"], p["h"] * 0.4, 1)
    rotate_bm(bm, [v for v in bm.verts if v not in before2], 180)
    COMP_MESH["sot23"] = (bm, [M_IC, M_LEAD])

    for kind, p, bodym in (("chip_r", L.CHIP_R, M_RES), ("chip_c", L.CHIP_C, M_CAPC),
                           ("chip_s", L.CHIP_S, M_CAPC)):
        bm = bmesh.new()
        bm_box(bm, (0, 0, p["h"] / 2 + 0.0008), (p["lx"] - 2 * p["cap"] + 0.0008, p["ly"], p["h"]), 0,
               bevel=0.0012)
        for sgn in (-1, 1):
            bm_box(bm, (sgn * (p["lx"] / 2 - p["cap"] / 2), 0, p["h"] / 2 + 0.0008),
                   (p["cap"], p["ly"] + 0.0008, p["h"] + 0.0008), 1, bevel=0.0015)
            # solder fillet (small wedge-ish block on the pad)
            bm_box(bm, (sgn * (p["lx"] / 2 + 0.0015), 0, 0.0016),
                   (0.006, p["ly"] * 0.95, 0.0032), 1, bevel=0.0012)
        COMP_MESH[kind] = (bm, [bodym, M_LEAD])

    p = L.ELEC
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.007), (p["base"], p["base"], 0.014), 0, bevel=0.004)
    bm_cyl(bm, (0, 0, 0.014 + p["h"] / 2), p["r"], p["h"], 1, segs=48)
    bm_cyl(bm, (0, 0, 0.014 + p["h"] - 0.012), p["r"] + 0.0012, 0.004, 1, segs=48)
    for ang in (0, 90):
        bm_box(bm, (0, 0, 0.014 + p["h"] + 0.0003), (p["r"] * 1.5, 0.004, 0.001), 2,
               rot=Matrix.Rotation(math.radians(ang), 4, "Z"))
    bm_box(bm, (0, -p["r"] * 0.55, 0.014 + p["h"] + 0.0004), (p["r"] * 1.2, p["r"] * 0.55, 0.0008), 2)
    for sgn in (-1, 1):
        bm_box(bm, (0, sgn * (p["base"] / 2 + 0.008), 0.0015), (0.012, 0.03, 0.003), 3)
    COMP_MESH["elec"] = (bm, [M_PLASTIC, M_CAN, M_RES, M_LEAD])

    p = L.XTAL
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.003), (p["bx"], p["by"], 0.006), 0, bevel=0.002)
    bm_box(bm, (0, 0, 0.006 + (p["h"] - 0.006) / 2), (p["bx"] - 0.006, p["by"] - 0.006, p["h"] - 0.006),
           1, bevel=0.012, segs=4)
    COMP_MESH["xtal"] = (bm, [M_PLASTIC, M_CAN])

    p = L.IND
    bm = bmesh.new()
    bm_box(bm, (0, 0, p["h"] / 2), (p["b"], p["b"], p["h"]), 0, bevel=0.01, segs=3)
    bm_cyl(bm, (0, 0, p["h"] + 0.0002), p["b"] * 0.33, 0.001, 1, segs=40)
    COMP_MESH["ind"] = (bm, [M_IND, M_MARK])

    p = L.HEADER
    bm = bmesh.new()
    t = 0.008
    bm_box(bm, (0, 0, 0.004), (p["bx"], p["by"], 0.008), 0)
    for sgn in (-1, 1):
        bm_box(bm, (0, sgn * (p["by"] / 2 - t / 2), p["h"] / 2), (p["bx"], t, p["h"]), 0, bevel=0.0015)
        bm_box(bm, (sgn * (p["bx"] / 2 - t / 2), 0, p["h"] / 2), (t, p["by"], p["h"]), 0, bevel=0.0015)
    bm_box(bm, (0, -p["by"] / 2 + 0.002, p["h"] * 0.6), (0.06, 0.006, p["h"] * 0.8), 2)  # key slot
    for row in (-1, 1):
        for i in range(p["n"]):
            o = (i - (p["n"] - 1) / 2) * p["pitch"]
            bm_box(bm, (o, row * 0.025, p["h"] * 0.45), (0.011, 0.011, p["h"] * 0.9), 1, bevel=0.002)
    COMP_MESH["header"] = (bm, [M_PLASTIC, M_GOLD, M_INTERIOR])

    # convert to mesh datablocks
    out = {}
    for k, (bm, mats) in COMP_MESH.items():
        me = bpy.data.meshes.new("pcbpart_" + k)
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        for pl in me.polygons:
            pl.use_smooth = True
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.radians(30)
        out[k] = me
    return out


PART_MESH = build_comp_meshes()


def board_mesh():
    bm = bmesh.new()
    vs = bm_box(bm, (0, 0, L.BOARD_T / 2), (L.BOARD_L, L.BOARD_W, L.BOARD_T), 1)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in faces_of(vs):
        top = f.normal.z > 0.9
        f.material_index = 0 if top else 1
        for lp in f.loops:
            co = lp.vert.co
            lp[uv].uv = ((co.x + L.BOARD_L / 2) / L.BOARD_L, (co.y + L.BOARD_W / 2) / L.BOARD_W)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0012, segments=1, affect="EDGES",
                    clamp_overlap=True)
    me = bpy.data.meshes.new("pcb_board")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M_PCB)
    me.materials.append(M_FR4)
    return me


BOARD_ME = board_mesh()


def solder_bridge_mesh(two=False):
    """Lumpy tin blob bridging three (or two) adjacent QFP lead feet."""
    bm = bmesh.new()
    pitch = L.QFP["pitch"]
    blobs = [(0.0, 0.8 * pitch, 0.016, 0.0045), (-0.42 * pitch, 0.5 * pitch, 0.014, 0.0042),
             (0.42 * pitch, 0.5 * pitch, 0.0135, 0.004)] if two else None
    for i, (dx, sx, sy, sz) in enumerate(blobs or [(0.0, 1.55 * pitch, 0.015, 0.0075),
                                          (-0.8 * pitch, 0.75 * pitch, 0.013, 0.0068),
                                          (0.85 * pitch, 0.7 * pitch, 0.0125, 0.0064)]):
        m = Matrix.Translation((dx, 0.0006 * i, 0.0012)) @ Matrix.Diagonal((sx, sy, sz, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0, matrix=m)
    me = bpy.data.meshes.new("solder_bridge")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M_SOLDER)
    for pl in me.polygons:
        pl.use_smooth = True
    return me


def build_board(name, coll, defect=False, loc=(0, 0, 0), missing=(), shifted=None, bridge2=None):
    root = empty(name, loc, coll, size=0.4)
    b = bpy.data.objects.new(name + "_pcb", BOARD_ME)
    coll.objects.link(b)
    b.parent = root
    shifted = shifted or {}
    for c in L.COMPONENTS:
        if c["ref"] in missing:
            continue
        ob = bpy.data.objects.new(f"{name}_{c['ref']}", PART_MESH[c["kind"]])
        coll.objects.link(ob)
        ob.parent = root
        sx_, sy_, sr_ = shifted.get(c["ref"], (0, 0, 0))
        ob.location = (c["x"] + sx_, c["y"] + sy_, L.BOARD_T)
        ob.rotation_euler = (0, 0, math.radians(c["rot"] + sr_))
    if bridge2:
        side, i0 = bridge2
        u1 = L.comp("U1")
        pa, pb = L.qfp_lead_foot(u1, side, i0), L.qfp_lead_foot(u1, side, i0 + 1)
        ob = bpy.data.objects.new(f"{name}_Bridge2", solder_bridge_mesh(two=True))
        coll.objects.link(ob)
        ob.parent = root
        ob.location = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, L.BOARD_T)
        if side in ("E", "W"):
            ob.rotation_euler = (0, 0, math.radians(90))
    if defect:
        dx, dy = L.defect_center()
        ob = bpy.data.objects.new(f"{name}_SolderBridge", solder_bridge_mesh())
        coll.objects.link(ob)
        ob.parent = root
        ob.location = (dx, dy, L.BOARD_T)
        a = empty(f"anc_defect_{name}", (dx, dy, L.BOARD_T + 0.005), coll, parent=root, size=0.02)
    for i, (sx, sy) in enumerate([(-1, 1), (1, 1), (1, -1), (-1, -1)]):
        empty(f"anc_{name}_c{i}", (sx * L.BOARD_L / 2, sy * L.BOARD_W / 2, L.BOARD_T), coll,
              parent=root, size=0.02)
    return root


# =====================================================================================
# environment: floor
# =====================================================================================
def floor():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60)
    ob = mesh_obj("Floor", bm, [], C_ENV)
    m = bpy.data.materials.new("FloorNavy")
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb("#0C1824"), 1)
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Specular IOR Level"].default_value = 0.35
    b.inputs["Emission Strength"].default_value = 0.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.6
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.3
    rr.inputs["To Max"].default_value = 0.46
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (2.0, 0.0, 0.0)
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 9.0
    mr.inputs["From Max"].default_value = 22.0
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*srgb(BG_HEX), 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Position"], sub.inputs[0])
    nt.links.new(sub.outputs["Vector"], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(b.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    ob.data.materials.append(m)


floor()


# =====================================================================================
# conveyor modules
# =====================================================================================
def conveyor_module(name, x0, x1, gaps=(), legs_every=2.2, fade=False):
    coll = C_LINE
    L_ = x1 - x0
    xc = (x0 + x1) / 2
    r = 0.026
    # belt slab + rounded ends
    bm = bmesh.new()
    bm_box(bm, (xc, 0, BT - r), (L_ - 2 * r, BELT_W, 2 * r), 0)
    for xe in (x0 + r, x1 - r):
        bm_cyl(bm, (xe, 0, BT - r), r, BELT_W, 0, axis="Y", segs=24)
    mesh_obj(name + "_belt", bm, [M_BELT], coll, smooth=True, angle=40)
    # roller shafts protruding through the frame
    bm = bmesh.new()
    for xe in (x0 + r, x1 - r):
        bm_cyl(bm, (xe, 0, BT - r), 0.012, BELT_W + 0.2, 0, axis="Y", segs=20)
    mesh_obj(name + "_rollers", bm, [M_STEEL], coll, smooth=True)
    # bed under the belt
    box_obj(name + "_bed", (xc, 0, BT - 0.11), (L_ - 0.02, BELT_W - 0.02, 0.1), M_GRAPHITE, coll)
    # side frames (aluminium extrusion) with optional gaps [(gx0, gx1, side)]
    for sgn in (-1, 1):
        segs = [(x0 - 0.01, x1 + 0.01)]
        for gx0, gx1, gside in gaps:
            if gside in (0, sgn):
                new = []
                for a, b_ in segs:
                    if gx1 <= a or gx0 >= b_:
                        new.append((a, b_))
                        continue
                    if gx0 > a:
                        new.append((a, gx0))
                    if gx1 < b_:
                        new.append((gx1, b_))
                segs = new
        for k, (a, b_) in enumerate(segs):
            box_obj(f"{name}_frame{sgn}_{k}", ((a + b_) / 2, sgn * FRAME_Y, BT - 0.07),
                    (b_ - a, 0.05, 0.2), M_ALU, coll, bevel=0.006)
            box_obj(f"{name}_slot{sgn}_{k}", ((a + b_) / 2, sgn * (FRAME_Y + 0.025), BT - 0.08),
                    (b_ - a - 0.03, 0.006, 0.016), M_SLOT, coll)
            # end caps
            for xe in (a, b_):
                box_obj(f"{name}_cap{sgn}_{k}_{xe:.2f}", (xe, sgn * FRAME_Y, BT - 0.07),
                        (0.012, 0.056, 0.205), M_ALU_DARK, coll, bevel=0.002)
    # legs
    n = max(2, int(L_ / legs_every) + 1)
    for i in range(n):
        lx = x0 + 0.25 + i * (L_ - 0.5) / (n - 1)
        if any(g0 - 0.2 < lx < g1 + 0.2 for g0, g1, _ in gaps):
            lx = min(lx, gaps[0][0] - 0.25) if lx < (gaps[0][0] + gaps[0][1]) / 2 else max(lx, gaps[0][1] + 0.25)
        for sgn in (-1, 1):
            box_obj(f"{name}_leg{i}{sgn}", (lx, sgn * (FRAME_Y - 0.01), (BT - 0.17 + 0.06) / 2),
                    (0.06, 0.06, BT - 0.17 - 0.06), M_ALU, coll, bevel=0.005)
            bm = bmesh.new()
            bm_cyl(bm, (0, 0, 0.02), 0.045, 0.04, 0, segs=24)
            mesh_obj(f"{name}_foot{i}{sgn}", bm, [M_RUBBER], coll, smooth=True,
                     loc=(lx, sgn * (FRAME_Y - 0.01), 0))
        box_obj(f"{name}_brace{i}", (lx, 0, 0.32), (0.045, 2 * FRAME_Y - 0.06, 0.045), M_ALU,
                coll, bevel=0.004)


XD = T.X_DIVERTER
conveyor_module("M1", -13.0, -1.42)
conveyor_module("M2", -1.38, 1.38, legs_every=5)
conveyor_module("M3", 1.42, 9.6, gaps=[(XD - 0.95, XD + 0.95, 0)])
conveyor_module("M4", 9.64, 16.0)


# =====================================================================================
# inspection station (hood + camera + ring light + monitor + stack light)
# =====================================================================================
def station():
    c = C_STATION
    X0, X1, Y0, Y1 = -1.3, 1.3, -1.0, 1.0
    ZT = BT + 1.9
    # base cabinet under the conveyor
    box_obj("St_cabinet", (0, 0, (0.06 + BT - 0.2) / 2), (2.6, 2.0, BT - 0.26), M_PAINT, c, bevel=0.035, segs=6)
    box_obj("St_kick", (0, Y0 + 0.02, 0.1), (2.5, 0.02, 0.08), M_GRAPHITE, c)
    box_obj("St_door_l", (-0.62, Y0 - 0.006, 0.42), (1.12, 0.012, 0.46), M_PAINT, c, bevel=0.006)
    box_obj("St_door_r", (0.62, Y0 - 0.006, 0.42), (1.12, 0.012, 0.46), M_PAINT, c, bevel=0.006)
    box_obj("St_cabinet_top", (0, 0, BT - 0.205), (2.66, 2.06, 0.03), M_GRAPHITE, c, bevel=0.008)
    # side walls with belt tunnel opening
    OPEN_Z = BT + 0.3
    for sx, nm in ((X0 + 0.03, "L"), (X1 - 0.03, "R")):
        box_obj(f"St_wall{nm}_back", (sx, (0.7 + Y1) / 2, (BT - 0.19 + ZT) / 2),
                (0.06, Y1 - 0.7, ZT - BT + 0.19), M_PAINT, c, bevel=0.018, segs=4)
        box_obj(f"St_wall{nm}_front", (sx, (Y0 - 0.7) / 2, (BT - 0.19 + ZT) / 2),
                (0.06, -0.7 - Y0, ZT - BT + 0.19), M_PAINT, c, bevel=0.018, segs=4)
        box_obj(f"St_wall{nm}_top", (sx, 0, (OPEN_Z + ZT) / 2), (0.06, 1.42, ZT - OPEN_Z), M_PAINT,
                c, bevel=0.012)
        # dark liner on the inner face
        inner = sx + (0.032 if nm == "L" else -0.032)
        box_obj(f"St_liner{nm}", (inner, 0.0, (OPEN_Z + ZT) / 2), (0.004, 1.9, ZT - OPEN_Z - 0.02),
                M_INTERIOR, c)
        # tunnel brush strip
        box_obj(f"St_brush{nm}", (sx, 0, OPEN_Z - 0.015), (0.07, 1.4, 0.03), M_RUBBER, c)
    box_obj("St_back", (0, Y1 - 0.03, (BT - 0.19 + ZT) / 2), (2.6, 0.06, ZT - BT + 0.19), M_PAINT, c,
            bevel=0.012)
    box_obj("St_back_liner", (0, Y1 - 0.062, (BT + ZT) / 2), (2.46, 0.004, ZT - BT - 0.05), M_INTERIOR, c)
    box_obj("St_roof", (0, 0, ZT + 0.05), (2.74, 2.14, 0.1), M_PAINT, c, bevel=0.032, segs=6)
    box_obj("St_roof_liner", (0, 0, ZT - 0.004), (2.46, 1.9, 0.008), M_INTERIOR, c)
    box_obj("St_valance", (0, Y0 + 0.03, BT + 1.73), (2.6, 0.06, 0.34), M_PAINT, c, bevel=0.018, segs=4)
    box_obj("St_valance_band", (0, Y0 - 0.002, BT + 1.62), (2.3, 0.01, 0.05), M_GRAPHITE, c)
    box_obj("St_accent", (0, Y0 - 0.008, BT + 1.62), (2.2, 0.006, 0.012), M_TEAL_EMIT, c)
    # front pillars trim
    for sx in (X0 + 0.03, X1 - 0.03):
        box_obj(f"St_pillar_trim{sx:.1f}", (sx, Y0 - 0.004, (BT + ZT) / 2), (0.07, 0.01, ZT - BT),
                M_GRAPHITE, c)
    # --- front viewing window (smoked acrylic in a graphite frame) + handle ---
    WZ0, WZ1 = BT - 0.15, BT + 1.555
    box_obj("St_sill", (0, Y0 - 0.002, WZ0 - 0.025), (2.56, 0.05, 0.05), M_GRAPHITE, c, bevel=0.01)
    box_obj("St_window", (0, Y0 + 0.004, (WZ0 + WZ1) / 2), (2.44, 0.008, WZ1 - WZ0), M_GLASS, c)
    for sx in (X0 + 0.075, X1 - 0.075):
        box_obj(f"St_wframe{sx:.1f}", (sx, Y0 - 0.006, (WZ0 + WZ1) / 2), (0.03, 0.02, WZ1 - WZ0), M_GRAPHITE, c,
                bevel=0.004)
    hx = X1 - 0.24
    box_obj("St_handle", (hx, Y0 - 0.055, BT + 0.75), (0.026, 0.026, 0.46), M_ALU, c, bevel=0.008, segs=4)
    for hz in (BT + 0.55, BT + 0.95):
        box_obj(f"St_handle_post{hz:.2f}", (hx, Y0 - 0.03, hz), (0.02, 0.05, 0.02), M_ALU, c, bevel=0.004)
    # side vents (louvres on both walls, outer face)
    for sx, sgn in ((X0, -1), (X1, 1)):
        for k in range(7):
            box_obj(f"St_vent{sgn}_{k}", (sx + sgn * 0.002, 0.62, BT + 0.75 + k * 0.07), (0.01, 0.42, 0.028),
                    M_SLOT, c, bevel=0.004)
    # levelling feet
    for fx in (X0 + 0.16, X1 - 0.16):
        for fy in (Y0 + 0.16, Y1 - 0.16):
            bm = bmesh.new()
            bm_cyl(bm, (0, 0, 0.045), 0.012, 0.07, 0, segs=16)
            bm_cyl(bm, (0, 0, 0.008), 0.045, 0.016, 1, segs=32)
            mesh_obj(f"St_foot{fx:.1f}{fy:.1f}", bm, [M_STEEL, M_RUBBER], c, smooth=True, loc=(fx, fy, 0.0))
    # emergency stop on the cabinet front
    ex, ez = X1 - 0.32, BT - 0.36
    box_obj("EStop_base", (ex, Y0 - 0.035, ez), (0.12, 0.05, 0.12), M_ESTOP_YEL, c, bevel=0.012, segs=4)
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 0.012), 0.022, 0.024, 0, segs=32)
    bm_cyl(bm, (0, 0, 0.034), 0.036, 0.022, 0, segs=48)
    es = mesh_obj("EStop_button", bm, [M_ESTOP_RED], c, smooth=True, loc=(ex, Y0 - 0.06, ez))
    es.rotation_euler = (math.radians(90), 0, 0)
    # interior light bar (soft) under the roof edges
    # --- camera + ring light ---
    cx, cy = T.X_STATION, 0.0
    box_obj("Cam_mount", (cx, cy + 0.35, ZT - 0.03), (0.34, 0.9, 0.04), M_ALU_DARK, c, bevel=0.005)
    box_obj("Cam_bracket", (cx, cy + 0.17, BT + 1.72), (0.22, 0.03, 0.34), M_ALU_DARK, c, bevel=0.004)
    box_obj("Cam_body", (cx, cy, BT + 1.62), (0.2, 0.2, 0.26), M_CAM_BODY, c, bevel=0.012)
    for i in range(6):
        box_obj(f"Cam_fin{i}", (cx - 0.1 - 0.012, cy - 0.075 + i * 0.03, BT + 1.64), (0.024, 0.012, 0.18),
                M_CAM_BODY, c, bevel=0.002)
    box_obj("Cam_conn", (cx, cy, BT + 1.77), (0.08, 0.06, 0.04), M_ALU, c, bevel=0.004)
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, -0.11), 0.072, 0.22, 0, segs=48)
    bm_cyl(bm, (0, 0, -0.05), 0.077, 0.03, 1, segs=48)
    bm_cyl(bm, (0, 0, -0.16), 0.077, 0.025, 1, segs=48)
    bm_cyl(bm, (0, 0, -0.221), 0.058, 0.003, 2, segs=48)
    mesh_obj("Cam_lens", bm, [M_CAM_BODY, M_ALU, M_LENS_GLASS], c, smooth=True, loc=(cx, cy, BT + 1.49))
    ring_z = BT + 1.12
    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.035, major_segments=64,
                                     minor_segments=16, location=(cx, cy, ring_z))
    ring = bpy.context.active_object
    ring.name = "Ring_housing"
    ring.scale = (1, 1, 0.75)
    for cl in ring.users_collection:
        cl.objects.unlink(ring)
    c.objects.link(ring)
    ring.data.materials.append(M_RING_HOUSING)
    for p in ring.data.polygons:
        p.use_smooth = True
    # diffuser annulus facing down
    bm = bmesh.new()
    res = bmesh.ops.create_circle(bm, cap_ends=False, segments=64, radius=0.245)
    outer = res["verts"]
    res2 = bmesh.ops.create_circle(bm, cap_ends=False, segments=64, radius=0.195)
    inner = res2["verts"]
    for i in range(64):
        bm.faces.new((outer[i], outer[(i + 1) % 64], inner[(i + 1) % 64], inner[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z > 0:
            f.normal_flip()
    diff = mesh_obj("Ring_diffuser", bm, [M_RING_DIFF], c, loc=(cx, cy, ring_z - 0.027))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        box_obj(f"Ring_arm{k}", (cx + 0.15 * math.cos(a), cy + 0.15 * math.sin(a), (ring_z + BT + 1.42) / 2),
                (0.012, 0.012, BT + 1.42 - ring_z), M_ALU_DARK, c)
    # ring light emitter (area light) + soft interior fill
    ld = bpy.data.lights.new("RingLight", "AREA")
    ld.shape = "DISK"
    ld.size = 0.46
    ld.energy = 30
    ld.color = (0.94, 0.97, 1.0)
    ld.use_contact_shadow = True
    lo = bpy.data.objects.new("RingLight", ld)
    lo.location = (cx, cy, ring_z - 0.035)
    C_LIGHTS.objects.link(lo)
    fd = bpy.data.lights.new("StationFill", "AREA")
    fd.shape = "RECTANGLE"
    fd.size, fd.size_y = 2.0, 1.2
    fd.energy = 25
    fo = bpy.data.objects.new("StationFill", fd)
    fo.location = (0, 0.2, ZT - 0.05)
    C_LIGHTS.objects.link(fo)

    # --- stack light on roof ---
    sx, sy = X1 - 0.25, Y1 - 0.25
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 0.12), 0.012, 0.24, 0, segs=16)
    bm_cyl(bm, (0, 0, 0.012), 0.05, 0.024, 0, segs=32)
    mesh_obj("Stack_pole", bm, [M_ALU_DARK], c, smooth=True, loc=(sx, sy, ZT + 0.08))
    zz = ZT + 0.08 + 0.24
    for k, (nm, m) in enumerate((("off", M_STACK_OFF), ("teal", M_STACK_TEAL), ("amber", M_STACK_AMBER))):
        bm = bmesh.new()
        bm_cyl(bm, (0, 0, 0.045), 0.04, 0.085, 0, segs=32)
        mesh_obj(f"Stack_{nm}", bm, [m], c, smooth=True, loc=(sx, sy, zz + k * 0.09))
        bm = bmesh.new()
        bm_cyl(bm, (0, 0, 0.0025), 0.042, 0.005, 0, segs=32)
        mesh_obj(f"Stack_sep{k}", bm, [M_GRAPHITE], c, smooth=True, loc=(sx, sy, zz + k * 0.09))
    bm = bmesh.new()
    bm_cyl(bm, (0, 0, 0.01), 0.04, 0.02, 0, segs=32)
    mesh_obj("Stack_cap", bm, [M_GRAPHITE], c, smooth=True, loc=(sx, sy, zz + 3 * 0.09))

    # --- monitor on a stand behind-left of the station ---
    mx, my, mz = -2.05, 0.95, BT + 1.05
    yaw = math.radians(-14)
    mon = empty("Monitor", (mx, my, mz), c, size=0.3)
    mon.rotation_euler = (math.radians(-6), 0, yaw)
    sw, sh = 1.12, 0.63
    box_obj("Mon_bezel", (0, 0.03, 0), (sw + 0.06, 0.05, sh + 0.06), M_BEZEL, c, bevel=0.012, parent=mon)
    box_obj("Mon_back", (0, 0.09, -0.02), (0.5, 0.08, 0.35), M_BEZEL, c, bevel=0.02, parent=mon)
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((-sw / 2, 0, -sh / 2), (sw / 2, 0, -sh / 2), (sw / 2, 0, sh / 2),
                                   (-sw / 2, 0, sh / 2))]
    f = bm.faces.new(v)
    uv = bm.loops.layers.uv.new("UVMap")
    for lp, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = co
    if f.normal.y > 0:
        f.normal_flip()
    scr = mesh_obj("Mon_screen", bm, [screen_material()], c, parent=mon, loc=(0, 0.0, 0))
    for i, (sx_, sz_) in enumerate([(-1, 1), (1, 1), (1, -1), (-1, -1)]):
        empty(f"anc_screen_c{i}", (sx_ * sw / 2, -0.002, sz_ * sh / 2), C_ANCH, parent=mon, size=0.03)
    # stand
    box_obj("Mon_pole", (mx + 0.03, my + 0.16, (mz - 0.1) / 2), (0.06, 0.06, mz - 0.1), M_ALU, c, bevel=0.005)
    box_obj("Mon_arm", (mx + 0.02, my + 0.13, mz - 0.03), (0.08, 0.12, 0.08), M_ALU_DARK, c, bevel=0.006)
    box_obj("Mon_foot", (mx + 0.03, my + 0.16, 0.02), (0.6, 0.45, 0.04), M_GRAPHITE, c, bevel=0.012)
    return diff


def screen_material():
    m = bpy.data.materials.new("MonitorScreen")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    imgs = []
    for k in ("idle", "a", "b"):
        n = nt.nodes.new("ShaderNodeTexImage")
        path = os.path.join(TEX, f"screen_{k}.png")
        img = bpy.data.images.get(f"screen_{k}.png") or bpy.data.images.new(f"screen_{k}.png", 16, 9)
        img.source = "FILE"
        img.filepath = path
        n.image = img
        imgs.append(n)
    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.name = "MixA"
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    mix2.name = "MixB"
    nt.links.new(imgs[0].outputs["Color"], mix1.inputs[6])
    nt.links.new(imgs[1].outputs["Color"], mix1.inputs[7])
    nt.links.new(mix1.outputs[2], mix2.inputs[6])
    nt.links.new(imgs[2].outputs["Color"], mix2.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.1
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Roughness"].default_value = 0.08
    gloss.inputs["Color"].default_value = (0.04, 0.04, 0.045, 1)
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mix2.outputs[2], em.inputs["Color"])
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(gloss.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    MATS["MonitorScreen"] = m
    return m


DIFFUSER = station()


# =====================================================================================
# diverter (pusher), review tray, QA gate, end
# =====================================================================================
def diverter():
    c = C_LINE
    # pneumatic cylinder on the +y side
    y0, y1 = 0.95, 2.95
    zc = BT + 0.07
    box_obj("Pusher_body", (XD, (y0 + y1) / 2, zc), (0.13, y1 - y0, 0.13), M_ALU, c, bevel=0.01)
    for yy in (y0 + 0.02, y1 - 0.02):
        box_obj(f"Pusher_endcap{yy:.1f}", (XD, yy, zc), (0.16, 0.05, 0.16), M_ALU_DARK, c, bevel=0.006)
    box_obj("Pusher_post", (XD, 1.95, (zc - 0.065) / 2), (0.08, 0.08, zc - 0.065), M_ALU, c, bevel=0.005)
    box_obj("Pusher_post2", (XD, 2.75, (zc - 0.065) / 2), (0.08, 0.08, zc - 0.065), M_ALU, c, bevel=0.005)
    box_obj("Pusher_foot", (XD, 2.35, 0.02), (0.3, 1.1, 0.04), M_GRAPHITE, c, bevel=0.01)
    slider = empty("Pusher_slider", (XD, 0, 0), c, size=0.2)
    PADDLE_Y0 = 0.66
    box_obj("Pusher_paddle", (0, PADDLE_Y0, BT + 0.036), (1.72, 0.03, 0.062), M_PAINT_MID, c, bevel=0.006,
            parent=slider)
    box_obj("Pusher_paddle_pad", (0, PADDLE_Y0 - 0.017, BT + 0.036), (1.66, 0.006, 0.05), M_RUBBER, c,
            parent=slider)
    box_obj("Pusher_yoke", (0, PADDLE_Y0 + 0.06, BT + 0.06), (0.16, 0.1, 0.08), M_ALU_DARK, c, bevel=0.006,
            parent=slider)
    bm = bmesh.new()
    bm_cyl(bm, (0, PADDLE_Y0 + 0.1 + 1.0, zc), 0.02, 2.0, 0, axis="Y", segs=24)
    mesh_obj("Pusher_rod", bm, [M_STEEL], c, smooth=True, parent=slider)
    # review tray (-y side)
    tx0, tx1 = XD - 0.98, XD + 0.98
    ty0, ty1 = -2.4, -0.62
    tz = BT - 0.004
    box_obj("Tray_floor", ((tx0 + tx1) / 2, (ty0 + ty1) / 2, tz - 0.015), (tx1 - tx0, ty1 - ty0, 0.03),
            M_TRAY, c, bevel=0.004)
    rim_h = 0.07
    box_obj("Tray_rim_end", ((tx0 + tx1) / 2, ty0 - 0.02, tz + rim_h / 2 - 0.03),
            (tx1 - tx0 + 0.08, 0.04, rim_h + 0.03), M_AMBER_PAINT, c, bevel=0.008)
    for sx in (tx0 - 0.02, tx1 + 0.02):
        box_obj(f"Tray_rim{sx:.1f}", (sx, (ty0 + ty1) / 2, tz + rim_h / 2 - 0.03),
                (0.04, ty1 - ty0, rim_h + 0.03), M_AMBER_PAINT, c, bevel=0.008)
    box_obj("Tray_glow", ((tx0 + tx1) / 2, ty0 - 0.02, tz + rim_h - 0.005), (tx1 - tx0 - 0.1, 0.012, 0.008),
            M_AMBER_EMIT, c)
    # amber corner markings on the tray floor (reticle-like)
    arm, w = 0.16, 0.018
    for (sx, sy) in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        cx_ = XD + sx * 0.86
        cy_ = T.Y_TRAY + sy * 0.58
        box_obj(f"Tray_mark_h{sx}{sy}", (cx_ - sx * arm / 2, cy_, tz + 0.0006), (arm, w, 0.001), M_AMBER_PAINT, c)
        box_obj(f"Tray_mark_v{sx}{sy}", (cx_, cy_ - sy * arm / 2, tz + 0.0006), (w, arm, 0.001), M_AMBER_PAINT, c)
    for sx in (tx0 + 0.12, tx1 - 0.12):
        for sy in (ty0 + 0.12, ty1 - 0.12):
            box_obj(f"Tray_leg{sx:.1f}{sy:.1f}", (sx, sy, (tz - 0.03) / 2), (0.06, 0.06, tz - 0.03), M_ALU, c,
                    bevel=0.005)
    # QA gate (existing quality gate, neutral grey)
    gx = T.X_QA_GATE
    top = BT + 0.95
    for sy in (-1, 1):
        box_obj(f"QA_pillar{sy}", (gx, sy * 0.86, top / 2), (1.0, 0.18, top), M_PAINT_MID, c, bevel=0.02)
        box_obj(f"QA_pillar_trim{sy}", (gx, sy * 0.86 - sy * 0.0, 0.1), (1.02, 0.2, 0.08), M_GRAPHITE, c)
    box_obj("QA_beam", (gx, 0, top + 0.08), (1.0, 1.9, 0.18), M_PAINT_MID, c, bevel=0.02)
    box_obj("QA_sensor", (gx, 0, top - 0.035), (0.22, 1.5, 0.05), M_GRAPHITE, c, bevel=0.008)
    box_obj("QA_sensor_line", (gx, 0, top - 0.061), (0.03, 1.4, 0.004), M_WHITE_EMIT, c)
    box_obj("QA_panel", (gx, -0.95 - 0.002, BT + 0.55), (0.6, 0.01, 0.3), M_GRAPHITE, c, bevel=0.004)
    box_obj("QA_lamp", (gx - 0.2, -0.958, BT + 0.62), (0.05, 0.006, 0.05), M_WHITE_EMIT, c)
    return slider


SLIDER = diverter()

# =====================================================================================
# boards
# =====================================================================================
BOARD_A = build_board("BoardA", C_BOARDS, defect=False, loc=(-4.2, 0, BT))
# Board 02 carries the three assembly defects the deck talks about (missing part R4,
# shifted part C22, solder bridge on U1) so the 3D line, the monitor and the HMI demo
# all show one and the same board.
BOARD02_DEFECTS = dict(missing=("R4",), shifted={"C22": (0.011, 0.009, 24)})
BOARD_B = build_board("BoardB", C_BOARDS, defect=True, loc=(-6.6, 0, BT), **BOARD02_DEFECTS)

# anchors for 2D labels
empty("anc_next", (T.X_NEXT_END + 1.25, 0.0, BT + 0.06), C_ANCH)
empty("anc_review", (XD, T.Y_TRAY - 0.95, BT + 0.08), C_ANCH)
empty("anc_qagate", (T.X_QA_GATE, 0.0, BT + 1.15), C_ANCH)
empty("anc_station", (0.0, -1.0, BT + 2.0), C_ANCH)
empty("anc_camera", (0.0, -0.1, BT + 1.12), C_ANCH)

# =====================================================================================
# lights
# =====================================================================================
def area(name, loc, target, size, energy, color=(1, 1, 1), sy=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE" if sy else "SQUARE"
    ld.size = size
    if sy:
        ld.size_y = sy
    ld.energy = energy
    ld.color = color
    ld.use_contact_shadow = True
    ld.contact_shadow_distance = 0.05
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    C_LIGHTS.objects.link(ob)
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


area("Key", (7.0, -7.5, 9.0), (0.5, 0, 0.8), 6.0, 3800, (1.0, 0.95, 0.88))
area("Rim", (-1.0, 6.5, 11.0), (0.0, 0, 1.0), 9.0, 5000, (0.68, 0.8, 1.0), sy=2.5)
area("Fill", (-10.0, -5.0, 4.0), (-1, 0, 1.0), 5.0, 700, (0.8, 0.88, 1.0))
area("Top", (2.0, 0.0, 9.0), (2.0, 0, 0), 10.0, 1200, (1.0, 1.0, 1.0), sy=4.0)

# =====================================================================================
# camera rig
# =====================================================================================
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 32
cam_data.sensor_width = 36
cam_data.clip_start = 0.02
cam_data.clip_end = 200
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = empty("CamTarget", (0, 0, 1), scene.collection)
con = cam.constraints.new("TRACK_TO")
con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"
cam_data.dof.use_dof = True
cam_data.dof.focus_object = target
cam_data.dof.aperture_fstop = 11.0

# =====================================================================================
# animation (baked per frame, linear interpolation => exact timeline)
# =====================================================================================
F_END = T.frame_of(T.T_3D_END)
ring_light = bpy.data.objects["RingLight"]
diff_bsdf = M_RING_DIFF.node_tree.nodes["Principled BSDF"]
tray_bsdf = M_AMBER_EMIT.node_tree.nodes["Principled BSDF"]
amber_stack = M_STACK_AMBER.node_tree.nodes["Principled BSDF"]
scr_nt = MATS["MonitorScreen"].node_tree

cam_keys = [(t, tuple(l) + tuple(tg) + (lens,)) for t, l, tg, lens in T.CAMERA_KEYS]
a_keys = [(t, (x, y)) for t, x, y in T.BOARD_A_KEYS]
b_keys = [(t, (x, y)) for t, x, y in T.BOARD_B_KEYS if t <= 29.9]
push_keys = [(t, (v,)) for t, v in T.PUSHER_KEYS]
ring_keys = [(t, (v,)) for t, v in T.RING_KEYS]
glow_keys = [(t, (v,)) for t, v in T.TRAY_GLOW_KEYS]

PADDLE_FRONT0 = 0.66 - 0.015  # paddle contact face at rest (y)
b_min_y = 0.0
for f in range(1, F_END + 1):
    t = T.t_of(f)
    v = interp(cam_keys, t)
    cam.location = v[0:3]
    target.location = v[3:6]
    cam_data.lens = v[6]
    cam.keyframe_insert("location", frame=f)
    target.keyframe_insert("location", frame=f)
    cam_data.keyframe_insert("lens", frame=f)

    ax, ay = interp(a_keys, t)
    BOARD_A.location = (ax, ay, BT)
    BOARD_A.keyframe_insert("location", frame=f)

    # pusher stroke (offset added to paddle y); board B y follows the paddle on contact
    (po,) = interp(push_keys, t)
    po_end = T.Y_TRAY - (PADDLE_FRONT0 - L.BOARD_W / 2)  # so the board ends exactly at Y_TRAY
    po_scaled = po / T.Y_TRAY * po_end if T.Y_TRAY else po
    SLIDER.location = (XD, po_scaled, 0)
    SLIDER.keyframe_insert("location", frame=f)
    bx, by = interp(b_keys, t)
    if t >= 29.9:
        bx = XD
        by = min(0.0, PADDLE_FRONT0 + po_scaled - L.BOARD_W / 2, b_min_y)
        b_min_y = by  # once pushed into the tray the board stays there
    BOARD_B.location = (bx, by, BT)
    BOARD_B.keyframe_insert("location", frame=f)

    (rk,) = interp(ring_keys, t)
    ring_light.data.energy = 6 + 70 * rk
    ring_light.data.keyframe_insert("energy", frame=f)
    diff_bsdf.inputs["Emission Strength"].default_value = 0.6 + 7.0 * rk
    diff_bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

    (gk,) = interp(glow_keys, t)
    tray_bsdf.inputs["Emission Strength"].default_value = 6.0 * gk
    tray_bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    amber_on = ease((t - 21.8) / 0.6)
    amber_stack.inputs["Emission Strength"].default_value = 3.0 * amber_on
    amber_stack.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

    # monitor screen content (hard cuts, like a UI refresh)
    sk = 0
    for ts, val in T.SCREEN_KEYS:
        if t >= ts:
            sk = val
    scr_nt.nodes["MixA"].inputs[0].default_value = 1.0 if sk >= 1 else 0.0
    scr_nt.nodes["MixB"].inputs[0].default_value = 1.0 if sk >= 2 else 0.0
    scr_nt.nodes["MixA"].inputs[0].keyframe_insert("default_value", frame=f)
    scr_nt.nodes["MixB"].inputs[0].keyframe_insert("default_value", frame=f)

for idb in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras) + list(bpy.data.materials):
    ad = getattr(idb, "animation_data", None)
    if idb.__class__.__name__ == "Material" and idb.node_tree and idb.node_tree.animation_data:
        ad = idb.node_tree.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

scene.frame_set(1)

# =====================================================================================
# top-down capture scene (orthographic, same board objects/meshes)
# =====================================================================================
tops = bpy.data.scenes.new("Tops")
tops.render.engine = "BLENDER_EEVEE"
tops.render.resolution_x, tops.render.resolution_y = 1664, 1040
tops.render.film_transparent = True
tops.eevee.taa_render_samples = 96
tops.eevee.use_gtao = True
tops.eevee.gtao_distance = 0.05
tops.eevee.use_soft_shadows = True
tops.eevee.shadow_cube_size = "4096"
tops.eevee.use_shadow_high_bitdepth = True
tops.eevee.use_ssr = True
tops.view_settings.view_transform = scene.view_settings.view_transform
tops.view_settings.look = scene.view_settings.look
tw = bpy.data.worlds.new("TopWorld")
tw.use_nodes = True
tw.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.33, 0.34, 1)
tw.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
tops.world = tw
CT = bpy.data.collections.new("TopBoards")
tops.collection.children.link(CT)
TOP_GOOD = build_board("TopGood", CT, defect=False, loc=(0, 0, 0))
TOP_DEF = build_board("TopDefect", CT, defect=True, loc=(0, 3.0, 0), **BOARD02_DEFECTS)
# defect-variant board for the deck's square close-ups (render_stills_cfg.py)
VARIANT = dict(missing=("R4",), shifted={"C22": (0.011, 0.009, 24)}, bridge2=("S", 4))
TOP_VAR = build_board("TopVariant", CT, defect=False, loc=(0, 6.0, 0), **VARIANT)
tcd = bpy.data.cameras.new("TopCam")
tcd.type = "ORTHO"
tcd.ortho_scale = 1.664
tcd.clip_start = 0.1
tcd.clip_end = 20
tc = bpy.data.objects.new("TopCam", tcd)
tc.location = (0, 0, 5)
tops.collection.objects.link(tc)
tops.camera = tc
for i, (dx, dy) in enumerate([(0, 0), (0, 3.0), (0, 6.0)]):
    for j, (ox, oy, e, s) in enumerate([(-1.5, -1.5, 22, 0.8), (1.5, -1.5, 22, 0.8), (-1.5, 1.5, 16, 0.8),
                                        (1.5, 1.5, 16, 0.8)]):
        ld = bpy.data.lights.new(f"TopLight{i}{j}", "AREA")
        ld.shape = "DISK"
        ld.size = s
        ld.energy = e
        ld.use_contact_shadow = True
        lo = bpy.data.objects.new(f"TopLight{i}{j}", ld)
        lo.location = (dx + ox, dy + oy, 1.6)
        d = Vector((dx, dy, 0)) - lo.location
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        tops.collection.objects.link(lo)

out = os.path.join(HERE, "pcb_inspection.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("SAVED", out)
