# Cena 3D (Blender/Cycles via bpy) — quanto a Terra viaja em um ano (virada 2026→2027). Quadros 540x960 a 15 fps.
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

M_VENUS = ramp_mat("venus", [(0.3, (0.55, 0.32, 0.12)), (0.5, (0.86, 0.66, 0.38)), (0.7, (0.98, 0.88, 0.62))], 2.6, (1, 1, 5), 0.6, 0.25)
M_EARTH = ramp_mat("earth", [(0.48, (0.03, 0.16, 0.55)), (0.52, (0.12, 0.5, 0.2)), (0.62, (0.28, 0.55, 0.22)), (0.7, (0.95, 0.95, 0.95))], 2.0, (1, 1, 1), 0.35, 0.1, coat=0.5)
M_SUN = ramp_mat("sun", [(0.35, (1.0, 0.22, 0.01)), (0.65, (1.0, 0.62, 0.12))], 4.0, (1, 1, 1), 0.5, 0, emit=0.9)
M_EYE = mat("eye", (0.95, 0.95, 0.95), 0.2); M_PUP = mat("pup", (0.01, 0.01, 0.02), 0.1); M_MOUTH = mat("mouth", (0.12, 0.02, 0.03), 0.4)
M_FLAG = mat("flag", (0.85, 0.03, 0.05), 0.4, emit=(1, 0.05, 0.05), estr=0.5); M_POLE = mat("pole", (0.9, 0.9, 0.95), 0.25)
M_ORB = mat("orb", (0.6, 0.7, 1), 0.5, emit=(0.4, 0.55, 1.0), estr=0.9)
M_TRAIL = mat("trail", (1, 0.6, 0.2), 0.5, emit=(1, 0.55, 0.15), estr=6.0)
M_ARV = mat("arv", (1, 0.45, 0.05), 0.4, emit=(1, 0.4, 0.05), estr=2.2)
M_ARE = mat("are", (0.1, 0.6, 1.0), 0.4, emit=(0.1, 0.6, 1.0), estr=2.2)
M_GROUND = ramp_mat("ground", [(0.35, (0.16, 0.07, 0.03)), (0.55, (0.42, 0.2, 0.08)), (0.75, (0.62, 0.36, 0.16))], 3.0, (1, 1, 1), 0.85, 0.6)
M_ROCK = ramp_mat("rock", [(0.3, (0.12, 0.06, 0.04)), (0.7, (0.4, 0.22, 0.12))], 6.0, (1, 1, 1), 0.8, 0.7)
M_BUDDY = mat("buddy", (0.55, 0.85, 0.95), 0.4, coat=0.3)
# halo do Sol: brilho que some na borda
M_HALO = bpy.data.materials.new("halo"); M_HALO.use_nodes = True; nt = M_HALO.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs["Facing"], inv.inputs[1])
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; nt.links.new(inv.outputs[0], pw.inputs[0])
ml = nt.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 5.0; nt.links.new(pw.outputs[0], ml.inputs[0])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, 0.38, 0.06, 1); nt.links.new(ml.outputs[0], em.inputs["Strength"])
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ad = nt.nodes.new("ShaderNodeAddShader")
nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
# céu de Vênus visto do chão (nuvens grossas alaranjadas), força muda com o dia/noite
M_SKY = bpy.data.materials.new("sky"); M_SKY.use_nodes = True; nt = M_SKY.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tco = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tco.outputs["Object"], sep.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0; mr.inputs["From Max"].default_value = 60
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
el[0].position, el[0].color = 0.0, (1.0, 0.5, 0.16, 1); el[1].position, el[1].color = 0.8, (0.28, 0.1, 0.05, 1)
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
cn = nt.nodes.new("ShaderNodeTexNoise"); cn.inputs["Scale"].default_value = 0.08; nt.links.new(tco.outputs["Object"], cn.inputs["Vector"])
mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = 'MULTIPLY'; mul.inputs["Fac"].default_value = 0.45
nt.links.new(cr.outputs["Color"], mul.inputs[1]); nt.links.new(cn.outputs["Fac"], mul.inputs[2])
nt.links.new(mul.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], o.inputs[0])
SKY_EM = em

