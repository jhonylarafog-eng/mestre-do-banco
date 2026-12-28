# Vídeo 17 (28/12): Holambra (SP) — a cidade que produz 40% das flores do Brasil (formato b, motion 2D com suspense)
import json, math, random, subprocess, sys
import cairocffi as cairo
from lib import *

TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
def S(n): return LINES[n]["start"]
def WK(n, key, k=0, end=False):
    """tempo da k-ésima palavra 'key' da frase n (sem pontuação, sem maiúsculas)"""
    c = 0
    for w in LINES[n]["words"]:
        if w[0].lower().strip(",.?:!…") == key.lower():
            if c == k: return S(n) + w[2 if end else 1]
            c += 1
    raise SystemExit(f"missing {key} in line {n}")

# fatos (2+ fontes): nome = HOLanda + AMérica + BRAsil; fundada em 1948 por imigrantes holandeses no pós-guerra;
# ~40% das flores e plantas ornamentais do Brasil; Moinho Povos Unidos 38,5 m, maior moinho típico da América Latina (2008);
# Expoflora, maior exposição de flores da América Latina, ~300 mil visitantes por edição.
# Fontes: Prefeitura de Holambra (Guia de Holambra), Correio Braziliense, Estado de Minas, O Antagonista.
HOL = (-47.06, -22.63)
REV_T = S(5) - 0.08   # voz começa ~85 ms antes (conferido pela energia do áudio)

def cam(ctx, z=1.0, px=0, py=0, rot=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + px, cy + py); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- overlays
SOURCE = "Fonte: Prefeitura de Holambra · Correio Braziliense · Estado de Minas"
def header(ctx):
    sw = max(500, tw(ctx, SOURCE, 26, "Poppins") + 60)
    rr(ctx, W / 2 - sw / 2, 262, sw, 112, 30); src(ctx, DARK, 0.72); ctx.fill()
    a, b = "RAIO-X ", "DAS CIDADES"; wa = tw(ctx, a, 46); wb = tw(ctx, b, 46); x0 = W / 2 - (wa + wb) / 2
    text(ctx, a, x0, 300, 46, YEL, anchor="l"); text(ctx, b, x0 + wa, 300, 46, WHITE, anchor="l")
    text(ctx, SOURCE, W / 2, 350, 26, SKY, font="Poppins")

def caption(ctx, t, n, size=80):
    ws = LINES[n]["words"]; st = S(n)
    # blocos que NUNCA atravessam o fim de uma frase (pedido do dono, 22/12)
    chunks, sent = [], []
    for i, w in enumerate(ws):
        sent.append(i)
        if w[0].rstrip().endswith((".", "?", "!", "…")) or i == len(ws) - 1:
            part = [sent[k:k + 3] for k in range(0, len(sent), 3)]
            if len(part) > 1 and len(part[-1]) == 1:
                last = part.pop(); part[-1] += last
            chunks += part; sent = []
    cur = None
    for ch in chunks:
        if st + ws[ch[0]][1] - 0.05 <= t: cur = ch
    if cur is None: return
    parts = [ws[i][0].upper() for i in cur]
    size = fit(ctx, " ".join(parts), size, 960)
    rr(ctx, -20, 1420 - size * 0.9, W + 40, size * 1.8, 0); src(ctx, DARK, 0.55); ctx.fill()
    gap = size * 0.26
    tot = sum(tw(ctx, p, size) for p in parts) + gap * (len(parts) - 1); x = W / 2 - tot / 2
    for i, p in zip(cur, parts):
        on = st + ws[i][1] - 0.03 <= t and (i == len(ws) - 1 or t < st + ws[i + 1][1] - 0.03)
        x += text(ctx, p, x, 1420, size, YEL if on else WHITE, stroke=DARK, sw=9, anchor="l") + gap

def captions(ctx, t):
    for n in range(len(LINES)):
        end = S(n) + LINES[n]["dur"] + 0.35
        if n + 1 < len(LINES): end = min(end, S(n + 1) - 0.02)
        if S(n) - 0.05 <= t < end: caption(ctx, t, n)

def titles(ctx, lines, k=1.0, y=500, gap=108):
    for i, (s, size, col) in enumerate(lines):
        kk = eob((k - i * 0.15) / 0.85) if isinstance(k, float) else 1
        if kk <= 0: continue
        ctx.save(); ctx.translate(W / 2, y + i * gap); ctx.scale(kk, kk)
        size = fit(ctx, s, size, 940)
        text(ctx, s, 0, 0, size, col, stroke=DARK, sw=11); ctx.restore()

