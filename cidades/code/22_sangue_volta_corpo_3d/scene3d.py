# Cena 3D (Blender/Cycles via bpy) — a viagem do sangue: glóbulo vermelho com olhinhos dentro do vaso, coração batendo,
# envelhecimento/reciclagem e a medula óssea fabricando glóbulos novos. Quadros 540x960 a 15 fps.
# uso: python3 scene3d.py <out_dir> [t1,t2,...]   (sem lista de tempos = vídeo inteiro)
import bpy, bmesh, math, random, json, sys, os, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
def S(n): return LINES[n]["start"]
def WT(n, key):
    for w in LINES[n]["words"]:
        if w[0].lower().strip(",.?") == key.lower(): return S(n) + w[1]
    raise SystemExit("missing " + key)
def WE(n, key):
    for w in LINES[n]["words"]:
        if w[0].lower().strip(",.?") == key.lower(): return S(n) + w[2]
    raise SystemExit("missing " + key)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def lerp(a, b, k): return a + (b - a) * k
FPS = 15
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
TIMES = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None

# momentos-chave (vindos da narração)
T_HEART = WT(1, "coração") - 0.3      # corta pro coração
T_VES2 = S(2) - 0.15                  # volta pro vaso (multidão de glóbulos)
T_BONE = S(4) - 0.15                  # medula óssea
T_VES3 = S(6) - 0.15                  # final no vaso
T_EAT = WT(3, "reciclado")            # macrófago engole o glóbulo velho
T_AGE0 = WT(3, "vive"); T_AGE1 = WE(3, "dias")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.render.use_persistent_data = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1
sc.cycles.transparent_max_bounces = 4; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.0, 0.0, 1)

def link(obj):
    sc.collection.objects.link(obj); return obj