def sphere(name, r, m, loc=(0, 0, 0), seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc)
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(m); bpy.ops.object.shade_smooth(); return ob

def curve(name, pts, radius, m, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    ob = link(bpy.data.objects.new(name, cu)); ob.data.materials.append(m); return ob

def face(r, name):
    """olhinhos 3D + sorriso num empty que sempre olha pra câmera (o planeta gira por baixo)"""
    f = link(bpy.data.objects.new(name, None))
    for dx in (-1, 1):
        e = sphere(name + "e", r * 0.24, M_EYE, (dx * r * 0.34, -r * 0.9, r * 0.24), 24); e.parent = f
        p = sphere(name + "p", r * 0.12, M_PUP, (dx * r * 0.34, -r * 1.1, r * 0.22), 16); p.parent = f
    pts = [(math.sin(a) * r * 0.32, -math.cos(a * 0.3) * r * 0.985 - 0.02 * r, -r * 0.18 - math.cos(a) * r * 0.12) for a in [lerp(-1.1, 1.1, k / 10) for k in range(11)]]
    mo = curve(name + "m", pts, r * 0.035, M_MOUTH); mo.parent = f
    return f


# ---------------------------------------------------------------- objetos
M_PLANE = mat("plane", (0.92, 0.93, 0.95), 0.3, coat=0.5); M_PLANE2 = mat("plane2", (0.85, 0.1, 0.12), 0.35)
M_EQ = mat("eq", (1, 0.85, 0.2), 0.4, emit=(1, 0.8, 0.15), estr=4.0)
M_CLOUD = bpy.data.materials.new("cloud"); M_CLOUD.use_nodes = True; nt = M_CLOUD.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); tco = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 6; nt.links.new(tco.outputs["Object"], nz.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[1].position = 0.68
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (1, 1, 1, 1); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(cr.outputs["Color"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(dif.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], o.inputs[0])
M_ATM = bpy.data.materials.new("atm"); M_ATM.use_nodes = True; nt = M_ATM.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.3, 0.6, 1.0, 1); em.inputs["Strength"].default_value = 0.7
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
FW_COLS = [(1, 0.3, 0.3), (1, 0.85, 0.2), (0.3, 0.7, 1), (0.5, 1, 0.4), (1, 0.4, 0.9)]
M_FW = [mat("fw%d" % i, c, 0.5, emit=c, estr=3.5) for i, c in enumerate(FW_COLS)]

SUN = sphere("sun", 2.4, M_SUN); HALO = sphere("halo", 3.6, M_HALO, seg=48)
R_ORB = 8.0
EARTH = sphere("earth", 1.0, M_EARTH, seg=96); FACE_E = face(1.0, "fe")
CLOUDS = sphere("clouds", 1.03, M_CLOUD, seg=64); ATM = sphere("atm", 1.09, M_ATM, seg=64)
bpy.ops.mesh.primitive_torus_add(major_radius=1.045, minor_radius=0.022, major_segments=96, minor_segments=8); EQ = bpy.context.object
EQ.data.materials.append(M_EQ)
ORBIT = curve("orbit", [(math.cos(a) * R_ORB, math.sin(a) * R_ORB, 0) for a in [k / 160 * 2 * math.pi for k in range(160)]], 0.03, M_ORB, cyclic=True)
TH0 = math.radians(215)
TRAIL = curve("trail", [(math.cos(TH0 + a) * R_ORB, math.sin(TH0 + a) * R_ORB, 0) for a in [k / 160 * 2 * math.pi for k in range(161)]], 0.07, M_TRAIL)
TRAIL.data.bevel_factor_end = 0.0

# avião simples que voa na linha do Equador (mais devagar que o chão gira)
PLANE = link(bpy.data.objects.new("PLANE", None))
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.42, rotation=(0, math.radians(90), 0)); f_ = bpy.context.object; f_.data.materials.append(M_PLANE); f_.parent = PLANE
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0.21, 0, 0)); n_ = bpy.context.object; n_.scale = (1.6, 1, 1); n_.data.materials.append(M_PLANE); n_.parent = PLANE
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.02, 0, 0)); w_ = bpy.context.object; w_.scale = (0.09, 0.44, 0.012); w_.data.materials.append(M_PLANE); w_.parent = PLANE
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.18, 0, 0.06)); t_ = bpy.context.object; t_.scale = (0.06, 0.012, 0.1); t_.data.materials.append(M_PLANE2); t_.parent = PLANE
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.18, 0, 0.01)); s_ = bpy.context.object; s_.scale = (0.05, 0.16, 0.01); s_.data.materials.append(M_PLANE); s_.parent = PLANE
PLANE_PARTS = list(PLANE.children)