def pop_pill(ctx, t, t0, s, y, size=58, bg=RED, fg=WHITE, x=W / 2):
    if t < t0: return
    k = eob((t - t0) / 0.35); ctx.save(); ctx.translate(x, y); ctx.scale(k, k); pill(ctx, s, 0, 0, size, bg, fg); ctx.restore()

# ---------------------------------------------------------------- cenário da Amazônia / Roraima
FOREST = [(30, 110, 60), (40, 130, 70), (24, 90, 52)]
def tree(ctx, x, y, s, col, t=0.0):
    sw = math.sin(t * 1.4 + x * 0.05) * 4 * s
    rr(ctx, x - 8 * s, y - 70 * s, 16 * s, 70 * s, 5 * s); src(ctx, (90, 60, 35)); ctx.fill()
    for dx, dy, r in ((0, -110, 52), (-38, -80, 40), (38, -82, 42), (0, -150, 36)):
        circle(ctx, x + (dx + sw) * s, y + dy * s, r * s, col)

def forest(ctx, base, seed=3, s=1.0, t=0.0, n=12, dark=0.0):
    rnd = random.Random(seed)
    for i in range(n):
        x = -60 + i * (W + 120) / (n - 1) + rnd.uniform(-30, 30)
        tree(ctx, x, base + rnd.uniform(-10, 20), s * rnd.uniform(0.8, 1.2), mix(rnd.choice(FOREST), DARK, dark), t)

def tepui(ctx, cx, base, w, h, col=(120, 100, 90), top=(60, 130, 70), night=False):
    """monte de topo achatado (como os das serras de Roraima)"""
    if night: col, top = mix(col, DARK, 0.7), mix(top, DARK, 0.7)
    pts = [(cx - w * 0.62, base), (cx - w * 0.5, base - h * 0.55), (cx - w * 0.42, base - h * 0.92), (cx - w * 0.3, base - h),
           (cx + w * 0.28, base - h * 1.02), (cx + w * 0.4, base - h * 0.9), (cx + w * 0.48, base - h * 0.5), (cx + w * 0.62, base)]
    poly(ctx, pts, col)
    for i in range(5):  # faixas da rocha
        xx = cx - w * 0.36 + i * w * 0.17
        line(ctx, [(xx, base - h * 0.95), (xx - 12, base - h * 0.35)], mix(col, DARK, 0.25), 6, 0.6)
    rr(ctx, cx - w * 0.33, base - h - 28, w * 0.64, 40, 20); src(ctx, top); ctx.fill()

def savanna_bg(ctx, t, base=1240, night=False):
    if night:
        sky(ctx, (8, 14, 40), (30, 40, 80))
        rnd = random.Random(3)
        for i in range(70): circle(ctx, rnd.uniform(-200, W + 200), rnd.uniform(-100, 1000), rnd.uniform(1.5, 3.5), WHITE, 0.5 + 0.5 * abs(math.sin(t * 2 + i)))
        circle(ctx, 820, 720, 56, (240, 240, 220))
    else:
        sky(ctx, (110, 190, 245), (215, 238, 250)); sun(ctx, 860, 690, 70, t); clouds(ctx, t, 760, seed=4, n=3, speed=12)
    hills(ctx, base - 30, mix((70, 140, 90), DARK, 0.65 if night else 0), seed=5, h=210)
    hills(ctx, base, mix((95, 160, 85), DARK, 0.65 if night else 0), seed=9, h=120)
    vgrad(ctx, -200, base, W + 400, 2400 - base, mix((120, 170, 80), DARK, 0.65 if night else 0), mix((90, 140, 60), DARK, 0.65 if night else 0))

def town(ctx, base, seed=1, x0=-60, n=6, night=False):
    cols = [(250, 220, 150), (240, 180, 140), (200, 225, 200), (245, 240, 225), (230, 200, 120), (190, 215, 235)]
    for i in range(n):
        c = cols[(i + seed) % 6]
        if night: c = mix(c, DARK, 0.6)
        house(ctx, x0 + i * 190, base, 185, 200 + (i % 2) * 30, c, seed=i + seed, roof=(180, 90, 55) if not night else (70, 40, 40))

