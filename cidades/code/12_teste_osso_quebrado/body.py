# Desenhos "3D" (sombreamento, brilho, profundidade) para vídeos de corpo humano — cairo
import math, random
import cairocffi as cairo
from lib import *

def radial(ctx, x, y, r, stops, fx=0.0, fy=0.0):
    g = cairo.RadialGradient(x + fx * r, y + fy * r, r * 0.05, x, y, r)
    for o, c, a in stops: g.add_color_stop_rgba(o, *C(c, a))
    return g

def fuzzy(ctx, x, y, r, c, a):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source(radial(ctx, x, y, r, [(0, c, a), (1, c, 0)])); ctx.fill()

def tissue_bg(ctx, t, c1=(120, 20, 40), c2=(30, 4, 14), seed=1, n=40, drift=12):
    ctx.rectangle(-600, -600, W + 1200, H + 1200)
    ctx.set_source(radial(ctx, W / 2, H / 2, 1300, [(0, c1, 1), (1, c2, 1)])); ctx.fill()
    rnd = random.Random(seed)
    for i in range(n):  # partículas fora de foco (profundidade)
        x = (rnd.uniform(-200, W + 200) + t * drift * rnd.uniform(0.3, 1.2)) % (W + 400) - 200
        y = rnd.uniform(-100, H + 100) + math.sin(t * 0.7 + i) * 20
        fuzzy(ctx, x, y, rnd.uniform(30, 110), (255, 120, 140), rnd.uniform(0.06, 0.16))

def red_cell(ctx, x, y, r, rot=0.0, tilt=0.6, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1, tilt)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source(radial(ctx, 0, 0, r, [(0, (140, 10, 25), a), (0.45, (175, 20, 35), a), (0.8, (225, 45, 55), a), (1, (160, 15, 30), a)], -0.2, -0.3)); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, r * 0.82, math.pi * 1.1, math.pi * 1.6); src(ctx, (255, 170, 170), 0.55 * a); ctx.set_line_width(r * 0.12); ctx.stroke()
    ctx.restore()

def blob_path(ctx, x, y, r, t, seed=0, amp=0.08, n=48):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    ctx.new_path()
    for i in range(n + 1):
        a = i / n * 2 * math.pi
        rr_ = r * (1 + amp * (math.sin(3 * a + ph[0] + t * 1.5) + 0.6 * math.sin(5 * a + ph[1] - t) + 0.4 * math.sin(7 * a + ph[2] + t * 2)))
        (ctx.move_to if i == 0 else ctx.line_to)(x + math.cos(a) * rr_, y + math.sin(a) * rr_)
    ctx.close_path()

def white_cell(ctx, x, y, r, t, seed=0, a=1.0):
    blob_path(ctx, x, y, r, t, seed, 0.1)
    ctx.set_source(radial(ctx, x, y, r * 1.1, [(0, (250, 248, 255), a), (0.7, (215, 205, 240), a), (1, (170, 150, 210), a)], -0.3, -0.35)); ctx.fill()
    for k in range(3):
        ang = k * 2.1 + seed
        nx, ny = x + math.cos(ang) * r * 0.25, y + math.sin(ang) * r * 0.25
        ctx.new_path(); ctx.arc(nx, ny, r * 0.26, 0, 2 * math.pi)
        ctx.set_source(radial(ctx, nx, ny, r * 0.26, [(0, (190, 120, 230), a), (1, (110, 50, 160), a)], -0.3, -0.3)); ctx.fill()

def builder_cell(ctx, x, y, s, t, col=(90, 160, 235), a=1.0, seed=0):
    """osteoblasto / célula de reparo: cubo arredondado com brilho"""
    w = 70 * s; h = 56 * s; bob = math.sin(t * 3 + seed) * 4 * s
    rr(ctx, x - w / 2, y - h / 2 + bob, w, h, 16 * s)
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgba(0, *C(mix(col, WHITE, 0.45), a)); g.add_color_stop_rgba(1, *C(mix(col, (0, 0, 0), 0.3), a))
    ctx.set_source(g); ctx.fill()
    circle(ctx, x + 6 * s, y + bob, 13 * s, mix(col, (20, 20, 80), 0.6), a)
    rr(ctx, x - w / 2 + 8 * s, y - h / 2 + 6 * s + bob, w * 0.5, 8 * s, 4 * s); src(ctx, WHITE, 0.45 * a); ctx.fill()

def osteoclast(ctx, x, y, r, t, a=1.0):
    blob_path(ctx, x, y, r, t * 1.5, 7, 0.14, 72)
    ctx.set_source(radial(ctx, x, y, r * 1.1, [(0, (235, 170, 245), a), (0.7, (180, 90, 200), a), (1, (120, 40, 150), a)], -0.3, -0.35)); ctx.fill()
    for k in range(5):
        ang = k * 1.26 + 0.3
        circle(ctx, x + math.cos(ang) * r * 0.42, y + math.sin(ang) * r * 0.42, r * 0.15, (90, 20, 120), a)

def tube(ctx, pts, w, col=(170, 20, 40), a=1.0):
    line(ctx, pts, mix(col, (0, 0, 0), 0.35), w, a)
    line(ctx, pts, col, w * 0.75, a)
    line(ctx, [(x, y - w * 0.2) for x, y in pts], mix(col, WHITE, 0.45), w * 0.18, 0.7 * a)

# ---------------- osso (corte longitudinal) com fratura
BONE_T, BONE_B = 720, 1220          # bordas de cima/baixo do osso
GAP_L, GAP_R = 470, 610             # meio da fratura
def _edge(x0, seed):
    rnd = random.Random(seed); pts = []
    for i in range(12):
        y = BONE_T + i * (BONE_B - BONE_T) / 11
        pts.append((x0 + rnd.uniform(-38, 38), y))
    return pts
