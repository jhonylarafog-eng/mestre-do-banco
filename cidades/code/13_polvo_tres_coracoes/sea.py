# Fundo do mar + polvo em estilo 3D (sombreado/brilho) — vídeo 13
from body import *

def ocean_bg(ctx, t, depth=0.0, seed=2):
    top = mix((30, 110, 170), (6, 20, 50), depth); bot = mix((8, 40, 90), (2, 8, 24), depth)
    vgrad(ctx, -600, -600, W + 1200, H + 1200, top, bot)
    for i in range(5):  # raios de luz
        x = 120 + i * 230 + math.sin(t * 0.4 + i) * 40
        ctx.save(); ctx.translate(x, -200); ctx.rotate(0.18 + math.sin(t * 0.3 + i) * 0.05)
        g = cairo.LinearGradient(0, 0, 0, 1800); g.add_color_stop_rgba(0, 1, 1, 1, 0.12 * (1 - depth)); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.new_path(); ctx.move_to(-30, 0); ctx.line_to(-140, 1800); ctx.line_to(140, 1800); ctx.line_to(30, 0); ctx.close_path(); ctx.set_source(g); ctx.fill(); ctx.restore()
    rnd = random.Random(seed)
    for i in range(45):  # neve marinha fora de foco
        x = rnd.uniform(-100, W + 100) + math.sin(t * 0.5 + i) * 25
        y = (rnd.uniform(0, H + 400) - t * rnd.uniform(10, 30)) % (H + 400) - 200
        fuzzy(ctx, x, y, rnd.uniform(6, 26), (200, 230, 255), rnd.uniform(0.15, 0.4))

def seabed(ctx, y0, t):
    vgrad(ctx, -600, y0, W + 1200, 1200, (194, 170, 120), (120, 100, 70))
    rnd = random.Random(3)
    for i in range(10): rock(ctx, rnd.uniform(-100, W + 100), y0 + rnd.uniform(10, 120), rnd.uniform(0.6, 1.4), (110, 105, 100))
    for i in range(7):  # algas
        x = 60 + i * 160 + rnd.uniform(-30, 30); h = rnd.uniform(160, 320)
        pts = [(x + math.sin(t * 1.5 + k * 0.5 + i) * k * 4, y0 + 20 - k * h / 10) for k in range(11)]
        line(ctx, pts, (40, 140, 90), 16, 0.9); line(ctx, pts, (90, 190, 120), 5, 0.6)

def bubbles(ctx, t, x0, y0, n=8, seed=5):
    rnd = random.Random(seed)
    for i in range(n):
        p = (t * 0.5 + i / n) % 1
        x = x0 + math.sin(p * 9 + i) * 20 + rnd.uniform(-30, 30); y = y0 - p * 700; r = rnd.uniform(6, 16)
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); src(ctx, (220, 240, 255), 0.6 * (1 - p)); ctx.set_line_width(3); ctx.stroke()
        circle(ctx, x - r * 0.35, y - r * 0.35, r * 0.25, WHITE, 0.6 * (1 - p))

ARM_ANG = [-2.9, -2.45, -2.0, -1.7, -1.44, -1.14, -0.69, -0.24]
def arm_points(i, x, y, s, t, swim=0.0, crawl=0.0):
    base = ARM_ANG[i]; pts = []
    L = 360 * s
    for k in range(19):
        u = k / 18
        wav = math.sin(t * 2.2 + i * 0.8 - u * 4) * 0.35 * u
        ang = base + math.pi + wav  # apontando pra baixo/fora
        ang = lerp(ang, math.pi / 2, swim * 0.85 * u)  # nadando: braços juntos pra trás
        if crawl: ang += math.sin(t * 4 + i * 1.3) * 0.25 * crawl * u
        r = L * u
        cx = x + math.cos(ang) * r * 0.9; cy = y + math.sin(ang) * r * 0.55 + r * 0.45 * (1 - swim * 0.2)
        curl = (1 - swim) * 0.35 * u * u
        pts.append((cx + math.cos(ang + 1.6) * curl * 80 * s, cy + math.sin(ang + 1.6) * curl * 80 * s))
    return pts

