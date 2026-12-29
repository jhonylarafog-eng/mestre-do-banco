# Cena 3D (Blender/Cycles via bpy) — o tardígrado (urso-d'água) que sobreviveu ao vácuo do espaço. Quadros 540x960 a 15 fps.
# uso: python3 scene3d.py <out_dir> [t1,t2,...]   (sem lista de tempos = vídeo inteiro)
# Também grava proj.jsonl (posição na tela de Vênus, Terra, Sol e horizonte) para os rótulos 2D do comp.py.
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
def vlerp(a, b, k): return tuple(lerp(a[i], b[i], k) for i in range(3))
FPS = 15
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
TIMES = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None

# momentos-chave (vindos da narração)
T_SPACE = S(3) - 0.25                 # mergulho do musgo pro espaço
T_MOSS2 = S(6) - 0.2                  # volta pro musgo
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.render.use_persistent_data = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1
sc.cycles.transparent_max_bounces = 4; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

def link(obj):
    sc.collection.objects.link(obj); return obj

# ---------------------------------------------------------------- céu estrelado (mundo)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True; wn = world.node_tree; BG = wn.nodes["Background"]
tc_ = wn.nodes.new("ShaderNodeTexCoord"); vor = wn.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 140
wn.links.new(tc_.outputs["Generated"], vor.inputs["Vector"])
rmp = wn.nodes.new("ShaderNodeValToRGB"); rmp.color_ramp.elements[0].position = 0.0; rmp.color_ramp.elements[0].color = (3, 3, 3.3, 1)
rmp.color_ramp.elements[1].position = 0.07; rmp.color_ramp.elements[1].color = (0, 0, 0, 1)
wn.links.new(vor.outputs["Distance"], rmp.inputs["Fac"])
nz = wn.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; wn.links.new(tc_.outputs["Generated"], nz.inputs["Vector"])
neb = wn.nodes.new("ShaderNodeValToRGB"); neb.color_ramp.elements[0].position = 0.45; neb.color_ramp.elements[0].color = (0.004, 0.004, 0.012, 1)
neb.color_ramp.elements[1].position = 0.75; neb.color_ramp.elements[1].color = (0.05, 0.015, 0.07, 1)
wn.links.new(nz.outputs["Fac"], neb.inputs["Fac"])
add_ = wn.nodes.new("ShaderNodeMixRGB"); add_.blend_type = 'ADD'; add_.inputs["Fac"].default_value = 1.0
wn.links.new(neb.outputs["Color"], add_.inputs[1]); wn.links.new(rmp.outputs["Color"], add_.inputs[2])
wn.links.new(add_.outputs["Color"], BG.inputs["Color"]); BG.inputs["Strength"].default_value = 1.0

# ---------------------------------------------------------------- materiais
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


def sphere(name, r, m, loc=(0, 0, 0), seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc)
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(m); bpy.ops.object.shade_smooth(); return ob