def map_bg(ctx):
    vgrad(ctx, 0, 0, W, H, (16, 40, 86), DARK)
    for x in range(0, W, 90): line(ctx, [(x, 0), (x, H)], (30, 58, 110), 2)
    for y in range(0, H, 90): line(ctx, [(0, y), (W, y)], (30, 58, 110), 2)

def canoe(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y + math.sin(t * 3) * 4 * s); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-110, -10); ctx.curve_to(-60, 30, 60, 30, 110, -10); ctx.line_to(90, 0); ctx.curve_to(40, 14, -40, 14, -90, 0); ctx.close_path()
    src(ctx, (150, 90, 45)); ctx.fill()
    line(ctx, [(30, -70), (70, 10)], (110, 70, 35), 6)
    ctx.restore()

# ---------------------------------------------------------------- cenas (Holambra)
FLOWER_COLS = [(235, 60, 80), (250, 200, 40), (245, 130, 40), (200, 80, 190), (250, 250, 245), (240, 110, 150)]

def flower_field(ctx, y0, t, seed=2, rows=9, dark=0.0):
    """canteiros de flores em faixas coloridas, em perspectiva"""
    vgrad(ctx, -200, y0, W + 400, 2400 - y0, mix((120, 170, 80), DARK, dark), mix((80, 130, 55), DARK, dark))
    rnd = random.Random(seed); y = y0 + 10; h = 16
    for r in range(rows):
        col = mix(FLOWER_COLS[(r + seed) % len(FLOWER_COLS)], DARK, dark)
        n = int(18 + r * 3); sz = 6 + r * 2.4
        for i in range(n):
            x = -60 + i * (W + 120) / (n - 1) + rnd.uniform(-6, 6)
            yy = y + math.sin(t * 2 + i + r) * 1.5
            circle(ctx, x, yy, sz, col); circle(ctx, x, yy, sz * 0.35, mix(col, (255, 240, 200), 0.5))
        y += h + r * 9; h += 2
        rr(ctx, -200, y - 4, W + 400, 6 + r, 0); src(ctx, mix((90, 140, 60), DARK, dark)); ctx.fill()
        y += 6 + r

def dutch_house(ctx, x, base, w, h, col=(170, 70, 45), seed=0, dark=0.0):
    """casa de tijolo com frontão em degraus (cara de Holanda)"""
    col = mix(col, DARK, dark); trim = mix((250, 248, 240), DARK, dark)
    steps = 4; sw = w / (steps * 2 + 1)
    pts = [(x, base), (x, base - h)]
    for i in range(steps):
        pts += [(x + sw * i, base - h - i * sw * 0.9), (x + sw * (i + 1), base - h - i * sw * 0.9)]
    top = base - h - steps * sw * 0.9
    pts += [(x + sw * steps, top), (x + w - sw * steps, top)]
    for i in range(steps - 1, -1, -1):
        pts += [(x + w - sw * (i + 1), base - h - i * sw * 0.9), (x + w - sw * i, base - h - i * sw * 0.9)]
    pts += [(x + w, base - h), (x + w, base)]
    poly(ctx, pts, col)
    for i in range(8):  # juntas dos tijolos
        line(ctx, [(x + 4, base - 20 - i * h / 8), (x + w - 4, base - 20 - i * h / 8)], mix(col, DARK, 0.25), 2, 0.5)
    for wx in (x + w * 0.18, x + w * 0.58):
        rr(ctx, wx, base - h * 0.78, w * 0.24, h * 0.28, 4); src(ctx, trim); ctx.fill()
        rr(ctx, wx + 5, base - h * 0.78 + 5, w * 0.24 - 10, h * 0.28 - 10, 2); src(ctx, mix((90, 150, 200), DARK, dark)); ctx.fill()
    rr(ctx, x + w * 0.4, base - h * 0.4, w * 0.2, h * 0.4, 6); src(ctx, mix((40, 90, 60), DARK, dark)); ctx.fill()
    rr(ctx, x + w * 0.38, top + 14, w * 0.24, w * 0.2, w * 0.1); src(ctx, trim); ctx.fill()