def mat(name, color, rough=0.45, emit=None, estr=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    try: b.inputs["Coat Weight"].default_value = coat
    except Exception: pass
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    return m

def ramp_mat(name, cols, scale, stretch=(1, 1, 1), rough=0.5, bump=0.3, coat=0.0, emit=0.0, detail=4):
    m = mat(name, (1, 1, 1), rough, coat=coat); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tco = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    nt.links.new(tco.outputs["Object"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = scale; tx.inputs["Detail"].default_value = detail
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position, el[0].color = cols[0][0], (*cols[0][1], 1); el[1].position, el[1].color = cols[-1][0], (*cols[-1][1], 1)
    for p, c in cols[1:-1]:
        e = el.new(p); e.color = (*c, 1)
    nt.links.new(tx.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    if emit:
        nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(tx.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def emit_mat(name, c1, c2, scale=0.08, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tco = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nt.links.new(tco.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position, el[0].color = 0.35, (*c1, 1); el[1].position, el[1].color = 0.7, (*c2, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], o.inputs[0]); return m

def sphere(name, r, m, loc=(0, 0, 0), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc)
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(m); bpy.ops.object.shade_smooth(); return ob

def curve(name, pts, radius, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for p, c in zip(sp.bezier_points, pts):
        p.co = c; p.handle_left_type = p.handle_right_type = 'AUTO'
    ob = link(bpy.data.objects.new(name, cu)); ob.data.materials.append(m); return ob

def show(obs, v):
    for ob in obs: ob.hide_render = not v

# ---------------------------------------------------------------- glóbulo vermelho (disco bicôncavo)
def rbc_mesh(name, seg=40):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co; r = min(1.0, math.hypot(x, y))
        v.co.z = z * 0.42 * (0.22 + 0.78 * r ** 1.6)            # afina no centro, borda gordinha
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

M_RBC = ramp_mat("rbc", [(0.3, (0.55, 0.01, 0.02)), (0.7, (0.85, 0.06, 0.06))], 3.0, (1, 1, 1), 0.32, 0.08, coat=0.6)
M_HERO = ramp_mat("hero", [(0.3, (0.6, 0.01, 0.02)), (0.7, (0.92, 0.08, 0.07))], 3.0, (1, 1, 1), 0.3, 0.05, coat=0.7)
HERO_RAMP = [n for n in M_HERO.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
HERO_BSDF = M_HERO.node_tree.nodes["Principled BSDF"]
M_EYE = mat("eye", (0.95, 0.95, 0.95), 0.2); M_PUP = mat("pup", (0.01, 0.01, 0.02), 0.1); M_MOUTH = mat("mouth", (0.2, 0.02, 0.03), 0.4)
RBC_ME = rbc_mesh("rbc")

# ---------------------------------------------------------------- VASO (túnel)
M_WALL = ramp_mat("wall", [(0.3, (0.25, 0.01, 0.02)), (0.55, (0.55, 0.06, 0.08)), (0.8, (0.85, 0.3, 0.3))], 2.2, (1, 1, 0.2), 0.5, 0.6, emit=0.35)
R_T = 2.6
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R_T, depth=200, location=(0, 60, 0), rotation=(math.radians(90), 0, 0), end_fill_type='NOTHING')
TUBE = bpy.context.object; TUBE.data.materials.append(M_WALL); bpy.ops.object.shade_smooth()
rnd = random.Random(11); CELLS = []
for i in range(120):
    ob = link(bpy.data.objects.new("c%d" % i, RBC_ME)); ob.data.materials.append(M_RBC) if not ob.data.materials else None
    r = math.sqrt(rnd.random()) * 1.9; a = rnd.uniform(0, 2 * math.pi)
    CELLS.append(dict(ob=ob, x=math.cos(a) * r, z=math.sin(a) * r, y0=rnd.uniform(0, 46), v=rnd.uniform(0.7, 1.4),
                      rx=rnd.uniform(0, 6.28), ry=rnd.uniform(0, 6.28), wr=rnd.uniform(-1.2, 1.2), s=rnd.uniform(0.3, 0.42)))
# herói
HERO = link(bpy.data.objects.new("HERO", None))
HB = link(bpy.data.objects.new("hb", rbc_mesh("hero", 56))); HB.data.materials.append(M_HERO); HB.parent = HERO
HB.rotation_euler = (math.radians(90), 0, 0)                       # disco de frente pra câmera (olhando -Y)
HWR = bpy.data.textures.new("hw", 'CLOUDS'); HWR.noise_scale = 0.2; HWRM = HB.modifiers.new("w", 'DISPLACE'); HWRM.texture = HWR; HWRM.strength = 0.0
EYES = []
for dx in (-1, 1):
    e = sphere("eye", 0.2, M_EYE, (dx * 0.3, -0.27, 0.42), 24); e.scale = (1, 0.6, 1.15); e.parent = HERO
    p = sphere("pup", 0.1, M_PUP, (0, -0.15, -0.02), 16); p.parent = e; EYES.append(e)
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.045, location=(0, -0.2, 0.05), rotation=(math.radians(90), 0, 0))
MOUTH = bpy.context.object; MOUTH.data.materials.append(M_MOUTH); MOUTH.parent = HERO; MOUTH.scale = (1, 1, 0.55)
HERO_PARTS = [HB, MOUTH] + EYES + [c for e in EYES for c in e.children]
# macrófago (célula de defesa que recicla o glóbulo velho)
M_MAC = ramp_mat("mac", [(0.3, (0.75, 0.68, 0.85)), (0.7, (0.98, 0.95, 1.0))], 2.5, (1, 1, 1), 0.35, 0.5, coat=0.5)
MAC = sphere("mac", 1.0, M_MAC, (0, 0, 0), 64)
mt = bpy.data.textures.new("mac", 'CLOUDS'); mt.noise_scale = 0.45; md = MAC.modifiers.new("d", 'DISPLACE'); md.texture = mt; md.strength = 0.35
MAC_SET = [MAC]
bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); LVES = bpy.context.object; LVES.data.energy = 260; LVES.data.color = (1, 0.85, 0.8); LVES.data.shadow_soft_size = 0.6
bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); LVES2 = bpy.context.object; LVES2.data.energy = 500; LVES2.data.color = (1, 0.4, 0.35); LVES2.data.shadow_soft_size = 1.5
VES_SET = [TUBE, LVES, LVES2] + [c["ob"] for c in CELLS]

# ---------------------------------------------------------------- CORAÇÃO (longe)
XH = 500.0
M_HEART = ramp_mat("heart", [(0.3, (0.45, 0.02, 0.04)), (0.65, (0.78, 0.08, 0.1)), (0.85, (0.95, 0.35, 0.3))], 3.5, (1, 1, 1), 0.35, 0.12, coat=0.6)
M_ART = mat("art", (0.85, 0.08, 0.08), 0.3, coat=0.5); M_VEIN = mat("vein", (0.15, 0.25, 0.75), 0.3, coat=0.5)
M_FAT = mat("fat", (0.95, 0.8, 0.45), 0.5)
mb = bpy.data.metaballs.new("heart"); mb.resolution = 0.06; mb.render_resolution = 0.04
for (x, y, z, r, sx, sy, sz) in ((-0.55, 0, 0.35, 1.0, 1, 1, 1), (0.55, 0, 0.35, 1.0, 1, 1, 1), (0, 0, -0.55, 1.05, 0.9, 0.85, 1.2),
                                  (0, 0, -1.35, 0.55, 1, 1, 1), (-0.6, 0.15, 1.05, 0.55, 1, 1, 1), (0.6, 0.15, 1.05, 0.55, 1, 1, 1)):
    el = mb.elements.new(); el.co = (x, y, z); el.radius = r
    if (sx, sy, sz) != (1, 1, 1): el.type = 'ELLIPSOID'; el.size_x, el.size_y, el.size_z = sx * r, sy * r, sz * r
HEART = link(bpy.data.objects.new("HEART", mb)); HEART.data.materials.append(M_HEART); HEART.location = (XH, 0, 0)
HEART.rotation_euler = (0, math.radians(-18), 0)
AORTA_PTS = [(XH + 0.2, 0.1, 1.3), (XH + 0.1, 0.2, 2.5), (XH - 0.9, 0.3, 2.8), (XH - 1.6, 0.3, 2.0), (XH - 1.7, 0.4, 0.2), (XH - 1.6, 0.5, -3.5)]
PULM_PTS = [(XH + 0.6, -0.3, 1.2), (XH + 0.9, -0.2, 2.2), (XH + 2.0, 0.0, 2.6), (XH + 3.4, 0.2, 2.4)]
VCAVA_PTS = [(XH + 1.2, 0.4, 0.9), (XH + 1.5, 0.5, 2.3), (XH + 1.6, 0.6, 4.5)]
AORTA = curve("aorta", AORTA_PTS, 0.32, M_ART); PULM = curve("pulm", PULM_PTS, 0.26, M_VEIN); VCAVA = curve("vcava", VCAVA_PTS, 0.28, M_VEIN)
# vasos que saem pro corpo (se ramificam)
rnd = random.Random(5); BR = []
for i in range(14):
    a = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(4, 7); base = Vector((XH, 0, 0)) + Vector((math.cos(a) * 1.6, 0.8, math.sin(a) * 1.6))
    pts = [tuple(base), tuple(base + Vector((math.cos(a) * L * 0.5, 1.2 + rnd.uniform(-0.5, 0.5), math.sin(a) * L * 0.5 + rnd.uniform(-0.6, 0.6)))),
           tuple(base + Vector((math.cos(a) * L, 2.5, math.sin(a) * L)))]
    BR.append(curve("br%d" % i, pts, 0.08 - 0.02 * (i % 2), M_ART if i % 3 else M_VEIN))
# glóbulos passando pela aorta
def bez_pt(pts, u):
    seg = u * (len(pts) - 1); i = min(int(seg), len(pts) - 2); k = seg - i
    return Vector(pts[i]).lerp(Vector(pts[i + 1]), k)
FLOW = []
for i in range(26):
    ob = link(bpy.data.objects.new("fl%d" % i, RBC_ME)); FLOW.append(ob)
BACKH = sphere("backh", 60, emit_mat("bgh", (0.05, 0.0, 0.02), (0.3, 0.03, 0.08), 0.05, 1.0), (XH, 0, 0), 32)
bpy.ops.object.light_add(type='AREA', location=(XH + 3, -6, 5)); KEYH = bpy.context.object; KEYH.data.energy = 1400; KEYH.data.size = 5
KEYH.rotation_euler = (math.radians(55), math.radians(20), math.radians(25)); KEYH.data.color = (1, 0.92, 0.88)
bpy.ops.object.light_add(type='AREA', location=(XH - 4, 3, 3)); RIMH = bpy.context.object; RIMH.data.energy = 900; RIMH.data.size = 4
RIMH.rotation_euler = (math.radians(-60), math.radians(-30), 0); RIMH.data.color = (1, 0.5, 0.5)
HEART_SET = [HEART, AORTA, PULM, VCAVA, BACKH, KEYH, RIMH] + BR + FLOW

# ---------------------------------------------------------------- OSSO + MEDULA (longe)
XB = 1000.0
M_BONE = ramp_mat("bone", [(0.3, (0.78, 0.7, 0.55)), (0.7, (0.95, 0.9, 0.78))], 6.0, (1, 1, 1), 0.55, 0.4)
M_BCUT = ramp_mat("bcut", [(0.3, (0.88, 0.82, 0.68)), (0.7, (0.98, 0.95, 0.86))], 14.0, (1, 1, 1), 0.6, 0.6)
M_MARROW = ramp_mat("marrow", [(0.3, (0.35, 0.01, 0.03)), (0.55, (0.7, 0.08, 0.1)), (0.75, (0.95, 0.55, 0.35))], 9.0, (1, 1, 1), 0.45, 0.9, emit=0.25)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.0, depth=8, location=(XB, 4, 0), rotation=(math.radians(90), 0, 0))
BSHAFT = bpy.context.object; BSHAFT.data.materials.append(M_BONE); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.55, depth=8.02, location=(XB, 4, 0), rotation=(math.radians(90), 0, 0))
cutter = bpy.context.object
bo = BSHAFT.modifiers.new("b", 'BOOLEAN'); bo.object = cutter; bo.operation = 'DIFFERENCE'
bpy.context.view_layer.objects.active = BSHAFT; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(cutter)
# face do corte (anel claro)
bm = bmesh.new()
outer = [bm.verts.new((XB + math.cos(i / 96 * 2 * math.pi) * 2.0, -0.01, math.sin(i / 96 * 2 * math.pi) * 2.0)) for i in range(96)]
inner = [bm.verts.new((XB + math.cos(i / 96 * 2 * math.pi) * 1.55, -0.01, math.sin(i / 96 * 2 * math.pi) * 1.55)) for i in range(96)]
for i in range(96):
    j = (i + 1) % 96; bm.faces.new((outer[i], outer[j], inner[j], inner[i]))
me = bpy.data.meshes.new("cut"); bm.to_mesh(me); bm.free(); BCUT = link(bpy.data.objects.new("bcut", me)); BCUT.data.materials.append(M_BCUT)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.56, depth=7.6, location=(XB, 3.95, 0), rotation=(math.radians(90), 0, 0), end_fill_type='TRIFAN')
MARROW = bpy.context.object; MARROW.data.materials.append(M_MARROW); bpy.ops.object.shade_smooth()
mrt = bpy.data.textures.new("mr", 'CLOUDS'); mrt.noise_scale = 0.18; mm_ = MARROW.modifiers.new("s", 'SUBSURF'); mm_.levels = 2
mdm = MARROW.modifiers.new("d", 'DISPLACE'); mdm.texture = mrt; mdm.strength = 0.12
BORN = []
rnd = random.Random(8)
for i in range(44):
    ob = link(bpy.data.objects.new("bn%d" % i, RBC_ME))
    BORN.append(dict(ob=ob, ph=rnd.random(), a=rnd.uniform(0, 2 * math.pi), r=math.sqrt(rnd.random()) * 1.2,
                     dx=rnd.uniform(-1, 1), dz=rnd.uniform(-0.6, 1.2), sp=rnd.uniform(0.8, 1.3), rot=rnd.uniform(0, 6.28)))
BACKB = sphere("backb", 60, emit_mat("bgb", (0.06, 0.01, 0.02), (0.35, 0.12, 0.08), 0.05, 1.0), (XB, 0, 0), 32)
bpy.ops.object.light_add(type='AREA', location=(XB + 3, -7, 5)); KEYB = bpy.context.object; KEYB.data.energy = 1500; KEYB.data.size = 6
KEYB.rotation_euler = (math.radians(55), math.radians(20), math.radians(20)); KEYB.data.color = (1, 0.93, 0.85)
bpy.ops.object.light_add(type='POINT', location=(XB, -1.5, 0)); GLOWB = bpy.context.object; GLOWB.data.energy = 250; GLOWB.data.color = (1, 0.3, 0.25)
BONE_SET = [BSHAFT, BCUT, MARROW, BACKB, KEYB, GLOWB] + [b["ob"] for b in BORN]

# ---------------------------------------------------------------- câmera
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM; CAM.data.lens = 32
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 36
CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.8
TGT = link(bpy.data.objects.new("tgt", None))
tcn = CAM.constraints.new('TRACK_TO'); tcn.target = TGT; tcn.track_axis = 'TRACK_NEGATIVE_Z'; tcn.up_axis = 'UP_Y'
CAM.data.dof.focus_object = TGT

def keyed(keys, t):
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if t <= b[0] or i == len(keys) - 2:
            k = eio((t - a[0]) / max(1e-6, b[0] - a[0]))
            return [lerp(a[j], b[j], k) for j in range(1, len(a))]

def proj(p):
    v = world_to_camera_view(sc, CAM, Vector(p)); return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), v.z > 0]

