# Cena 3D (Blender/Cycles via bpy) — como um osso quebrado se recupera. Renderiza quadros 540x960 a 15 fps.
# uso: python3 scene3d.py <out_dir> [t1,t2,...]   (sem lista de tempos = vídeo inteiro)
import bpy, bmesh, math, random, json, sys, os, time
from mathutils import Vector
TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
def S(n): return LINES[n]["start"]
def WT(n, i): return S(n) + LINES[n]["words"][i][1]
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def lerp(a, b, k): return a + (b - a) * k
FPS = 15
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
TIMES = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.render.use_persistent_data = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 4; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
BG = world.node_tree.nodes["Background"]

def mat(name, color, rough=0.45, emit=None, estr=0.0, coat=0.0, metallic=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    try: b.inputs["Coat Weight"].default_value = coat
    except Exception: pass
    try: b.inputs["Transmission Weight"].default_value = trans
    except Exception: pass
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    return m

def bump(m, scale=8.0, strength=0.35):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])

M_BONE = mat("bone", (0.82, 0.74, 0.58), 0.55); bump(M_BONE, 9, 0.4)
M_RBC = mat("rbc", (0.55, 0.02, 0.035), 0.3, coat=0.4)
M_WBC = mat("wbc", (0.86, 0.8, 0.96), 0.45); bump(M_WBC, 4, 0.25)
M_EYE = mat("eye", (0.95, 0.95, 0.95), 0.2); M_PUP = mat("pup", (0.01, 0.01, 0.02), 0.1)
M_VES = mat("ves", (0.45, 0.02, 0.05), 0.25, coat=0.6)
M_NEWV = mat("newv", (0.6, 0.04, 0.08), 0.25, coat=0.6)
M_BUILD = mat("build", (0.2, 0.45, 0.95), 0.35, coat=0.3)
M_CALLUS = mat("callus", (0.35, 0.6, 0.95), 0.35, trans=0.45)
M_OCL = mat("ocl", (0.55, 0.18, 0.65), 0.4); bump(M_OCL, 5, 0.3)
M_SPARK = mat("spark", (1, 1, 0.9), 0.3, emit=(1, 0.95, 0.7), estr=0.0)
M_FIB = mat("fib", (0.95, 0.8, 0.4), 0.4, emit=(1, 0.8, 0.4), estr=0.6)
M_DEB = mat("deb", (0.35, 0.32, 0.3), 0.8)
M_BOKEH = mat("bokeh", (0.9, 0.3, 0.4), 0.5, emit=(1, 0.35, 0.45), estr=1.2)
M_CRACK = mat("crack", (1, 0.1, 0.1), 0.5, emit=(1, 0.08, 0.06), estr=0.0)
# raio-X: brilho na borda (fresnel) + transparente no meio
M_XR = bpy.data.materials.new("xray"); M_XR.use_nodes = True; nt = M_XR.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.18
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.45, 0.75, 1, 1); em.inputs["Strength"].default_value = 6.0
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])

def link(obj):
    sc.collection.objects.link(obj); return obj

def bone_piece(name, z_far, z_near, sign, R=1.0, seed=1):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    me = bpy.data.meshes.new(name); bm = bmesh.new(); N = 56; rings = 26
    def jag(a): return 0.13 * math.sin(3 * a + ph[0]) + 0.08 * math.sin(7 * a + ph[1]) + 0.05 * math.sin(13 * a + ph[2])
    rows = []
    for k in range(rings + 1):
        u = k / rings; row = []
        for i in range(N):
            a = i / N * 2 * math.pi
            zn = z_near + sign * (jag(a) + 0.1)
            z = lerp(z_far, zn, u ** 0.6 if k < rings else 1.0)
            r = R * (1 + 0.04 * math.sin(z * 0.9 + a * 2) + 0.12 * max(0, (abs(z) - 6.5) / 2.5))
            row.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rows.append(row)
    for k in range(rings):
        for i in range(N):
            bm.faces.new([rows[k][i], rows[k][(i + 1) % N], rows[k + 1][(i + 1) % N], rows[k + 1][i]])
    c = bm.verts.new((0, 0, z_near + sign * 0.05))
    for i in range(N): bm.faces.new([rows[-1][i], rows[-1][(i + 1) % N], c] if sign < 0 else [rows[-1][(i + 1) % N], rows[-1][i], c])
    cf = bm.verts.new((0, 0, z_far))
    for i in range(N): bm.faces.new([rows[0][(i + 1) % N], rows[0][i], cf] if sign < 0 else [rows[0][i], rows[0][(i + 1) % N], cf])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); ob.data.materials.append(M_BONE)
    for p in ob.data.polygons: p.use_smooth = True
    md = ob.modifiers.new("sub", 'SUBSURF'); md.levels = 1; md.render_levels = 1
    return ob

