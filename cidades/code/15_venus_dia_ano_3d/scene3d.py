# Cena 3D (Blender/Cycles via bpy) — em Vênus um dia dura mais que um ano. Quadros 540x960 a 15 fps.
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
T_SURF = WT(4, "lá") - 0.25          # mergulho pra superfície de Vênus
T_BACK = S(6) - 0.15                  # volta pro espaço no final
T_RISE1, T_SET1 = WT(4, "nasce") - 0.2, WE(4, "leste") + 0.2
T_RISE2 = WT(5, "dezessete")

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
M_SUN = ramp_mat("sun", [(0.35, (1.0, 0.22, 0.01)), (0.65, (1.0, 0.62, 0.12))], 4.0, (1, 1, 1), 0.5, 0, emit=1.3)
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

# ---------------------------------------------------------------- espaço
SUN = sphere("sun", 2.4, M_SUN); HALO = sphere("halo", 3.6, M_HALO, seg=48)
R_ORB = 8.0
VENUS = sphere("venus", 1.0, M_VENUS, seg=96); FACE_V = face(1.0, "fv")
FROOT = link(bpy.data.objects.new("froot", None)); FROOT.parent = VENUS; FROOT.rotation_euler = (math.radians(-60), 0, 0)
bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.8, location=(0, -1.35, 0.0), rotation=(math.radians(90), 0, 0)); POLE = bpy.context.object
POLE.data.materials.append(M_POLE); POLE.parent = FROOT
bpy.ops.mesh.primitive_plane_add(size=0.46, location=(0.26, -1.62, 0.0), rotation=(math.radians(90), 0, 0)); FLAG = bpy.context.object
FLAG.scale = (1.15, 0.7, 1); FLAG.data.materials.append(M_FLAG); FLAG.parent = FROOT
EARTH = sphere("earth", 1.0, M_EARTH, seg=96); FACE_E = face(1.0, "fe")
ORBIT = curve("orbit", [(math.cos(a) * R_ORB, math.sin(a) * R_ORB, 0) for a in [k / 160 * 2 * math.pi for k in range(160)]], 0.03, M_ORB, cyclic=True)
TH0 = math.radians(200)
TRAIL = curve("trail", [(math.cos(TH0 + a) * R_ORB, math.sin(TH0 + a) * R_ORB, 0) for a in [k / 160 * 2 * math.pi for k in range(161)]], 0.07, M_TRAIL)
TRAIL.data.bevel_factor_end = 0.0

def arrow(name, m, direction):
    """seta curva em volta do equador; direction +1 = anti-horário visto de cima"""
    e = link(bpy.data.objects.new(name, None)); r = 1.32; span = math.radians(250)
    angs = [direction * span * k / 30 for k in range(31)]
    c = curve(name + "c", [(math.cos(a) * r, math.sin(a) * r, 0) for a in angs], 0.06, m); c.parent = e
    a = angs[-1]; tang = Vector((-math.sin(a), math.cos(a), 0)) * direction
    bpy.ops.mesh.primitive_cone_add(radius1=0.17, depth=0.38, location=(math.cos(a) * r, math.sin(a) * r, 0)); tip = bpy.context.object
    tip.rotation_euler = tang.to_track_quat('Z', 'Y').to_euler(); tip.data.materials.append(m); tip.parent = e
    tip.location = Vector((math.cos(a) * r, math.sin(a) * r, 0)) + tang * 0.15
    return e
ARR_V = arrow("arrv", M_ARV, -1); ARR_E = arrow("arre", M_ARE, +1)

bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); SUNL = bpy.context.object; SUNL.data.energy = 9000; SUNL.data.shadow_soft_size = 2.4
SUNL.data.color = (1, 0.92, 0.8)