def beat(t):
    """pulso do coração (~75 batidas por minuto): 0..1"""
    ph = (t * 1.25) % 1.0
    return math.exp(-((ph - 0.08) / 0.05) ** 2) + 0.55 * math.exp(-((ph - 0.3) / 0.06) ** 2)

V_CAM = 3.0   # a câmera anda junto com o sangue
def vessel(t, mode):
    """mode: 'hero' (seguindo o herói), 'crowd' (multidão), 'old' (envelhece e é reciclado), 'end' (final)"""
    cy = V_CAM * t
    for c in CELLS:
        y = cy - 3 + ((c["y0"] + c["v"] * t * V_CAM * 0.35 - cy + 3) % 46)
        ob = c["ob"]; ob.location = (c["x"], y, c["z"]); ob.rotation_euler = (c["rx"] + t * c["wr"], c["ry"] + t * c["wr"] * 0.7, 0)
        s = c["s"] * clamp((y - cy + 1.0) / 1.5); ob.scale = (s, s, s)
        ob.hide_render = (mode != "crowd" and abs(c["x"]) < 0.9 and abs(c["z"]) < 0.9 and y - cy < 6.5)   # não tapa o herói
    LVES.location = (0.6, cy - 0.5, 0.8); LVES2.location = (0, cy + 9, 0)
    # herói
    show(HERO_PARTS, mode != "crowd")
    age = 0.0; eaten = 0.0
    if mode == "old":
        age = eio((t - T_AGE0) / max(0.5, T_AGE1 - T_AGE0)); eaten = eio((t - T_EAT - 0.1) / 0.9)
    hx = 0.15 * math.sin(t * 1.7); hz = 0.12 * math.sin(t * 2.3) - 0.1
    bounce = 0.18 * abs(math.sin(t * 5)) if mode == "end" else 0.0
    HERO.location = (hx, cy + 4.0, hz + bounce)
    HERO.rotation_euler = (0.08 * math.sin(t * 1.9), 0.12 * math.sin(t * 1.3) + (0.25 * math.sin(t * 6) if mode == "end" else 0), 0.1 * math.sin(t * 1.1))
    s = lerp(1.0, 0.82, age) * (1 - eaten); HERO.scale = (max(0.001, s),) * 3
    HWRM.strength = 0.22 * age
    c0 = [lerp(a, b, age) for a, b in zip((0.6, 0.01, 0.02), (0.48, 0.28, 0.3))]; c1 = [lerp(a, b, age) for a, b in zip((0.92, 0.08, 0.07), (0.72, 0.52, 0.52))]
    HERO_RAMP[0].color = (*c0, 1); HERO_RAMP[-1].color = (*c1, 1); HERO_BSDF.inputs["Roughness"].default_value = lerp(0.3, 0.7, age)
    for e in EYES: e.scale = (1, 0.6, lerp(1.15, 0.55, age))           # olhinhos cansados
    MOUTH.rotation_euler = (math.radians(90) + (math.pi if age > 0.5 else 0), 0, 0)
    # macrófago
    show(MAC_SET, mode == "old" and t > T_EAT - 1.2)
    if mode == "old":
        k = eio((t - (T_EAT - 1.2)) / 1.2); ms = lerp(0.4, 1.5, k) + 0.08 * math.sin(t * 4)
        MAC.location = (lerp(2.2, hx, k), cy + 4.0 + lerp(1.5, 0.35, k), lerp(-1.0, hz, k)); MAC.scale = (ms, ms * 0.95, ms)
        MAC.rotation_euler = (t * 0.3, t * 0.2, 0)
    # câmera
    if mode == "crowd":
        u = t - T_VES2
        keys = [(0, 6.0, -25, 8, 24), (2.5, 7.5, 10, -6, 22), (6.5, 8.5, 30, 4, 22)]
        dist, az, el, lens = keyed(keys, u); tgt = Vector((0, cy + 4.0, 0))
    elif mode == "old":
        u = t - T_VES2 - (S(3) - S(2))
        dist, az, el, lens = keyed([(0, 3.6, -14, 6, 34), (2.5, 3.0, 8, 10, 38), (5.5, 4.4, -6, 6, 32)], u); tgt = Vector((hx * 0.5, cy + 4.0, hz))
    elif mode == "end":
        u = t - T_VES3
        dist, az, el, lens = keyed([(0, 4.6, 18, 8, 32), (4.5, 3.6, -10, 6, 34)], u); tgt = Vector((hx * 0.5, cy + 4.0, hz + 0.1))
    else:
        dist, az, el, lens = keyed([(0.0, 4.2, -20, 10, 32), (S(1), 3.6, 5, 6, 34), (T_HEART, 3.2, 18, 8, 36)], t); tgt = Vector((hx * 0.5, cy + 4.0, hz))
    return dist, az, el, lens, tgt