UP = bone_piece("bone_up", 11, 0.16, -1, seed=3)
DN = bone_piece("bone_dn", -11, -0.16, 1, seed=9)
ULNA = bone_piece("ulna", 11, -11, 1, R=0.8, seed=5); ULNA.location.x = -2.9
HAND = []
for i in range(4):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.32, depth=3.2, location=(-2.2 + i * 1.3, 0, 13.2 + abs(i - 1.5) * 0.3), rotation=(0, (i - 1.5) * 0.12, 0))
    HAND.append(bpy.context.object)
bpy.ops.mesh.primitive_torus_add(major_radius=1.06, minor_radius=0.09, location=(0, 0, 0)); CRACK = bpy.context.object; CRACK.data.materials.append(M_CRACK)

# hemácia (disco bicôncavo = toro + centro achatado), malha compartilhada
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.11, major_segments=32, minor_segments=14); T = bpy.context.object
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, segments=24, ring_count=12); Cc = bpy.context.object; Cc.scale = (1, 1, 0.22)
bpy.ops.object.select_all(action='DESELECT'); T.select_set(True); Cc.select_set(True); bpy.context.view_layer.objects.active = T; bpy.ops.object.join()
RBC_ME = T.data; RBC_ME.materials.append(M_RBC)
for p in RBC_ME.polygons: p.use_smooth = True
bpy.data.objects.remove(T)
rnd = random.Random(7); RBCS = []
for i in range(80):
    ob = link(bpy.data.objects.new(f"rbc{i}", RBC_ME))
    if i < 18: r = rnd.uniform(0.0, 0.85); z = rnd.uniform(-0.2, 0.2)
    else: r = rnd.uniform(1.02, 1.55); z = rnd.uniform(-0.6, 0.6)
    a = rnd.uniform(0, 2 * math.pi)
    ob["home"] = (math.cos(a) * r, math.sin(a) * r, z); ob["rot"] = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
    ob["sp"] = rnd.uniform(0.3, 1.0); ob["src"] = (math.cos(a) * 1.1, math.sin(a) * 1.1, rnd.choice([-2.5, 2.5]))
    RBCS.append(ob)

def eyes_on(parent, r, look=(0, -1, 0)):
    out = []
    for dx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.26, segments=20, ring_count=10, location=(dx * r * 0.33, -r * 0.88, r * 0.22))
        e = bpy.context.object; e.data.materials.append(M_EYE); bpy.ops.object.shade_smooth(); e.parent = parent
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.13, segments=16, ring_count=8, location=(dx * r * 0.33, -r * 1.08, r * 0.2))
        p = bpy.context.object; p.data.materials.append(M_PUP); bpy.ops.object.shade_smooth(); p.parent = parent
        out += [e, p]
    return out

def blob(name, r, m, seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r); ob = bpy.context.object; ob.name = name; ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    tx = bpy.data.textures.new(name + "tx", 'CLOUDS'); tx.noise_scale = 0.6 + seed * 0.05
    d = ob.modifiers.new("d", 'DISPLACE'); d.texture = tx; d.strength = r * 0.18; d.mid_level = 0.5
    return ob

WBCS = []
for i in range(5):
    w = blob(f"wbc{i}", 0.34, M_WBC, i); eyes_on(w, 0.34)
    a = -1.2 + i * 0.55
    w["home"] = (math.cos(a - 1.57) * 1.55, math.sin(a - 1.57) * 1.55, -0.45 + i * 0.22); w["src"] = (math.cos(a - 1.57) * 4.5, math.sin(a - 1.57) * 4.5 - 1, (i - 2) * 1.6)
    WBCS.append(w)
DEB = []
for i in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.06, 0.12)); d = bpy.context.object; d.data.materials.append(M_DEB)
    a = rnd.uniform(-2.6, -0.5); r = rnd.uniform(1.0, 1.4); d.location = (math.cos(a) * r, math.sin(a) * r, rnd.uniform(-0.4, 0.4)); d.rotation_euler = (rnd.random() * 6, rnd.random() * 6, 0)
    d.scale = (1, 0.7, 0.8); DEB.append(d)