def curve(name, pts, radius, m, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    ob = link(bpy.data.objects.new(name, cu)); ob.data.materials.append(m); return ob


# ---------------------------------------------------------------- materiais do vídeo
M_TG = mat("tg", (0.86, 0.68, 0.58), 0.45, coat=0.4)                 # tardígrado (cor muda quando seca)
TG_BSDF = M_TG.node_tree.nodes["Principled BSDF"]
M_CLAW = mat("claw", (0.25, 0.18, 0.15), 0.4)
M_EYE = mat("eye", (0.95, 0.95, 0.95), 0.2); M_PUP = mat("pup", (0.01, 0.01, 0.02), 0.1); M_MOUTH = mat("mouth", (0.35, 0.12, 0.14), 0.4)
M_MOSS = ramp_mat("moss", [(0.35, (0.05, 0.22, 0.04)), (0.6, (0.22, 0.48, 0.08)), (0.8, (0.45, 0.7, 0.15))], 7.0, (1, 1, 1), 0.7, 0.5)
M_GROUNDM = ramp_mat("groundm", [(0.35, (0.04, 0.12, 0.03)), (0.6, (0.12, 0.28, 0.06))], 4.0, (1, 1, 1), 0.85, 0.6)
M_DROP = bpy.data.materials.new("drop"); M_DROP.use_nodes = True; b_ = M_DROP.node_tree.nodes["Principled BSDF"]
b_.inputs["Base Color"].default_value = (0.8, 0.95, 1.0, 1); b_.inputs["Roughness"].default_value = 0.02
b_.inputs["Base Color"].default_value = (0.55, 0.82, 1.0, 1); b_.inputs["Coat Weight"].default_value = 1.0
b_.inputs["Emission Color"].default_value = (0.5, 0.8, 1.0, 1); b_.inputs["Emission Strength"].default_value = 0.25
M_EARTH = ramp_mat("earth", [(0.48, (0.02, 0.12, 0.45)), (0.52, (0.12, 0.45, 0.18)), (0.62, (0.3, 0.5, 0.2)), (0.72, (0.95, 0.95, 0.95))], 1.6, (1, 1, 1), 0.35, 0.1, coat=0.5)
M_ATM = bpy.data.materials.new("atm"); M_ATM.use_nodes = True; nt = M_ATM.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.3, 0.6, 1.0, 1); em.inputs["Strength"].default_value = 2.0
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
M_CAPS = mat("caps", (0.82, 0.82, 0.8), 0.3, coat=0.3); M_CAPS2 = mat("caps2", (0.15, 0.2, 0.3), 0.4)
M_GOLD = mat("gold", (0.9, 0.65, 0.2), 0.25); M_TRAY = mat("tray", (0.6, 0.62, 0.66), 0.3)
M_TUN = mat("tun", (0.55, 0.38, 0.25), 0.6)
# céu do musgo (luz verde-amarelada desfocada)
M_SKYM = bpy.data.materials.new("skym"); M_SKYM.use_nodes = True; nt = M_SKYM.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tco = nt.nodes.new("ShaderNodeTexCoord")
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.06; nt.links.new(tco.outputs["Object"], nz.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
el[0].position, el[0].color = 0.35, (0.15, 0.35, 0.08, 1); el[1].position, el[1].color = 0.7, (0.95, 0.9, 0.55, 1)
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 0.9
nt.links.new(em.outputs[0], o.inputs[0])

def sphere(name, r, m, loc=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc)
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(m); bpy.ops.object.shade_smooth(); return ob

def parent(ch, p):
    ch.parent = p; ch.matrix_parent_inverse = p.matrix_world.inverted()

# ---------------------------------------------------------------- o tardígrado (personagem com olhinhos)
TG = link(bpy.data.objects.new("TG", None))
BODY = sphere("body", 1.0, M_TG, seg=64); BODY.scale = (0.85, 1.55, 0.72); BODY.parent = TG
wt = bpy.data.textures.new("wr", 'CLOUDS'); wt.noise_scale = 0.25; WRINK = BODY.modifiers.new("w", 'DISPLACE'); WRINK.texture = wt; WRINK.strength = 0.0
RINGS = []
for i, y in enumerate((-0.75, -0.1, 0.55)):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.82 - abs(y) * 0.12, minor_radius=0.07, location=(0, y, 0.02), rotation=(math.radians(90), 0, 0))
    r_ = bpy.context.object; r_.scale = (1.0, 0.88, 1.0); r_.data.materials.append(M_TG); bpy.ops.object.shade_smooth(); r_.parent = TG; RINGS.append(r_)