# fogos de artifício (bolinhas que brilham e se espalham)
rnd = random.Random(11); FW = []
for b in range(5):
    center = Vector((rnd.uniform(-1.7, 1.7), rnd.uniform(0.5, 1.5), rnd.uniform(1.3, 2.3))); t0 = b * 0.45
    for i in range(26):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        sp = sphere("fw", 0.07, M_FW[b % 5], (0, 0, 0), 8); FW.append((sp, center, d, t0))

bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); SUNL = bpy.context.object; SUNL.data.energy = 9000; SUNL.data.shadow_soft_size = 2.4
SUNL.data.color = (1, 0.92, 0.8)

# ---------------------------------------------------------------- câmera
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM; CAM.data.lens = 40
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 36
CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 5.6
bpy.ops.object.light_add(type='AREA', location=(1.6, 1.4, 0.5)); FILL = bpy.context.object; FILL.data.energy = 140; FILL.data.size = 3; FILL.parent = CAM
FILL.data.color = (0.85, 0.9, 1.0); FILL.rotation_euler = (math.radians(-20), math.radians(25), 0)
TGT = link(bpy.data.objects.new("tgt", None))
tcn = CAM.constraints.new('TRACK_TO'); tcn.target = TGT; tcn.track_axis = 'TRACK_NEGATIVE_Z'; tcn.up_axis = 'UP_Y'
CAM.data.dof.focus_object = TGT
c = FACE_E.constraints.new('TRACK_TO'); c.target = CAM; c.track_axis = 'TRACK_NEGATIVE_Y'; c.up_axis = 'UP_Z'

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

def earth_theta(t):
    """a Terra dá a volta inteira no Sol durante a frase 1 (até o fim da frase) e segue devagar depois"""
    t0, t1 = WT(1, "cerca") + 0.2, S(2) - 0.2
    p = eio((t - t0) / (t1 - t0))
    extra = 0.035 * max(0, t - t1)
    return TH0 + 2 * math.pi * p + extra, p

# chaves de câmera: (tempo, dist, azimute, elevação, peso_alvo_sol, lente)
CK = [(0.0, 5.4, -50, 12, 0.0, 26), (S(1) - 0.2, 6.0, -25, 18, 0.0, 28),
      (S(1) + 1.2, 34, 20, 64, 1.0, 28), (S(2) - 0.4, 34, -20, 68, 1.0, 28),
      (S(2) + 0.8, 6.5, 85, 8, 0.0, 30), (S(3) - 0.2, 6.0, 100, 10, 0.0, 30),
      (S(3) + 0.9, 4.2, 20, 18, 0.0, 34), (S(4) - 0.2, 4.0, -15, 14, 0.0, 34),
      (S(5) + 0.3, 3.4, -35, 18, 0.0, 34), (S(6) - 0.2, 3.0, 20, 10, 0.0, 36),
      (S(6) + 0.8, 5.6, 10, 12, 0.0, 30), (TOTAL, 6.4, -20, 10, 0.0, 30)]