def curve(name, pts, radius, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    ob = link(bpy.data.objects.new(name, cu)); ob.data.materials.append(m)
    return ob

def surf(a, r, z): return (math.cos(a) * r, math.sin(a) * r, z)
VES = []
for a in (-1.9, -1.2):
    VES.append(curve("vup", [surf(a + 0.05 * math.sin(z), 1.03, z) for z in [0.35 + k * 0.5 for k in range(22)]], 0.075, M_VES))
    VES.append(curve("vdn", [surf(a + 0.05 * math.sin(z), 1.03, -z) for z in [0.35 + k * 0.5 for k in range(22)]], 0.075, M_VES))
NEWV = []
for j, a in enumerate((-1.95, -1.5, -1.1)):
    pts = [surf(a + 0.15 * math.sin(u * 3.14), 1.08 + 0.25 * math.sin(u * 3.14), lerp(-0.9, 0.9, u)) for u in [k / 14 for k in range(15)]]
    c = curve(f"nv{j}", pts, 0.055, M_NEWV); c.data.bevel_factor_end = 0.0; c["pts"] = pts; NEWV.append(c)
FIB = []
for i in range(22):
    a1 = rnd.uniform(-2.8, -0.3); a2 = a1 + rnd.uniform(-0.6, 0.6)
    p1 = surf(a1, rnd.uniform(1.0, 1.45), rnd.uniform(-0.5, 0.5)); p2 = surf(a2, rnd.uniform(1.0, 1.45), rnd.uniform(-0.5, 0.5))
    mid = tuple((p1[k] + p2[k]) / 2 for k in range(3)); mid = (mid[0] * 1.08, mid[1] * 1.08, mid[2])
    c = curve(f"fib{i}", [p1, mid, p2], 0.012, M_FIB); c.data.bevel_factor_end = 0.0; FIB.append(c)

BUILDERS = []
for i in range(6):
    bpy.ops.mesh.primitive_cube_add(size=0.36); b = bpy.context.object; b.name = f"build{i}"; b.data.materials.append(M_BUILD)
    bv = b.modifiers.new("bv", 'BEVEL'); bv.width = 0.1; bv.segments = 4; bpy.ops.object.shade_smooth(); b.scale = (1, 1, 0.8)
    eyes_on(b, 0.2); BUILDERS.append(b)

bpy.ops.mesh.primitive_torus_add(major_radius=1.1, minor_radius=0.42, major_segments=64, minor_segments=24); CALLUS = bpy.context.object
CALLUS.data.materials.append(M_CALLUS); bpy.ops.object.shade_smooth()
tx = bpy.data.textures.new("ctx", 'CLOUDS'); tx.noise_scale = 0.4; dm = CALLUS.modifiers.new("d", 'DISPLACE'); dm.texture = tx; dm.strength = 0.08
SPARKS = []
for i in range(22):
    a = rnd.uniform(-2.9, -0.2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, segments=10, ring_count=6, location=surf(a, 1.5, rnd.uniform(-0.45, 0.45)))
    s = bpy.context.object; s.data.materials.append(M_SPARK); SPARKS.append(s)
OCL = blob("ocl", 0.55, M_OCL, 3); eyes_on(OCL, 0.55)
# bokeh (fundo fora de foco)
BOK = []
for i in range(16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(0.3, 0.9), segments=16, ring_count=8, location=(rnd.uniform(-9, 9), rnd.uniform(7, 16), rnd.uniform(-9, 9)))
    b = bpy.context.object; b.data.materials.append(M_BOKEH); BOK.append(b)

bpy.ops.object.light_add(type='AREA', location=(-4, -6, 5)); KEY = bpy.context.object; KEY.data.energy = 900; KEY.data.size = 5
KEY.rotation_euler = (math.radians(55), 0, math.radians(-35))
bpy.ops.object.light_add(type='AREA', location=(5, 3, -2)); RIM = bpy.context.object; RIM.data.energy = 600; RIM.data.size = 4; RIM.data.color = (1, 0.55, 0.6)
RIM.rotation_euler = (math.radians(100), 0, math.radians(120))
bpy.ops.object.light_add(type='POINT', location=(0, -2.2, 0)); INF = bpy.context.object; INF.data.color = (1, 0.15, 0.1); INF.data.shadow_soft_size = 1.0
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM; CAM.data.lens = 50
CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.0
TGT = bpy.data.objects.new("tgt", None); link(TGT)
tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
CAM.data.dof.focus_object = TGT

def show(ob, v):
    ob.hide_render = not v
    for ch in ob.children: ch.hide_render = not v

CAMKEYS = [(0.0, 30, 0, 0, 3.0), (3.4, 9.5, 0, 0, 0.0), (S(1) - 0.15, 8.0, -28, 6, 0.0), (S(2), 7.0, -12, 4, 0.0), (S(3), 7.2, 4, 2, 0.0),
           (S(4), 6.9, 14, 6, 0.0), (S(5), 6.6, 24, 4, 0.0), (S(6), 5.6, 8, 10, 0.1), (S(7), 8.2, -6, 4, 0.0), (TOTAL, 8.8, -10, 4, 0.0)]
def cam_at(t):
    for i in range(len(CAMKEYS) - 1):
        a, b = CAMKEYS[i], CAMKEYS[i + 1]
        if t <= b[0] or i == len(CAMKEYS) - 2:
            k = eio((t - a[0]) / max(1e-6, b[0] - a[0])) if i != 1 else eio((t - a[0]) / (b[0] - a[0]))
            return [lerp(a[j], b[j], k) for j in range(1, 5)]

def update(t):
    xray = t < S(1) - 0.15
    dist, az, el, tz = cam_at(t)
    if xray and t > 3.4: dist = lerp(9.5, 8.0, eio((t - 3.4) / 0.3))
    A, E = math.radians(az), math.radians(el)
    TGT.location = (0, 0, tz)
    CAM.location = (math.sin(A) * math.cos(E) * dist, -math.cos(A) * math.cos(E) * dist, tz + math.sin(E) * dist)
    CAM.data.dof.aperture_fstop = 8.0 if xray else 2.0
    for ob in (UP, DN, ULNA): ob.data.materials[0] = M_XR if xray else M_BONE
    show(ULNA, xray)
    for h in HAND:
        show(h, xray)
        if len(h.data.materials) == 0: h.data.materials.append(M_XR)
    show(CRACK, xray)
    for v in VES: v.hide_render = xray
    M_CRACK.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 + 3 * math.sin(t * 8)
    BG.inputs[0].default_value = (0.0, 0.01, 0.03, 1) if xray else (0.22, 0.012, 0.03, 1); BG.inputs[1].default_value = 1.0 if xray else 0.55
    KEY.hide_render = xray; RIM.hide_render = xray
    for b in BOK: b.hide_render = xray
    # coágulo
    hem = clamp((t - WT(1, 4)) / 2.6); soft = clamp((t - WT(4, 3)) / 1.6); hard = clamp((t - WT(5, 8)) / 2.0)
    n = int(len(RBCS) * hem)
    for i, ob in enumerate(RBCS):
        vis = (not xray) and i < n and soft < 0.98
        ob.hide_render = not vis
        if vis:
            k = clamp((hem * len(RBCS) - i) / 6.0); hx, hy, hz = ob["home"]; sx, sy, sz = ob["src"]
            ob.location = (lerp(sx, hx, eo(k)), lerp(sy, hy, eo(k)), lerp(sz, hz, eo(k)) + 0.03 * math.sin(t * 2 + i))
            r0 = ob["rot"]; ob.rotation_euler = (r0[0] + t * 0.3 * ob["sp"], r0[1] + t * 0.2, r0[2])
            sc_ = 1.0 - soft; ob.scale = (sc_, sc_, sc_)
    kf = clamp((t - WT(1, 10)) / 0.8) * (1 - soft)
    for f in FIB:
        f.hide_render = xray or kf <= 0.01; f.data.bevel_factor_end = kf
    # inflamação + células de defesa + restos
    ki = clamp((t - WT(2, 5)) / 0.6) * (1 - clamp((t - S(3)) / 1.5))
    INF.data.energy = 0 if xray else 220 * ki * (0.85 + 0.15 * math.sin(t * 5))
    clean = clamp((t - WT(2, 13)) / 1.2)
    for i, d in enumerate(DEB): d.hide_render = xray or t < S(1) or (i / len(DEB) < clean)
    kw = clamp((t - WT(2, 8) + 0.2) / 1.4); gone = clamp((t - S(3) - 0.6) / 1.0)
    for i, w in enumerate(WBCS):
        vis = (not xray) and kw > 0 and gone < 1 and t < S(7)
        show(w, vis)
        if vis:
            hx, hy, hz = w["home"]; sx, sy, sz = w["src"]; k = eo(kw)
            w.location = (lerp(sx, hx, k) * (1 + gone * 1.5), lerp(sy, hy, k) * (1 + gone * 1.5), lerp(sz, hz, k) + 0.05 * math.sin(t * 3 + i))
            w.rotation_euler = (0.1 * math.sin(t * 2 + i), 0, -math.atan2(w.location.x, -w.location.y) * 0.0 + 0.15 * math.sin(t + i))
            s = 1 - gone; w.scale = (s, s, s)
    # vasos novos + células de reparo
    kv = clamp((t - WT(3, 5)) / 1.5)
    for c in NEWV: c.hide_render = xray or kv <= 0.01 or t > WT(5, 8) + 1.5; c.data.bevel_factor_end = kv
    kb = clamp((t - WT(3, 9)) / 1.8)
    for i, b in enumerate(BUILDERS):
        if t < S(6):
            vis = (not xray) and kb > 0 and i < 4 and t < S(5) + 0.6
            show(b, vis)
            if vis:
                pts = NEWV[i % 3]["pts"]; u = clamp(kb * 1.3 - i * 0.12) * 0.5; idx = u * (len(pts) - 1)
                i0 = int(idx); i1 = min(len(pts) - 1, i0 + 1); f_ = idx - i0
                p = [lerp(pts[i0][k], pts[i1][k], f_) for k in range(3)]
                b.location = (p[0] * 1.18, p[1] * 1.18, p[2] + 0.04 * math.sin(t * 4 + i)); b.rotation_euler = (0, 0, 0.2 * math.sin(t * 2 + i))
                s = 1 - clamp((t - S(5)) / 0.6); b.scale = (s, s, s * 0.8)
        else:
            kb2 = clamp((t - WT(6, 15) + 0.2) / 1.0) if t < S(7) else 1.0
            vis = kb2 > 0 and (i < 4 if t >= S(7) else True)
            show(b, vis)
            if vis:
                a = -2.2 + i * 0.32 if t < S(7) else -1.9 + i * 0.5
                z = -0.85 if t < S(7) else -1.0 + 0.15 * abs(math.sin(t * 5 + i))
                b.location = surf(a, 1.22, z); b.rotation_euler = (0, 0, a + 1.57 + 3.14); s = eo(kb2); b.scale = (s, s, s * 0.8)
    # calo
    eat = clamp((t - WT(6, 8)) / 4.5)
    vis = (not xray) and soft > 0
    CALLUS.hide_render = not vis
    if vis:
        s = eo(soft); CALLUS.scale = (s * (1 - 0.1 * eat), s * (1 - 0.1 * eat), s * 1.4 * (1 - 0.5 * eat))
        bsdf = M_CALLUS.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (lerp(0.35, 0.86, hard), lerp(0.6, 0.78, hard), lerp(0.95, 0.6, hard), 1)
        bsdf.inputs["Transmission Weight"].default_value = 0.45 * (1 - hard); bsdf.inputs["Roughness"].default_value = lerp(0.3, 0.55, hard)
    sp = hard * (1 - clamp((t - S(6)) / 1.0))
    for i, s_ in enumerate(SPARKS):
        s_.hide_render = sp <= 0.02
    M_SPARK.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 25 * sp
    # osteoclasto (remodelação) e final
    ko = clamp((t - WT(6, 7) + 0.2) / 0.8)
    show(OCL, ko > 0)
    if ko > 0:
        if t < S(7):
            a = -1.85 + 0.35 * math.sin((t - S(6)) * 0.7)
            OCL.location = (math.cos(a) * 1.75, math.sin(a) * 1.75, 0.55 + 0.05 * math.sin(t * 3)); s = eo(ko)
        else:
            OCL.location = (0.95, -1.9, 0.6 + 0.2 * abs(math.sin(t * 4))); s = 1.0
        OCL.scale = (s, s, s); OCL.rotation_euler = (0.1 * math.sin(t * 2), 0, 0.2 * math.sin(t * 1.3))
    if t >= S(7):
        w = WBCS[0]; show(w, True); w.location = (-1.0, -1.9, 0.3 + 0.2 * abs(math.sin(t * 4 + 1))); w.scale = (1.2, 1.2, 1.2)

frames = [round(x * FPS) for x in TIMES] if TIMES else list(range(int(TOTAL * FPS) + 1))
t0 = time.time()
for f in frames:
    t = f / FPS; update(t)
    sc.render.filepath = os.path.join(OUT, f"f{f:05d}.jpg"); bpy.ops.render.render(write_still=True)
    if f % 30 == 0: print("frame", f, round(time.time() - t0, 1), flush=True)
print("DONE", len(frames), round(time.time() - t0, 1))