LEGS = []
for j, y in enumerate((-0.85, -0.25, 0.35, 0.95)):
    for sx in (-1, 1):
        hip = link(bpy.data.objects.new(f"hip{j}{sx}", None)); hip.location = (sx * 0.62, y, -0.3); hip.parent = TG
        lg = sphere("leg", 1.0, M_TG, seg=24); lg.scale = (0.2, 0.2, 0.3); lg.location = (sx * 0.08, 0, -0.26); lg.parent = hip
        for c in range(3):
            bpy.ops.mesh.primitive_cone_add(radius1=0.035, depth=0.14, location=(sx * 0.08 + (c - 1) * 0.07, -0.08, -0.55), rotation=(math.radians(150), 0, 0))
            cl = bpy.context.object; cl.data.materials.append(M_CLAW); cl.parent = hip
        LEGS.append((hip, j, sx))
EYES = []
for dx in (-1, 1):
    e = sphere("eye", 0.2, M_EYE, (dx * 0.27, -1.38, 0.3), 24); e.parent = TG
    p = sphere("pup", 0.1, M_PUP, (dx * 0.27, -1.55, 0.3), 16); p.parent = e; p.location = (0, -0.17, 0)
    e.location = (dx * 0.27, -1.38, 0.3); EYES.append(e)
bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.04, location=(0, -1.55, -0.08), rotation=(math.radians(90), 0, 0))
MOUTH = bpy.context.object; MOUTH.data.materials.append(M_MOUTH); MOUTH.parent = TG
TG_PARTS = [BODY, MOUTH] + RINGS + EYES + [c for e in EYES for c in e.children]
for hip, _, _ in LEGS: TG_PARTS += list(hip.children)

# ---------------------------------------------------------------- musgo (macro)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=40, location=(0, 6, -1.12)); GROUNDM = bpy.context.object
GROUNDM.data.materials.append(M_GROUNDM); bpy.ops.object.shade_smooth()
gt = bpy.data.textures.new("gm", 'CLOUDS'); gt.noise_scale = 1.5; dm = GROUNDM.modifiers.new("d", 'DISPLACE'); dm.texture = gt; dm.strength = 0.5; dm.texture_coords = 'GLOBAL'
# fios de musgo: algumas malhas base e muitas cópias ligadas
bases = []
for k in range(3):
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=0.09 + k * 0.03, depth=1.0, location=(0, 0, 0)); c = bpy.context.object
    c.data.materials.append(M_MOSS); bases.append(c.data); bpy.data.objects.remove(c)
rnd = random.Random(7); MOSS = []
for i in range(320):
    x = rnd.uniform(-9, 9); y = rnd.uniform(-4, 18)
    if abs(x) < 1.8 and -3.5 < y < 4: continue          # clareira por onde ele anda
    ob = link(bpy.data.objects.new("m%d" % i, rnd.choice(bases)))
    h = rnd.uniform(0.6, 2.0) * (1 + max(0, y) / 14); ob.scale = (1, 1, h)
    ob.location = (x, y, -1.1 + h * 0.5); ob.rotation_euler = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0); MOSS.append(ob)
# folhinhas no topo de alguns fios
for i in range(0, len(MOSS), 3):
    m = MOSS[i]; top = Vector(m.location) + Vector((0, 0, m.scale[2] * 0.5))
    lf = sphere("lf", 0.11, M_MOSS, tuple(top), 12); MOSS.append(lf)
DROPS = []
for (x, y, r) in ((2.3, 0.6, 0.55), (-2.6, 2.2, 0.75), (1.6, 5.0, 0.9)):
    d = sphere("drop", r, M_DROP, (x, y, -1.1 + r * 0.8), 32); d.scale = (1, 1, 0.82); DROPS.append(d)
FALL = sphere("fall", 0.45, M_DROP, (0, 0, 6), 32)                   # gota que cai no final
SKYM = sphere("skym", 60, M_SKYM, (0, 10, 0), 32)
bpy.ops.object.light_add(type='AREA', location=(3, -4, 6)); KEYM = bpy.context.object; KEYM.data.energy = 900; KEYM.data.size = 6
KEYM.rotation_euler = (math.radians(40), math.radians(25), 0); KEYM.data.color = (1, 0.95, 0.85)
MOSS_SET = [GROUNDM, SKYM, KEYM, FALL] + MOSS + DROPS