def heart(t):
    u = t - T_HEART; b = beat(t)
    s = 1.4 * (1.0 + 0.07 * b); HEART.scale = (s, s * 1.02, s * (1 - 0.02 * b))
    for i, ob in enumerate(FLOW):
        w = (i / len(FLOW) + u * (0.28 + 0.25 * b)) % 1.0
        p = bez_pt(AORTA_PTS, w); ob.location = p + Vector((0.08 * math.sin(i * 3.1), -0.1, 0.08 * math.cos(i * 2.3)))
        sc_ = 0.16; ob.scale = (sc_, sc_, sc_); ob.rotation_euler = (i + u * 2, i * 0.7 + u, 0)
    dist, az, el, lens = keyed([(0, 11.0, -24, 6, 40), (2.2, 9.6, -6, 10, 42), (S(2) - T_HEART, 9.0, 14, 14, 44)], u)
    return dist, az, el, lens, Vector((XH - 0.3, 0.3, 0.4))

def bone(t):
    u = t - T_BONE
    rate = clamp(u / 1.0)
    for b in BORN:
        age = ((u * 0.55 * b["sp"]) + b["ph"]) % 1.0
        on = rate > b["ph"] * 0.9
        base = Vector((XB + math.cos(b["a"]) * b["r"], -0.1, math.sin(b["a"]) * b["r"]))
        d = Vector((b["dx"] * 2.2, -5.5, b["dz"] * 2.4 + 1.0)); p = base + d * age + Vector((0, 0, -1.2 * age * age))
        ob = b["ob"]; ob.location = p; s = 0.3 * clamp(age / 0.12) * (on); ob.scale = (max(0.001, s),) * 3
        ob.rotation_euler = (b["rot"] + age * 5, b["rot"] * 0.5 + age * 3, 0)
    mdm.strength = 0.12 + 0.02 * math.sin(t * 3)
    dist, az, el, lens = keyed([(0, 11.0, -30, 22, 34), (2.5, 8.0, -12, 16, 36), (T_VES3 - T_BONE, 7.0, 14, 12, 36)], u)
    return dist, az, el, lens, Vector((XB, -0.5, 0.2))