# ---------------------------------------------------------------- superfície de Vênus (longe do espaço)
X0 = 400.0
bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=220, size=140, location=(X0, 40, 0)); GROUND = bpy.context.object
GROUND.data.materials.append(M_GROUND); bpy.ops.object.shade_smooth()
gt = bpy.data.textures.new("gt", 'CLOUDS'); gt.noise_scale = 3.0; dm = GROUND.modifiers.new("d", 'DISPLACE'); dm.texture = gt; dm.strength = 1.1
dm.texture_coords = 'GLOBAL'
rnd = random.Random(5); ROCKS = []
for i in range(16):
    x = rnd.uniform(-14, 14); y = rnd.uniform(4, 40); s = rnd.uniform(0.3, 1.4) * (1 + y / 25)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=s, location=(X0 + x, y, 0.1)); r_ = bpy.context.object
    r_.scale = (1, rnd.uniform(0.7, 1.2), rnd.uniform(0.45, 0.8)); r_.rotation_euler = (0, 0, rnd.uniform(0, 6)); r_.data.materials.append(M_ROCK)
    t_ = bpy.data.textures.new("rt%d" % i, 'CLOUDS'); t_.noise_scale = 0.5; d_ = r_.modifiers.new("d", 'DISPLACE'); d_.texture = t_; d_.strength = s * 0.35
    ROCKS.append(r_)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.75, location=(X0 + 0.6, 4.2, 0.15)); SEAT = bpy.context.object
SEAT.scale = (1.3, 1.0, 0.55); SEAT.data.materials.append(M_ROCK); ROCKS.append(SEAT)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.55, location=(X0 + 0.6, 4.2, 1.1)); BUDDY = bpy.context.object
BUDDY.data.materials.append(M_BUDDY); bpy.ops.object.shade_smooth(); BUDDY.scale = (1, 1, 1.08)
for dx in (-1, 1):
    e = sphere("be", 0.14, M_EYE, (X0 + 0.6 + dx * 0.19, 4.2 - 0.47, 1.25), 20); e.parent = BUDDY; e.matrix_parent_inverse = BUDDY.matrix_world.inverted()
    p = sphere("bp", 0.07, M_PUP, (X0 + 0.6 + dx * 0.19, 4.2 - 0.59, 1.26), 12); p.parent = BUDDY; p.matrix_parent_inverse = BUDDY.matrix_world.inverted()
DOME = sphere("dome", 90, M_SKY, (X0, 30, 0), 48)
SSUN = sphere("ssun", 3.0, mat("ssun", (1, 0.7, 0.3), 0.5, emit=(1, 0.62, 0.22), estr=2.2), (X0, 70, 0), 32)
SHALO = sphere("shalo", 7.5, M_HALO, (X0, 70, 0), 32)
bpy.ops.object.light_add(type='SUN', location=(X0, 0, 20)); SLAMP = bpy.context.object; SLAMP.data.angle = math.radians(8); SLAMP.data.color = (1, 0.7, 0.45)
SURF = [GROUND, DOME, SSUN, SHALO, SLAMP, BUDDY, *ROCKS] + list(BUDDY.children)
SPACE = [SUN, HALO, VENUS, POLE, FLAG, EARTH, ORBIT, TRAIL, SUNL] + list(FACE_V.children) + list(FACE_E.children) + list(ARR_V.children) + list(ARR_E.children)

# ---------------------------------------------------------------- câmera
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM; CAM.data.lens = 40
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 36
CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 4.0
bpy.ops.object.light_add(type='AREA', location=(1.6, 1.4, 0.5)); FILL = bpy.context.object; FILL.data.energy = 140; FILL.data.size = 3; FILL.parent = CAM
FILL.data.color = (0.85, 0.9, 1.0); FILL.rotation_euler = (math.radians(-20), math.radians(25), 0)
TGT = link(bpy.data.objects.new("tgt", None))
tcn = CAM.constraints.new('TRACK_TO'); tcn.target = TGT; tcn.track_axis = 'TRACK_NEGATIVE_Z'; tcn.up_axis = 'UP_Y'
CAM.data.dof.focus_object = TGT
for f_ in (FACE_V, FACE_E):
    c = f_.constraints.new('TRACK_TO'); c.target = CAM; c.track_axis = 'TRACK_NEGATIVE_Y'; c.up_axis = 'UP_Z'

def show(obs, v):
    for ob in obs: ob.hide_render = not v

def venus_theta(t):
    """Vênus dá a volta no Sol durante a frase 2 (de 'volta' até o fim da frase)"""
    p = eio((t - WT(2, "volta")) / (S(3) - 0.25 - WT(2, "volta")))
    return TH0 + 2 * math.pi * p, p