# ---------------------------------------------------------------- espaço (longe do musgo)
X0 = 500.0
EARTH = sphere("earth", 30, M_EARTH, (X0, 6, -36), 96); EARTH.rotation_euler = (0.3, 0.2, 0)
ATM = sphere("atm", 31.2, M_ATM, (X0, 6, -36), 64)
CAP = link(bpy.data.objects.new("CAP", None)); CAP.location = (X0, 0, 0)
cs = sphere("capsph", 1.1, M_CAPS, (0, 0, 0), 48); cs.parent = CAP
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.7, location=(0, 1.6, 0), rotation=(math.radians(90), 0, 0)); cc = bpy.context.object
cc.data.materials.append(M_CAPS2); cc.parent = CAP
bpy.ops.mesh.primitive_cylinder_add(radius=0.7, depth=0.25, location=(0, 2.6, 0), rotation=(math.radians(90), 0, 0)); cn = bpy.context.object
cn.data.materials.append(M_GOLD); cn.parent = CAP
bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=1.2, location=(0.75, 1.4, 1.2)); an = bpy.context.object; an.data.materials.append(M_TRAY); an.parent = CAP
# bandeja do experimento (abre a tampa no vácuo) com barrilzinhos dentro
bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.22, location=(0, -0.2, 1.13)); TRAY = bpy.context.object; TRAY.data.materials.append(M_TRAY); TRAY.parent = CAP
LIDP = link(bpy.data.objects.new("lidp", None)); LIDP.location = (0, 0.26, 1.25); LIDP.parent = CAP
bpy.ops.mesh.primitive_cylinder_add(radius=0.46, depth=0.05, location=(0, -0.46, 0)); LID = bpy.context.object; LID.data.materials.append(M_GOLD); LID.parent = LIDP
TUNS = []
rnd = random.Random(3)
for i in range(1, 8):
    a = i / 7 * 2 * math.pi; rr_ = 0.24
    tn = sphere("tun", 0.07, M_TUN, (math.cos(a) * rr_, -0.2 + math.sin(a) * rr_, 1.27), 16); tn.scale = (1, 1.4, 0.8); tn.parent = CAP; TUNS.append(tn)
bpy.ops.object.light_add(type='SUN', location=(X0, -20, 20)); SUNS = bpy.context.object; SUNS.data.energy = 4.0; SUNS.data.angle = math.radians(2)
SUNS.rotation_euler = (math.radians(55), 0, math.radians(-35))
SPACE_SET = [EARTH, ATM, SUNS, TRAY, LID] + list(CAP.children) + TUNS

# ---------------------------------------------------------------- câmera
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM; CAM.data.lens = 40
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 36
CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.8
TGT = link(bpy.data.objects.new("tgt", None))
tcn = CAM.constraints.new('TRACK_TO'); tcn.target = TGT; tcn.track_axis = 'TRACK_NEGATIVE_Z'; tcn.up_axis = 'UP_Y'
CAM.data.dof.focus_object = TGT
bpy.ops.object.light_add(type='AREA', location=(1.4, 1.2, 0.4)); FILL = bpy.context.object; FILL.data.energy = 60; FILL.data.size = 2; FILL.parent = CAM

def show(obs, v):
    for ob in obs: ob.hide_render = not v

def keyed(keys, t):
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if t <= b[0] or i == len(keys) - 2:
            k = eio((t - a[0]) / max(1e-6, b[0] - a[0]))
            return [lerp(a[j], b[j], k) for j in range(1, len(a))]

def proj(p):
    v = world_to_camera_view(sc, CAM, Vector(p)); return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), v.z > 0]