def update(t):
    if t < T_HEART: which = "v1"
    elif t < T_VES2: which = "heart"
    elif t < T_BONE: which = "v2"
    elif t < T_VES3: which = "bone"
    else: which = "v3"
    show(VES_SET, which in ("v1", "v2", "v3")); show(HEART_SET, which == "heart"); show(BONE_SET, which == "bone")
    if which not in ("v1", "v2", "v3"): show(HERO_PARTS + MAC_SET, False)
    if which == "v1": dist, az, el, lens, tgt = vessel(t, "hero")
    elif which == "v2": dist, az, el, lens, tgt = vessel(t, "crowd" if t < S(3) - 0.15 else "old")
    elif which == "v3": dist, az, el, lens, tgt = vessel(t, "end")
    elif which == "heart": dist, az, el, lens, tgt = heart(t)
    else: dist, az, el, lens, tgt = bone(t)
    A, E = math.radians(az), math.radians(el)
    TGT.location = tgt
    if which.startswith("v"):
        # dentro do vaso: câmera atrás do alvo, sem sair do túnel
        off = Vector((math.sin(A) * math.cos(E) * dist, -math.cos(A) * math.cos(E) * dist, math.sin(E) * dist))
        rr_ = math.hypot(off.x + tgt.x, off.z + tgt.z)
        if rr_ > R_T - 0.5:
            f = (R_T - 0.5) / rr_; off.x = (off.x + tgt.x) * f - tgt.x; off.z = (off.z + tgt.z) * f - tgt.z
        CAM.location = tgt + off; CAM.data.dof.aperture_fstop = 2.0 if which != "v2" or t >= S(3) - 0.15 else 4.0
    else:
        CAM.location = tgt + Vector((math.sin(A) * math.cos(E) * dist, -math.cos(A) * math.cos(E) * dist, math.sin(E) * dist)); CAM.data.dof.aperture_fstop = 5.6
    CAM.data.lens = lens
    bpy.context.view_layer.update()
    pr = {"w": which}
    if which.startswith("v"):
        # nenhum glóbulo passa colado na lente nem tapa o herói
        cam = Vector(CAM.location); hp = Vector(HERO.location); md = 99.0; nh = 0
        for c in CELLS:
            ob = c["ob"]
            if ob.hide_render: continue
            p = Vector(ob.location); d = (p - cam).length
            seg = hp - cam; u = clamp((p - cam).dot(seg) / max(1e-6, seg.length_squared))
            dl = (p - (cam + seg * u)).length
            v_ = world_to_camera_view(sc, CAM, p)
            if ob.scale[0] > 0.05 and (d < ob.scale[0] * 1.6 + 0.3 or 0 < v_.z < 1.6 and -0.2 < v_.x < 1.2 and -0.2 < v_.y < 1.2): ob.hide_render = True; nh += 1   # glóbulo colado na lente
            else: md = min(md, d)
        pr["md"] = round(md, 2); pr["nh"] = nh
    if which.startswith("v"): pr["hero"] = proj(Vector(HERO.location) + Vector((0, 0, 0.9)))
    return pr

frames = [round(x * FPS) for x in TIMES] if TIMES else list(range(int(TOTAL * FPS) + 1))
t0 = time.time(); pj = open(os.path.join(OUT, "proj.jsonl"), "a")
for f in frames:
    t = f / FPS; pr = update(t); pr["f"] = f; pj.write(json.dumps(pr) + "\n"); pj.flush()
    if os.environ.get("DRY"): continue
    sc.render.filepath = os.path.join(OUT, f"f{f:05d}.jpg"); bpy.ops.render.render(write_still=True)
    if f % 30 == 0: print("frame", f, round(time.time() - t0, 1), flush=True)
print("DONE", len(frames), round(time.time() - t0, 1))