def venus_spin(t):
    """giro de Vênus em torno de si (sentido horário visto de cima = ao contrário da Terra)"""
    p1 = eio((t - WT(1, "volta")) / (WE(1, "três") - WT(1, "volta")))       # frase 1: um giro inteiro = 243 dias
    _, po = venus_theta(t)
    p2 = po * 225 / 243                                                         # frase 2: enquanto dá a volta no Sol só gira 93%
    extra = 0.18 * max(0, t - S(4))                                             # depois: continua girando devagar
    return -2 * math.pi * (p1 + p2) - extra

# chaves da câmera no espaço: (tempo, dist, azimute, elevação, peso_alvo_sol, lente)
CK = [(0.0, 5.8, -50, 12, 0.0, 26), (S(1) - 0.2, 5.0, -30, -4, 0.0, 30), (WE(1, "terra"), 4.6, 40, 12, 0.0, 34),
      (S(2) + 0.7, 36, 30, 64, 1.0, 28), (S(3) - 0.3, 36, -15, 68, 1.0, 28), (S(3) + 0.9, 4.8, 35, 24, 0.0, 34),
      (S(4) + 0.2, 4.9, 20, 20, 0.0, 34), (S(4) + 1.0, 11.6, 10, 16, 0.0, 34), (T_SURF, 12.0, -10, 18, 0.0, 34)]
CK_END = [(T_BACK, 12.2, -30, 14, 0.0, 34), (TOTAL, 11.6, 10, 10, 0.0, 34)]

def keyed(keys, t):
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if t <= b[0] or i == len(keys) - 2:
            k = eio((t - a[0]) / max(1e-6, b[0] - a[0]))
            return [lerp(a[j], b[j], k) for j in range(1, len(a))]

def proj(p):
    v = world_to_camera_view(sc, CAM, Vector(p)); return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), v.z > 0]