def octopus(ctx, x, y, s, t, mode="color", swim=0.0, crawl=0.0, glow=0.0, systemic_on=True, flow=0.0, cute=True):
    """mode: color (polvo colorido) | dark (silhueta com órgãos brilhando tipo raio-X)"""
    body_c = (225, 95, 70) if mode == "color" else (14, 24, 44)
    dark_c = (150, 45, 40) if mode == "color" else (8, 14, 28)
    # braços (de trás pra frente)
    order = [0, 7, 1, 6, 2, 5, 3, 4]
    arms = {}
    for i in order:
        pts = arm_points(i, x, y, s, t, swim, crawl); arms[i] = pts
        for k in range(len(pts) - 1):
            w = (34 - 30 * k / 18) * s
            line(ctx, [pts[k], pts[k + 1]], dark_c, w + 4 * s)
        for k in range(len(pts) - 1):
            w = (30 - 27 * k / 18) * s
            line(ctx, [pts[k], pts[k + 1]], body_c, w)
        if mode == "color":
            for k in range(2, 17, 2):
                circle(ctx, pts[k][0], pts[k][1] + 6 * s, (10 - k * 0.45) * s, (250, 200, 180))
            line(ctx, [(px, py - 8 * s) for px, py in pts[:12]], mix(body_c, WHITE, 0.35), 5 * s, 0.6)
    # manto (cabeça)
    mx, my = x, y - 150 * s
    ctx.save(); ctx.translate(mx, my); ctx.scale(1, 1.15 - 0.15 * swim)
    ctx.new_path(); ctx.arc(0, 0, 150 * s, 0, 2 * math.pi)
    if mode == "color":
        ctx.set_source(radial(ctx, 0, 0, 160 * s, [(0, (255, 170, 140), 1), (0.6, body_c, 1), (1, dark_c, 1)], -0.35, -0.45))
    else:
        ctx.set_source(radial(ctx, 0, 0, 160 * s, [(0, (30, 50, 80), 1), (1, (8, 14, 28), 1)], -0.3, -0.4))
    ctx.fill()
    if mode == "color":
        for k in range(6): circle(ctx, -70 * s + k * 28 * s, -40 * s + (k % 2) * 30 * s, 9 * s, dark_c, 0.5)
    ctx.restore()
    # olhos
    ey = y - 70 * s
    for dx in (-1, 1):
        ex = x + dx * 70 * s
        if mode == "color" or cute:
            circle(ctx, ex, ey, 34 * s, WHITE if mode == "color" else (40, 60, 90))
            circle(ctx, ex + 6 * s, ey + 4 * s, 18 * s, (20, 20, 30) if mode == "color" else (120, 200, 255))
            circle(ctx, ex + 12 * s, ey - 4 * s, 6 * s, WHITE)
    if mode == "color":
        ctx.new_path(); ctx.arc(x, y - 30 * s, 22 * s, 0.2, math.pi - 0.2); src(ctx, (120, 30, 40)); ctx.set_line_width(5 * s); ctx.stroke()
    # órgãos brilhando (raio-X)
    if glow > 0:
        hs = (x, y - 190 * s); hb = [(x - 85 * s, y - 120 * s), (x + 85 * s, y - 120 * s)]
        gills = [(x - 150 * s, y - 160 * s), (x + 150 * s, y - 160 * s)]
        for gx, gy in gills:  # guelras (penas)
            for k in range(7):
                line(ctx, [(gx, gy - 50 * s + k * 15 * s), (gx + (-1 if gx < x else 1) * 50 * s, gy - 60 * s + k * 17 * s)], (120, 220, 255), 5 * s, 0.7 * glow)
            fuzzy(ctx, gx, gy, 90 * s, (90, 200, 255), 0.35 * glow)
        for (bx, by), (gx, gy) in zip(hb, gills):
            line(ctx, [(bx, by), (gx, gy)], (60, 160, 255), 10 * s, 0.85 * glow)
            line(ctx, [(gx, gy), hs], (60, 160, 255), 10 * s, 0.85 * glow)
        for i in range(8):
            line(ctx, [hs] + arms[i][:10:3], (40, 130, 255), 7 * s, (0.7 if systemic_on else 0.2) * glow)
        pulse = 1 + 0.18 * max(0, math.sin(t * 7))
        for bx, by in hb:
            fuzzy(ctx, bx, by, 70 * s, (255, 90, 120), 0.5 * glow)
            heart_shape(ctx, bx, by, 30 * s * pulse, (255, 100, 130), glow)
        ps = pulse if systemic_on else 1.0
        fuzzy(ctx, hs[0], hs[1], 100 * s, (255, 90, 120) if systemic_on else (120, 120, 140), 0.55 * glow)
        heart_shape(ctx, hs[0], hs[1], 44 * s * ps, (255, 80, 110) if systemic_on else (130, 130, 150), glow)
        if flow > 0:  # partículas de sangue azul correndo
            for i in range(24):
                p = (t * 0.6 + i / 24) % 1; arm = arms[i % 8]
                k = min(len(arm) - 1, int(p * 10)); px, py = arm[k]
                if systemic_on or i % 3 == 0: circle(ctx, px, py, 7 * s, (150, 220, 255), flow * glow)

def heart_shape(ctx, x, y, r, col, a=1.0):
    ctx.save(); ctx.translate(x, y)
    ctx.new_path(); ctx.move_to(0, r * 0.9)
    ctx.curve_to(-r * 1.4, -r * 0.1, -r * 0.6, -r * 1.2, 0, -r * 0.45)
    ctx.curve_to(r * 0.6, -r * 1.2, r * 1.4, -r * 0.1, 0, r * 0.9); ctx.close_path()
    ctx.set_source(radial(ctx, 0, 0, r * 1.2, [(0, mix(col, WHITE, 0.5), a), (1, col, a)], -0.3, -0.4)); ctx.fill()
    ctx.restore()

def molecule(ctx, x, y, s, t, metal_col, label, a=1.0, seed=1):
    rnd = random.Random(seed); pts = [(rnd.uniform(-1, 1) * 90 * s, rnd.uniform(-1, 1) * 90 * s) for _ in range(14)]
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.3)
    for i in range(len(pts) - 1): line(ctx, [pts[i], pts[i + 1]], (200, 210, 230), 5 * s, 0.6 * a)
    for px, py in pts:
        ctx.new_path(); ctx.arc(px, py, 24 * s, 0, 2 * math.pi)
        ctx.set_source(radial(ctx, px, py, 24 * s, [(0, (240, 245, 255), a), (1, (140, 150, 190), a)], -0.4, -0.4)); ctx.fill()
    for px, py in ((0, 0), (30 * s, 20 * s)):
        ctx.new_path(); ctx.arc(px, py, 34 * s, 0, 2 * math.pi)
        ctx.set_source(radial(ctx, px, py, 34 * s, [(0, mix(metal_col, WHITE, 0.6), a), (1, metal_col, a)], -0.4, -0.4)); ctx.fill()
    ctx.restore()
    text(ctx, label, x + 15 * s, y + 10 * s, 40 * s, WHITE, stroke=DARK, sw=4, a=a)