EL, ER = _edge(GAP_L, 3), _edge(GAP_R, 9)

def bone_piece(ctx, side, shift=0.0, heal=0.0):
    if side < 0: poly_pts = [(-700, BONE_T)] + [(x - shift, y) for x, y in EL] + [(-700, BONE_B)]
    else: poly_pts = [(W + 700, BONE_T)] + [(x + shift, y) for x, y in ER] + [(W + 700, BONE_B)]
    ctx.new_path(); ctx.move_to(*poly_pts[0])
    for p in poly_pts[1:]: ctx.line_to(*p)
    ctx.close_path()
    g = cairo.LinearGradient(0, BONE_T, 0, BONE_B)
    for o, c in ((0, (255, 250, 235)), (0.12, (240, 228, 200)), (0.5, (220, 200, 165)), (0.88, (190, 165, 130)), (1, (140, 115, 90))): g.add_color_stop_rgba(o, *C(c))
    ctx.set_source(g); ctx.fill_preserve(); ctx.save(); ctx.clip()
    # medula (canal) com osso esponjoso
    mt, mb = BONE_T + 150, BONE_B - 150
    g2 = cairo.LinearGradient(0, mt, 0, mb); g2.add_color_stop_rgba(0, *C((200, 90, 80))); g2.add_color_stop_rgba(0.5, *C((235, 140, 110))); g2.add_color_stop_rgba(1, *C((170, 70, 65)))
    ctx.rectangle(-700, mt, W + 1400, mb - mt); ctx.set_source(g2); ctx.fill()
    rnd = random.Random(5 + side)
    for i in range(140):
        x = rnd.uniform(-300, W + 300); y = rnd.uniform(mt + 10, mb - 10)
        ctx.new_path(); ctx.arc(x, y, rnd.uniform(10, 24), 0, 2 * math.pi); src(ctx, (245, 225, 190), 0.9); ctx.set_line_width(5); ctx.stroke()
    # canais (Havers) no osso compacto
    for yy in (BONE_T + 70, BONE_B - 70):
        for x in range(-600, W + 600, 90): line(ctx, [(x, yy - 20), (x + 50, yy + 20)], (200, 175, 140), 3, 0.5)
    ctx.restore()
    # periósteo
    ctx.new_path(); ctx.move_to(*poly_pts[0]); ctx.line_to(*poly_pts[1]); src(ctx, (240, 130, 140)); ctx.set_line_width(8); ctx.stroke()
    ctx.new_path(); ctx.move_to(*poly_pts[-1]); ctx.line_to(*poly_pts[-2]); ctx.stroke()

def gap_path(ctx):
    ctx.new_path(); ctx.move_to(*EL[0])
    for p in EL[1:]: ctx.line_to(*p)
    for p in reversed(ER): ctx.line_to(*p)
    ctx.close_path()

def collar_path(ctx, k):
    """calo externo: anel em volta da fratura (em cima e embaixo do osso)"""
    cx = (GAP_L + GAP_R) / 2; hw = 230; hh = 95 * k
    ctx.new_path()
    for top in (True, False):
        y0 = BONE_T if top else BONE_B; d = -1 if top else 1
        ctx.move_to(cx - hw - 40, y0)
        ctx.curve_to(cx - hw, y0 + d * hh, cx + hw, y0 + d * hh, cx + hw + 40, y0)
        ctx.close_path()

def sparkle(ctx, x, y, s, a=1.0):
    for ang in (0, math.pi / 2):
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
        poly(ctx, [(-s, 0), (0, -s * 0.18), (s, 0), (0, s * 0.18)], WHITE, a); ctx.restore()
    fuzzy(ctx, x, y, s * 1.4, (255, 255, 220), 0.35 * a)

# ---------------- raio-x do antebraço
def xray_arm(ctx, t, crack_a=1.0):
    vgrad(ctx, -400, -400, W + 800, H + 800, (6, 18, 40), (2, 8, 20))
    for i in range(0, W, 60): line(ctx, [(i, 0), (i, H)], (20, 50, 90), 1, 0.4)
    # pele
    ctx.new_path(); ctx.move_to(250, 1700); ctx.curve_to(230, 1300, 300, 900, 420, 600); ctx.line_to(700, 600); ctx.curve_to(760, 900, 820, 1300, 830, 1700)
    src(ctx, (120, 170, 230), 0.12); ctx.fill()
    def glow_bone(pts, w):
        for k, a in ((3.0, 0.06), (2.0, 0.12), (1.3, 0.25)): line(ctx, pts, (170, 220, 255), w * k, a)
        line(ctx, pts, (235, 245, 255), w, 0.95)
    glow_bone([(420, 1700), (440, 1200), (480, 900), (500, 640)], 46)
    glow_bone([(650, 1700), (640, 1250), (620, 900), (610, 640)], 56)
    for i in range(4): glow_bone([(450 + i * 55, 600), (440 + i * 70, 420), (430 + i * 80, 300)], 22)
    for i in range(6): circle(ctx, 470 + (i % 3) * 60, 600 + (i // 3) * 50, 24, (225, 240, 255), 0.9)
    # fratura
    p = 0.6 + 0.4 * math.sin(t * 6)
    pts = [(598, 1180), (618, 1196), (630, 1176), (650, 1200), (668, 1185)]
    line(ctx, pts, (255, 60, 60), 14, crack_a * 0.35 * p); line(ctx, pts, (255, 80, 80), 6, crack_a)
    fuzzy(ctx, 633, 1190, 120, (255, 50, 50), 0.35 * p * crack_a)