def windmill(ctx, x, base, s, t, dark=0.0, spin=1.0):
    """moinho holandês com pás girando"""
    body = mix((150, 60, 45), DARK, dark); cap = mix((60, 60, 70), DARK, dark); sail = mix((245, 240, 225), DARK, dark)
    poly(ctx, [(x - 110 * s, base), (x - 62 * s, base - 380 * s), (x + 62 * s, base - 380 * s), (x + 110 * s, base)], body)
    rr(ctx, x - 140 * s, base - 160 * s, 280 * s, 22 * s, 6 * s); src(ctx, mix((90, 60, 40), DARK, dark)); ctx.fill()  # varanda
    for wy in (0.3, 0.6):
        rr(ctx, x - 18 * s, base - 380 * s * wy - 30 * s, 36 * s, 46 * s, 10 * s); src(ctx, mix((250, 230, 170), DARK, dark)); ctx.fill()
    rr(ctx, x - 30 * s, base - 70 * s, 60 * s, 70 * s, 14 * s); src(ctx, mix((60, 40, 30), DARK, dark)); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 76 * s, base - 378 * s); ctx.curve_to(x - 70 * s, base - 470 * s, x + 70 * s, base - 470 * s, x + 76 * s, base - 378 * s)
    ctx.close_path(); src(ctx, cap); ctx.fill()
    hx, hy = x, base - 410 * s; a0 = t * 1.1 * spin
    for k in range(4):
        a = a0 + k * math.pi / 2
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(a)
        rr(ctx, -7 * s, -330 * s, 14 * s, 330 * s, 4 * s); src(ctx, mix((90, 60, 40), DARK, dark)); ctx.fill()
        rr(ctx, 6 * s, -320 * s, 70 * s, 250 * s, 6 * s); src(ctx, sail, 0.95); ctx.fill()
        for j in range(5): line(ctx, [(6 * s, -300 * s + j * 50 * s), (76 * s, -300 * s + j * 50 * s)], mix((150, 140, 120), DARK, dark), 2)
        ctx.restore()
    circle(ctx, hx, hy, 20 * s, mix((50, 40, 35), DARK, dark))

def ship(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y + math.sin(t * 2) * 6); ctx.scale(s, s); ctx.rotate(math.sin(t * 1.6) * 0.02)
    poly(ctx, [(-260, 0), (260, 0), (210, 90), (-220, 90)], (40, 50, 70))
    rr(ctx, -260, -8, 520, 18, 4); src(ctx, (200, 50, 50)); ctx.fill()
    rr(ctx, -170, -120, 300, 112, 10); src(ctx, (245, 245, 240)); ctx.fill()
    for i in range(6): circle(ctx, -140 + i * 50, -70, 12, (90, 150, 200))
    rr(ctx, 40, -230, 60, 120, 8); src(ctx, (220, 120, 40)); ctx.fill(); rr(ctx, 40, -230, 60, 22, 6); src(ctx, (30, 30, 30)); ctx.fill()
    for k in range(3):
        p = (t * 0.6 + k / 3) % 1; circle(ctx, 70 - p * 80, -250 - p * 160, 22 + p * 30, (230, 230, 230), 0.6 * (1 - p))
    ctx.restore()

def flag_nl(ctx, x, y, w, h):
    for i, c in enumerate(((174, 28, 40), (255, 255, 255), (33, 70, 139))):
        ctx.rectangle(x, y + i * h / 3, w, h / 3); src(ctx, c); ctx.fill()

def flag_br(ctx, x, y, w, h):
    ctx.rectangle(x, y, w, h); src(ctx, (0, 151, 57)); ctx.fill()
    poly(ctx, [(x + w * 0.08, y + h / 2), (x + w / 2, y + h * 0.1), (x + w * 0.92, y + h / 2), (x + w / 2, y + h * 0.9)], (254, 221, 0))
    circle(ctx, x + w / 2, y + h / 2, h * 0.24, (0, 39, 118))

def globe(ctx, x, y, r):
    circle(ctx, x, y, r, (60, 140, 220))
    poly(ctx, [(x - r * 0.45, y - r * 0.6), (x - r * 0.05, y - r * 0.55), (x - r * 0.1, y - r * 0.1), (x + r * 0.15, y + r * 0.2),
               (x + r * 0.05, y + r * 0.75), (x - r * 0.15, y + r * 0.3), (x - r * 0.5, y - r * 0.15)], (70, 170, 90))
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); src(ctx, WHITE); ctx.set_line_width(5); ctx.stroke()