def update(t):
    surf = T_SURF <= t < T_BACK
    show(SURF, surf); show(SPACE, not surf); FILL.hide_render = surf
    th, po = venus_theta(t)
    vp = Vector((math.cos(th) * R_ORB, math.sin(th) * R_ORB, 0))
    VENUS.location = vp; VENUS.rotation_euler = (math.radians(4), 0, venus_spin(t)); FACE_V.location = vp
    TRAIL.data.bevel_factor_end = clamp(po) if t < S(4) else 0.0
    show([TRAIL], (not surf) and po > 0.005 and t < S(3) + 0.2)
    show([ORBIT], (not surf) and S(2) - 0.5 < t < S(3) + 0.4)
    k_ar = clamp((t - (S(4) + 0.4)) / 0.5) * (1 - clamp((t - (T_SURF - 0.3)) / 0.3)) if t < T_BACK else clamp((t - T_BACK - 0.3) / 0.5)
    show(list(ARR_V.children), (not surf) and k_ar > 0.01)
    show(list(ARR_E.children), (not surf) and k_ar > 0.01)
    proj_out = {}
    if not surf:
        if t < T_BACK: dist, az, el, w, lens = keyed(CK, t)
        else: dist, az, el, w, lens = keyed(CK_END, t)
        A, E = math.radians(az), math.radians(el)
        sv = 1 + 1.0 * w; VENUS.scale = FACE_V.scale = (sv, sv, sv)   # na vista de cima Vênus fica maior pra dar pra ver
        # Terra entra pela esquerda na frase 4 e fica até o fim
        ke = eo((t - S(4)) / 1.0) if t < T_BACK else 1.0
        right = Vector((math.cos(A), math.sin(A), 0))
        ep = vp - right * lerp(11.0, 3.3, ke) + Vector((0, 0, 0.0))
        bob = 0.0
        if t >= T_BACK:
            bob = 0.18 * abs(math.sin((t - T_BACK) * 3.2))
            VENUS.location = vp + Vector((0, 0, 0.18 * abs(math.sin((t - T_BACK) * 3.2 + 1.3))))
            FACE_V.location = VENUS.location
        EARTH.location = ep + Vector((0, 0, bob)); FACE_E.location = EARTH.location
        EARTH.rotation_euler = (math.radians(-23), 0, 1.6 * t)
        show([EARTH] + list(FACE_E.children), ke > 0.02 and t >= S(4))
        if S(4) <= t: tgt = (Vector(VENUS.location) + Vector(EARTH.location)) / 2 * ke + vp * (1 - ke)
        else: tgt = vp * (1 - w) + Vector((0, 0, 0)) * w
        TGT.location = tgt
        CAM.location = tgt + Vector((math.sin(A) * math.cos(E) * dist, -math.cos(A) * math.cos(E) * dist, math.sin(E) * dist))
        CAM.data.lens = lens; CAM.data.dof.aperture_fstop = (5.6 if t < S(4) else 16) if w < 0.5 else 22
        ARR_V.location = VENUS.location; ARR_V.rotation_euler = (math.radians(4), 0, venus_spin(t) * 3)
        ARR_E.location = EARTH.location; ARR_E.rotation_euler = (math.radians(-23), 0, 1.6 * t)
        s_ = eo(k_ar); ARR_V.scale = ARR_E.scale = (s_, s_, s_)
        bpy.context.view_layer.update()
        proj_out = {"venus": proj(VENUS.location + Vector((0, 0, 1.0))), "earth": proj(EARTH.location + Vector((0, 0, 1.0)))}
    else:
        # câmera baixa olhando pro norte: o oeste fica à esquerda
        u = (t - T_SURF) / (T_BACK - T_SURF)
        CAM.location = (X0 + lerp(-1.0, 0.5, eio(u)), lerp(-0.6, 0.3, eio(u)), 1.7)
        TGT.location = (X0 + lerp(-0.4, 0.3, u), 40, 1.7 + 40 * math.tan(math.radians(6))); CAM.data.lens = 18; CAM.data.dof.aperture_fstop = 22
        # Sol: nasce no oeste (esquerda), cruza e se põe no leste (direita); noite; nasce de novo no oeste
        def arc(p):
            az = lerp(-24, 24, p); el = 21 * math.sin(math.pi * p) - 3
            return az, el
        if t < T_SET1: p = clamp((t - T_RISE1) / (T_SET1 - T_RISE1))
        elif t < T_RISE2 - 1.2: p = 1.0
        else: p = clamp((t - (T_RISE2 - 1.2)) / 9.0)
        if t < T_RISE1: p = 0.0
        az, el = arc(p)
        if t >= T_SET1 and t < T_RISE2 - 1.2: el = -12
        D = 75; A, E = math.radians(az), math.radians(el)
        sp_ = Vector((X0 + math.sin(A) * math.cos(E) * D, math.cos(A) * math.cos(E) * D, math.sin(E) * D))
        SSUN.location = SHALO.location = sp_
        day = clamp((el + 3) / 10)
        SKY_EM.inputs["Strength"].default_value = lerp(0.07, 1.25, day)
        SLAMP.data.energy = lerp(0.0, 3.5, day)
        SLAMP.rotation_euler = (Vector((X0, 0, 0)) - sp_).to_track_quat('-Z', 'Y').to_euler()
        # amiguinho sentado olhando o Sol
        BUDDY.rotation_euler = (math.radians(-8 + 6 * clamp(el / 30)), 0, math.radians(-az * 0.9))
        BUDDY.scale = (1, 1, 1.08 + 0.03 * math.sin(t * 5))
        bpy.context.view_layer.update()
        proj_out = {"sun": proj(sp_), "west": proj((X0 + math.sin(math.radians(-22)) * D, math.cos(math.radians(-22)) * D, 0)),
                    "east": proj((X0 + math.sin(math.radians(22)) * D, math.cos(math.radians(22)) * D, 0)), "day": day}
    return proj_out

frames = [round(x * FPS) for x in TIMES] if TIMES else list(range(int(TOTAL * FPS) + 1))
t0 = time.time(); pj = open(os.path.join(OUT, "proj.jsonl"), "a")
for f in frames:
    t = f / FPS; pr = update(t); pr["f"] = f; pj.write(json.dumps(pr) + "\n"); pj.flush()
    sc.render.filepath = os.path.join(OUT, f"f{f:05d}.jpg"); bpy.ops.render.render(write_still=True)
    if f % 30 == 0: print("frame", f, round(time.time() - t0, 1), flush=True)
print("DONE", len(frames), round(time.time() - t0, 1))