# secar (0 = normal, 1 = barrilzinho)
def dry(t):
    d1 = eio((t - WT(2, "encolhe")) / (WE(2, "barrilzinho") - WT(2, "encolhe")))
    d2 = eio((t - (WT(6, "água") + 0.5)) / 1.2)
    if t < T_MOSS2: return d1
    return 1 - d2

def set_tg(t, d, walk):
    """aplica secar (d) e andar (walk = velocidade das patinhas) no personagem"""
    BODY.scale = (lerp(0.85, 0.78, d), lerp(1.55, 0.95, d), lerp(0.72, 0.62, d))
    WRINK.strength = 0.18 * d
    for r_, y in zip(RINGS, (-0.75, -0.1, 0.55)):
        r_.location = (0, y * lerp(1, 0.58, d), 0.02); s_ = lerp(1, 0.86, d); r_.scale = (s_, 0.88 * s_, s_)
    c = [lerp(a, b, d) for a, b in zip((0.86, 0.68, 0.58), (0.5, 0.33, 0.2))]
    TG_BSDF.inputs["Base Color"].default_value = (*c, 1); TG_BSDF.inputs["Roughness"].default_value = lerp(0.45, 0.75, d)
    for hip, j, sx in LEGS:
        k = 1 - d
        hip.scale = (max(0.02, k), max(0.02, k), max(0.02, k))
        hip.location = (sx * lerp(0.62, 0.35, d), lerp((-0.85, -0.25, 0.35, 0.95)[j], (-0.85, -0.25, 0.35, 0.95)[j] * 0.5, d), lerp(-0.3, 0.0, d))
        ph = t * 7 + j * 1.6 + (0 if sx > 0 else math.pi)
        hip.rotation_euler = (math.sin(ph) * 0.45 * walk, 0, 0)
    for e in EYES:
        e.scale = (1, 1, lerp(1, 0.12, d))
        e.location = (e.location.x, lerp(-1.38, -0.86, d), lerp(0.3, 0.22, d))
    MOUTH.location = (0, lerp(-1.55, -0.98, d), -0.08); MOUTH.scale = (1 - 0.6 * d,) * 3

# chaves de câmera: (tempo, dist, azimute, elevação, lente)
CK_M1 = [(0.0, 6.8, -28, 10, 40), (S(1), 7.2, -10, 14, 40), (S(2) - 0.2, 7.0, 30, 18, 40), (S(2) + 1.0, 5.8, 20, 22, 42), (T_SPACE, 5.4, -5, 26, 42)]
CK_SP = [(T_SPACE, 12.0, -35, 6, 30), (S(4) - 0.3, 9.0, 10, 14, 30), (S(4) + 1.0, 4.2, 30, 38, 36), (S(5) - 0.3, 3.6, 60, 40, 36), (S(5) + 0.8, 2.3, 25, 30, 40), (T_MOSS2, 2.1, -10, 26, 40)]
CK_M2 = [(T_MOSS2, 5.8, -35, 18, 40), (S(7) - 0.2, 6.8, 0, 12, 40), (TOTAL, 7.4, 30, 10, 40)]