def petals(ctx, t, t0, seed=5, n=60, dur=99):
    if t < t0: return
    rnd = random.Random(seed); dt = t - t0
    for i in range(n):
        x = rnd.uniform(0, W) + math.sin(dt * 2 + i) * 40
        y = -60 + (rnd.uniform(0, 1) * 600 + dt * rnd.uniform(160, 300)) - 500
        if y > H or y < -40: continue
        ctx.save(); ctx.translate(x, y); ctx.rotate(dt * 2 + i); ctx.scale(1, 0.55)
        circle(ctx, 0, 0, rnd.uniform(9, 15), rnd.choice(FLOWER_COLS), 0.95); ctx.restore()

def donut(ctx, x, y, r, frac, col, k=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    circle(ctx, 0, 0, r + 26, DARK, 0.85)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi); src(ctx, (70, 80, 100)); ctx.set_line_width(44); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); src(ctx, col); ctx.set_line_width(44); ctx.stroke()
    text(ctx, f"{int(round(frac * 100))}%", 0, -12, 92, WHITE); text(ctx, "DAS FLORES", 0, 52, 30, SKY, font="Poppins")
    ctx.restore()

def day_sky(ctx, t, sunx=860):
    sky(ctx, (110, 190, 245), (220, 238, 250)); sun(ctx, sunx, 690, 66, t); clouds(ctx, t, 760, seed=4, n=3, speed=12)

def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.08 - 0.05 * eo(lt / 3.0))
    day_sky(ctx, t); hills(ctx, 1110, (110, 170, 100), seed=3, h=90)
    windmill(ctx, 850, 1130, 0.55, t)
    flower_field(ctx, 1120, t, seed=1)
    ctx.restore()
    person(ctx, 200, 1840, 1.15, (241, 194, 150), (255, 204, 0), (40, 50, 80), (120, 70, 30), style="long", pose="think", facing=1, t=t)
    person(ctx, 880, 1840, 1.15, (141, 85, 50), (40, 160, 110), (60, 60, 70), (20, 14, 10), style="cap", pose="think", facing=-1, t=t)
    titles(ctx, [("QUAL CIDADE PRODUZ", 96, WHITE), ("40% DAS FLORES DO BRASIL?", 96, YEL)], k=1.0, y=500)
    tq = WK(0, "quarenta")
    k = eob((t - tq) / 0.45)
    if t >= tq: donut(ctx, 540, 930, 120, 0.40 * eo((t - tq) / 0.9), (240, 110, 150), k)

def sc_mapa_sp(ctx, t, lt):
    map_bg(ctx)
    P0 = mapproj(BRBB, 540, 1010, 800); mx, my = P0(*HOL)
    z = 1.0 + 2.2 * eio(lt / 1.3)
    ctx.save(); ctx.translate(540, 980); ctx.scale(z, z); ctx.translate(-lerp(540, mx, (z - 1) / 2.2), -lerp(1010, my, (z - 1) / 2.2))
    P = draw_map(ctx, list(GEO), BRBB, 540, 1010, 800, {"35": (60, 130, 210)}, base=(50, 100, 175), edge=(16, 40, 86), ew=3 / z)
    hx, hy = ctx.user_to_device(*P(*HOL)); ctx.restore()
    mappin(ctx, hx, hy, 22, RED, eob((t - WK(1, "interior") + 0.1) / 0.4))
    if t >= WK(1, "são"): text(ctx, "SÃO PAULO", hx + 40, hy + 60, 48, WHITE, stroke=DARK, sw=7, anchor="l")
    titles(ctx, [("ELA FICA NO INTERIOR", 96, WHITE)], k=clamp((t - S(1) + 0.1) / 0.5) * 1.0, y=500)
    pop_pill(ctx, t, WK(1, "interior"), "INTERIOR DE SÃO PAULO", 640, 56, RED)