def update(t):
    th, po = earth_theta(t)
    ep = Vector((math.cos(th) * R_ORB, math.sin(th) * R_ORB, 0))
    dist, az, el, w, lens = keyed(CK, t)
    sv = 1 + 1.0 * w
    for ob in (EARTH, FACE_E, CLOUDS, ATM, EQ):
        ob.location = ep; ob.scale = (sv, sv, sv)
    spin = 0.9 * t if t < S(3) else 0.9 * S(3) + 2.2 * (t - S(3))          # na frase 3 o giro aparece bem
    EARTH.rotation_euler = (0, 0, spin); CLOUDS.rotation_euler = (0, 0, spin * 1.02); EQ.rotation_euler = (0, 0, 0)
    TRAIL.data.bevel_factor_end = clamp(po)
    show([TRAIL], po > 0.005 and t < S(2) + 0.5)
    show([ORBIT], S(1) - 0.3 < t < S(2) + 0.5)
    keq = clamp((t - WT(3, "equador") + 0.3) / 0.5) * (1 - clamp((t - S(4) - 0.3) / 0.4))
    show([EQ], keq > 0.01); EQ.scale = (sv, sv, sv * max(0.05, keq))
    # avião: na frase 3 voa no Equador com metade da velocidade do chão; na frase 5 a câmera vai junto com ele
    pl_on = (WT(3, "avião") - 0.6 < t < S(4) + 0.4) or (S(5) - 0.3 < t < S(6) + 0.2)
    show(PLANE_PARTS, pl_on)
    a_pl = spin * 0.5 + 1.2
    big = clamp((t - (S(5) - 0.3)) / 0.5) if t > S(4) else 0.0
    rpl = lerp(1.18, 1.45, big) * sv; PLANE.scale = (lerp(1, 2.2, big),) * 3
    PLANE.location = ep + Vector((math.cos(a_pl) * rpl, math.sin(a_pl) * rpl, 0))
    PLANE.rotation_euler = (math.radians(4) * math.sin(t * 2), 0, a_pl + math.pi / 2)
    # fogos no final
    for sp, center, d, t0 in FW:
        u = t - (WT(6, "feliz") - 0.2 + t0)
        on = 0 < u < 1.6
        sp.hide_render = not on
        if on:
            sp.location = ep + center + d * (1.4 * eo(u / 1.2)) + Vector((0, 0, -0.3 * u * u))
            s_ = max(0.01, 1 - u / 1.6); sp.scale = (s_, s_, s_)
    T_F = WT(6, "feliz")
    bob = 0.12 * abs(math.sin((t - T_F) * 3.2)) if t > T_F else 0
    for ob in (EARTH, FACE_E, CLOUDS, ATM, EQ): ob.location = ep + Vector((0, 0, bob))
    A, E = math.radians(az), math.radians(el)
    if S(5) - 0.3 < t < S(6) - 0.2:
        tgt = Vector(PLANE.location).lerp(ep, 0.15)                           # acompanha o avião
    else:
        tgt = ep * (1 - w)
    TGT.location = tgt
    CAM.location = tgt + Vector((math.sin(A) * math.cos(E) * dist, -math.cos(A) * math.cos(E) * dist, math.sin(E) * dist))
    CAM.data.lens = lens; CAM.data.dof.aperture_fstop = 8 if w < 0.5 else 22
    bpy.context.view_layer.update()
    return {"earth": proj(ep + Vector((0, 0, 1.0 * sv))), "plane": proj(PLANE.location)}

frames = [round(x * FPS) for x in TIMES] if TIMES else list(range(int(TOTAL * FPS) + 1))
t0 = time.time(); pj = open(os.path.join(OUT, "proj.jsonl"), "a")
for f in frames:
    t = f / FPS; pr = update(t); pr["f"] = f; pj.write(json.dumps(pr) + "\n"); pj.flush()
    sc.render.filepath = os.path.join(OUT, f"f{f:05d}.jpg"); bpy.ops.render.render(write_still=True)
    if f % 30 == 0: print("frame", f, round(time.time() - t0, 1), flush=True)
print("DONE", len(frames), round(time.time() - t0, 1))