def update(t):
    space = T_SPACE <= t < T_MOSS2
    show(SPACE_SET, space); show(MOSS_SET, not space); FILL.hide_render = False
    pr = {}
    if not space:
        # personagem no musgo: anda pra frente na cena 1, para pra secar, depois volta a andar
        d = dry(t)
        if t < T_SPACE:
            walk = 1.0 * (1 - clamp((t - WT(2, "encolhe") + 0.5) / 0.5))
            yy = lerp(1.5, -0.3, clamp(t / WT(2, "encolhe")))
            TG.location = (0, yy, math.sin(t * 7) * 0.03 * walk); TG.rotation_euler = (0, 0, math.sin(t * 1.3) * 0.12 * walk); TG.scale = (1, 1, 1)
            for dr, r0 in zip(DROPS, (0.55, 0.75, 0.9)):                         # a água seca
                k = 1 - 0.85 * eio((t - S(2) + 0.2) / (WT(2, "encolhe") - S(2) + 0.6)); dr.scale = (k, k, 0.82 * k)
            FALL.location = (0, 0, 9)
            ck = CK_M1
        else:
            tw_ = WT(6, "água")
            fz = lerp(6.0, 0.4, clamp((t - (tw_ - 0.7)) / 0.7))
            FALL.location = (0, -0.1, fz); s_ = 1.0 if t < tw_ else max(0.01, 1 - (t - tw_) / 0.25); FALL.scale = (s_ * (1 + (1 - s_) * 1.5), s_ * (1 + (1 - s_) * 1.5), s_ * 0.6)
            for dr in DROPS: dr.scale = (1, 1, 0.82)
            walk = clamp((t - (tw_ + 1.6)) / 0.5)
            bounce = 0.25 * abs(math.sin((t - S(7)) * 4)) if t >= S(7) else 0
            TG.location = (0, -0.3 - 0.35 * max(0, t - tw_ - 1.6), math.sin(t * 7) * 0.03 * walk + bounce)
            TG.rotation_euler = (0, 0, math.sin(t * 1.3) * 0.12 * walk); TG.scale = (1, 1, 1)
            ck = CK_M2
        set_tg(t, d, walk)
        dist, az, el, lens = keyed(ck, t)
        tgt = Vector(TG.location) + Vector((0, -0.2, -0.25))
        CAM.data.dof.aperture_fstop = 2.8
    else:
        # espaço: cápsula em órbita, a tampa abre no vácuo; o herói (barrilzinho com olhinhos) vai pra bandeja
        u = t - T_SPACE
        CAP.location = (X0 + u * 0.35, 0, 0); CAP.rotation_euler = (0.05 * math.sin(u * 0.7), 0, 0.15 + u * 0.03)
        EARTH.rotation_euler = (0.3, 0.2, u * 0.02)
        LIDP.rotation_euler = (math.radians(115) * eio((t - WT(4, "expostos") + 0.3) / 0.8), 0, 0)
        bpy.context.view_layer.update()
        hero = CAP.matrix_world @ Vector((0, -0.2, 1.36))
        set_tg(t, 1.0, 0.0)
        TG.location = hero; TG.rotation_euler = (0, 0, CAP.rotation_euler.z + math.radians(10) + 0.3 * math.sin(u)); TG.scale = (0.15,) * 3
        dist, az, el, lens = keyed(CK_SP, t)
        w_cap = clamp((t - (S(4) + 0.2)) / 0.8)
        tgt = Vector(CAP.location).lerp(hero, w_cap)
        CAM.data.dof.aperture_fstop = 5.6
    A, E = math.radians(az), math.radians(el)
    TGT.location = tgt
    CAM.location = tgt + Vector((math.sin(A) * math.cos(E) * dist, -math.cos(A) * math.cos(E) * dist, math.sin(E) * dist)); CAM.data.lens = lens
    bpy.context.view_layer.update()
    pr["tg"] = proj(Vector(TG.location) + Vector((0, 0, 1.2 * TG.scale[2])))
    if space: pr["cap"] = proj(CAP.location)
    return pr

frames = [round(x * FPS) for x in TIMES] if TIMES else list(range(int(TOTAL * FPS) + 1))
t0 = time.time(); pj = open(os.path.join(OUT, "proj.jsonl"), "a")
for f in frames:
    t = f / FPS; pr = update(t); pr["f"] = f; pj.write(json.dumps(pr) + "\n"); pj.flush()
    sc.render.filepath = os.path.join(OUT, f"f{f:05d}.jpg"); bpy.ops.render.render(write_still=True)
    if f % 30 == 0: print("frame", f, round(time.time() - t0, 1), flush=True)
print("DONE", len(frames), round(time.time() - t0, 1))