def sc_navio(ctx, t, lt):
    ctx.save(); cam(ctx, 1.04 + 0.02 * lt)
    sky(ctx, (150, 200, 240), (230, 240, 250)); clouds(ctx, t, 760, seed=2, n=3)
    sea(ctx, 1150, 1500, t); sand(ctx, 1480, 2400)
    ship(ctx, lerp(1300, 560, eo(lt / 2.2)), 1190, 0.9, t)
    ctx.restore()
    crowd(ctx, 5, 120, W - 120, 1840, 1.05, t, seed=21, pose="wave")
    # flag holandesa num mastro
    line(ctx, [(140, 1700), (140, 1450)], (90, 70, 50), 8); flag_nl(ctx, 144, 1450, 110, 72)
    t0 = WK(1, "mil")
    if t >= t0:
        k = eob((t - t0) / 0.4); ctx.save(); ctx.translate(540, 820); ctx.scale(k, k)
        rr(ctx, -200, -80, 400, 160, 40); src(ctx, DARK, 0.85); ctx.fill(); text(ctx, "1948", 0, 0, 120, YEL); ctx.restore()
    titles(ctx, [("FUNDADA POR", 92, WHITE)], k=clamp((t - WK(1, "fundada") + 0.1) / 0.5) * 1.0, y=500)
    pop_pill(ctx, t, WK(1, "imigrantes"), "IMIGRANTES HOLANDESES", 640, 56, (33, 70, 139))

def sc_cidade(ctx, t, lt):
    ctx.save(); cam(ctx, 1.1 - 0.06 * eo(lt / 4), -10 * lt)
    day_sky(ctx, t, sunx=180); hills(ctx, 1150, (110, 170, 100), seed=6, h=100)
    windmill(ctx, 760, 1260, 0.8, t)
    for i, (x, c) in enumerate(((-40, (170, 70, 45)), (150, (150, 55, 40)), (330, (185, 95, 60)))):
        dutch_house(ctx, x, 1260, 170, 200, c, seed=i)
    flower_field(ctx, 1260, t, seed=3, rows=8)
    ctx.restore()
    # régua de altura do moinho
    tm = WK(2, "trinta")
    if t >= tm:
        k = clamp((t - tm) / 0.6); xx = 975; y1 = 1260; y0 = lerp(y1, 860, k)
        line(ctx, [(xx, y1), (xx, y0)], YEL, 8); line(ctx, [(xx - 22, y0), (xx + 22, y0)], YEL, 8); line(ctx, [(xx - 22, y1), (xx + 22, y1)], YEL, 8)
        if k >= 1:
            ctx.save(); ctx.translate(xx - 30, 1060); ctx.rotate(-math.pi / 2); pill(ctx, "38,5 METROS", 0, 0, 40, DARK, YEL, padx=20, pady=10); ctx.restore()
    person(ctx, 160, 1840, 1.1, (241, 194, 150), (240, 120, 40), (40, 50, 80), (230, 200, 120), style="long", pose="point", facing=1, t=t)
    titles(ctx, [("CARA DE HOLANDA", 96, WHITE)], k=clamp((t - S(2) + 0.1) / 0.5) * 1.0, y=500)
    if t < WK(2, "maior"): pop_pill(ctx, t, WK(2, "campos"), "CAMPOS DE FLORES", 640, 56, (200, 80, 160))
    else: pop_pill(ctx, t, WK(2, "maior"), "MAIOR MOINHO DA AMÉRICA LATINA", 640, 50, RED)

def name_card(ctx, t, t0, x, word, hi, draw):
    k = eob((t - t0) / 0.4)
    if t < t0: return
    ctx.save(); ctx.translate(x, 1000); ctx.scale(k, k)
    rr(ctx, -150, -190, 300, 380, 34); src(ctx, WHITE); ctx.fill()
    draw()
    # primeiras letras em destaque
    s1, s2 = word[:hi], word[hi:]; sz = fit(ctx, word, 54, 270); w1 = tw(ctx, s1, sz); w2 = tw(ctx, s2, sz); x0 = -(w1 + w2) / 2
    text(ctx, s1, x0, 120, sz, RED, anchor="l"); text(ctx, s2, x0 + w1, 120, sz, NAVY, anchor="l")
    ctx.restore()

def sc_nome(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (250, 235, 200), (245, 200, 160))
    rnd = random.Random(4)
    for i in range(26):
        x = rnd.uniform(0, W); y = rnd.uniform(700, 1900); circle(ctx, x, y + math.sin(t + i) * 8, rnd.uniform(14, 26), rnd.choice(FLOWER_COLS), 0.35)
    name_card(ctx, t, WK(3, "holanda") - 0.05, 200, "HOLANDA", 3, lambda: flag_nl(ctx, -100, -150, 200, 130))
    name_card(ctx, t, WK(3, "américa") - 0.05, 540, "AMÉRICA", 2, lambda: globe(ctx, 0, -85, 70))
    name_card(ctx, t, WK(3, "brasil") - 0.05, 880, "BRASIL", 3, lambda: flag_br(ctx, -100, -150, 200, 130))
    titles(ctx, [("O NOME JUNTA", 96, WHITE), ("TRÊS LUGARES", 104, YEL)], k=clamp((t - S(3) + 0.1) / 0.5) * 1.0, y=500)
    person(ctx, 540, 1840, 1.2, (198, 134, 88), (28, 92, 170), (60, 60, 70), (20, 14, 10), style="short", pose="think", facing=1, t=t)

def sc_susp(ctx, t, lt):
    z = 1.0 + 0.4 * eio(lt / 2.0) ** 2; shake = math.sin(t * 60) * 4 * clamp((lt - 0.8) / 1.2)
    ctx.save(); cam(ctx, z, shake, 0)
    sky(ctx, (8, 14, 40), (30, 40, 80))
    rnd = random.Random(3)
    for i in range(60): circle(ctx, rnd.uniform(-200, W + 200), rnd.uniform(-100, 1000), rnd.uniform(1.5, 3.5), WHITE, 0.5 + 0.5 * abs(math.sin(t * 2 + i)))
    windmill(ctx, 540, 1260, 0.8, t, dark=0.7, spin=0.4)
    flower_field(ctx, 1260, t, seed=3, rows=8, dark=0.7)
    ctx.restore()
    for i in range(2): spotlight_beam(ctx, 300 + i * 480, 1900, math.sin(t * 1.3 + i * 2) * 0.5, 1500, 0.28)
    crowd(ctx, 9, -40, W + 40, 1820, 1.0, t, seed=5, pose="stand", look=0)
    titles(ctx, [("ESSA CIDADE É", 110, YEL)], k=clamp(lt / 0.5) * 1.0, y=520)
    e0 = WK(4, "é"); e1 = WK(4, "é", end=True)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 760); s = 1 + 0.05 * math.sin(t * 10) + 0.25 * clamp((t - e1) / 1.1); ctx.scale(s, s)
        text(ctx, "?" * n, 0, 0, 180, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_rev(ctx, t, lt):
    ctx.save(); cam(ctx, 1.15 - 0.1 * eo(lt / 1.5), 0, 20)
    day_sky(ctx, t); hills(ctx, 1150, (110, 170, 100), seed=6, h=100)
    windmill(ctx, 820, 1260, 0.8, t)
    for i, (x, c) in enumerate(((-30, (170, 70, 45)), (160, (150, 55, 40)), (350, (185, 95, 60)), (540, (160, 70, 50)))):
        dutch_house(ctx, x, 1260, 170, 180, c, seed=i)
    flower_field(ctx, 1260, t, seed=5, rows=8)
    ctx.restore()
    crowd(ctx, 6, 40, W - 40, 1820, 1.05, t, seed=12, pose="cheer")
    petals(ctx, t, REV_T, seed=4, n=70); confetti(ctx, t, REV_T, seed=4, n=40)
    k = eob((t - REV_T) / 0.4)
    if t >= REV_T:
        ctx.save(); ctx.translate(W / 2, 560); ctx.scale(k, k); ctx.translate(-W / 2, -560)
        rr(ctx, 90, 420, 900, 280, 44); src(ctx, DARK, 0.88); ctx.fill()
        rr(ctx, 90, 420, 900, 280, 44); src(ctx, YEL); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "HOLAMBRA", W / 2, 535, 130, YEL)
        pill(ctx, "SÃO PAULO", W / 2, 640, 34, BLUE, WHITE, padx=26, pady=8, font="Poppins")
        ctx.restore()
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def sc_expo(ctx, t, lt):
    ctx.save(); cam(ctx, 1.04 + 0.02 * lt)
    day_sky(ctx, t, sunx=200)
    # tenda da exposição com bandeirinhas
    poly(ctx, [(140, 1200), (540, 860), (940, 1200)], (250, 250, 245)); rr(ctx, 140, 1200, 800, 40, 0); src(ctx, (230, 80, 120)); ctx.fill()
    for i in range(14):
        x = 140 + i * 57; poly(ctx, [(x, 1240), (x + 50, 1240), (x + 25, 1280)], FLOWER_COLS[i % 6])
    flower_field(ctx, 1280, t, seed=6, rows=8)
    ctx.restore()
    crowd(ctx, 8, 0, W, 1830, 1.0, t, seed=31, pose="cheer" if t >= WK(6, "trezentos") else "wave")
    petals(ctx, t, S(6) - 0.2, seed=9, n=60)
    titles(ctx, [("TODO ANO TEM", 92, WHITE)], k=clamp((t - S(6) + 0.1) / 0.5) * 1.0, y=500)
    if t < WK(6, "maior"): pop_pill(ctx, t, WK(6, "expoflora"), "EXPOFLORA", 640, 64, (200, 60, 140))
    else: pop_pill(ctx, t, WK(6, "maior"), "MAIOR FEIRA DE FLORES DA AMÉRICA LATINA", 640, 46, RED)
    t0 = WK(6, "trezentos")
    if t >= t0:
        k = eob((t - t0) / 0.4); v = 300 * eo((t - t0) / 0.8)
        ctx.save(); ctx.translate(540, 1010); ctx.scale(k, k)
        rr(ctx, -330, -95, 660, 190, 40); src(ctx, DARK, 0.85); ctx.fill()
        text(ctx, f"{int(v)} MIL", 0, -20, 100, YEL); text(ctx, "VISITANTES POR EDIÇÃO", 0, 55, 34, WHITE, font="Poppins")
        ctx.restore()

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (240, 230, 225), (225, 210, 205))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); day_sky(ctx, t); windmill(ctx, 350, 1130, 0.5, t); flower_field(ctx, 1130, t, seed=2, rows=5); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (200, 90, 120)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (220, 110, 140)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (241, 194, 150), (40, 160, 110), (40, 50, 80), (120, 70, 30), style="long", pose="phone", facing=1, t=t)
    cms = ["JÁ FUI NA EXPOFLORA!", "NÃO SABIA DO NOME", "QUERO CONHECER O MOINHO", "PARECE A HOLANDA MESMO"]
    for i, s in enumerate(cms):
        t0 = S(7) + 0.4 + i * 0.55; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40
            sz = 46; w = tw(ctx, s, sz) + 140
            if w > 700: sz = 36; w = tw(ctx, s, sz) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a)
            text(ctx, s, x + 30, y, sz, NAVY, a=a)
    titles(ctx, [("VOCÊ JÁ CONHECIA A", 92, WHITE), ("HOLANDA BRASILEIRA?", 100, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    pop_pill(ctx, t, WK(7, "comenta"), "COMENTA AÍ", 700, 70, RED)

T_NAV = WK(1, "e") - 0.15
SCENES = [
    (0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, T_NAV, sc_mapa_sp), (T_NAV, S(2) - 0.15, sc_navio), (S(2) - 0.15, S(3) - 0.15, sc_cidade),
    (S(3) - 0.15, S(4) - 0.15, sc_nome), (S(4) - 0.15, REV_T, sc_susp), (REV_T, S(6) - 0.15, sc_rev), (S(6) - 0.15, S(7) - 0.15, sc_expo),
    (S(7) - 0.15, TOTAL + 0.1, sc_comment)]
TR = 0.32
NO_TR = {REV_T}

def frame(ctx, t):
    for i, (a, b, f) in enumerate(SCENES):
        if a <= t < b: break
    lt = t - a
    if i > 0 and lt < TR and a not in NO_TR:
        pa, pb, pf = SCENES[i - 1]
        pf(ctx, t, t - pa)
        r = eo(lt / TR) * 1300
        ctx.save(); ctx.new_path(); ctx.arc(W / 2, H / 2, max(r, 1), 0, 2 * math.pi); ctx.clip(); f(ctx, t, lt); ctx.restore()
    else:
        f(ctx, t, lt)
    header(ctx)
    captions(ctx, t)

if __name__ == "__main__":
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    if mode == "stills":
        for tt in [float(x) for x in sys.argv[2].split(",")]:
            ctx = cairo.Context(surf); ctx.set_source_rgb(0, 0, 0); ctx.paint(); frame(ctx, tt)
            surf.write_to_png(f"st_{tt:05.2f}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", "out.mp4"], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for fi in range(n):
        ctx = cairo.Context(surf); ctx.set_source_rgb(0, 0, 0); ctx.paint(); frame(ctx, fi / FPS)
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
