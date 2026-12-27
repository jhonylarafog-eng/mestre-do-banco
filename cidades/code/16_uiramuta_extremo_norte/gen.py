# Vídeo 16 (27/12): Uiramutã (RR) — o ponto mais ao norte do Brasil não é o Oiapoque (formato b, motion 2D com suspense)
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

# dados: IBGE Censo 2022 (SIDRA 4709: Uiramutã-RR 13.751 hab.); extremo norte = nascente do rio Ailã no Monte Caburaí (IBGE Educa);
# ~84 km ao norte do Oiapoque (Folha BV, Correio Braziliense, Portal Amazônia)
POP = 13751
CAB = (-60.21, 5.27); OIA = (-51.83, 3.84); UIR = (-60.18, 4.60); CHUI = (-53.37, -33.75); GUI = (-58.6, 6.3)
REV_T = S(5) - 0.02   # a voz começa ~10 ms antes do tempo da palavra (conferido pela energia do áudio)

def cam(ctx, z=1.0, px=0, py=0, rot=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + px, cy + py); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- overlays
SOURCE = "Fonte: IBGE · Folha BV · Correio Braziliense"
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

# ---------------------------------------------------------------- cenas
def sc_hook(ctx, t, lt):
    map_bg(ctx)
    z = 1.08 - 0.06 * eo(lt / 3.0)
    ctx.save(); cam(ctx, z, 0, 0)
    P = draw_map(ctx, list(GEO), BRBB, 540, 1090, 740, {"14": (60, 120, 200), "16": (60, 120, 200)}, base=(50, 100, 175), edge=(16, 40, 86), ew=3)
    x, y = P(*CAB)
    ctx.restore()
    # bússola com o N
    ctx.save(); ctx.translate(900, 760); circle(ctx, 0, 0, 58, DARK, 0.8)
    poly(ctx, [(0, -46), (16, 0), (-16, 0)], RED); poly(ctx, [(0, 46), (16, 0), (-16, 0)], WHITE)
    text(ctx, "N", 0, -76, 40, YEL, stroke=DARK, sw=6); ctx.restore()
    # alfinete com interrogação no topo do mapa
    bob = abs(math.sin(t * 4)) * 14; k = eob((lt + 0.4) / 0.45)
    xs, ys = 540 + (x - 540) * z, 960 + (y - 960) * z
    mappin(ctx, xs, ys - bob, 26, RED, k)
    if k > 0: text(ctx, "?", xs, ys - bob - 52, 40, WHITE)
    titles(ctx, [("QUAL É A CIDADE MAIS", 92, WHITE), ("AO NORTE DO BRASIL?", 104, YEL)], k=1.0, y=500)
    for i, (px, f) in enumerate(((190, 1), (890, -1))):
        person(ctx, px, 1830, 1.15, SKINS[i * 2], (40, 160, 110) if i else (255, 204, 0), PANTS[i], HAIRS[i], style=("cap", "long")[i], pose="think", facing=f, t=t)

def sc_oiapoque(ctx, t, lt):
    ctx.save(); cam(ctx, 1.05 + 0.02 * lt, -8 * lt)
    sky(ctx, (120, 195, 245), (225, 240, 250)); sun(ctx, 180, 700, 60, t); clouds(ctx, t, 760, seed=7, n=3)
    forest(ctx, 1080, seed=2, s=0.9, t=t, n=11)
    sea(ctx, 1080, 1200, t, c1=(110, 150, 140), c2=(80, 120, 110))   # rio Oiapoque
    vgrad(ctx, -200, 1200, W + 400, 1200, (120, 160, 80), (90, 130, 60))
    town(ctx, 1290, seed=3, x0=-80, n=7)
    ctx.restore()
    # placa da cidade
    k = eob((t - S(1) - 0.1) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(540, 1170); ctx.scale(k, k)
        line(ctx, [(0, 0), (0, 120)], (90, 70, 50), 12)
        rr(ctx, -150, -70, 300, 100, 14); src(ctx, (30, 120, 70)); ctx.fill(); rr(ctx, -150, -70, 300, 100, 14); src(ctx, WHITE); ctx.set_line_width(4); ctx.stroke()
        text(ctx, "OIAPOQUE", 0, -32, 46, WHITE); text(ctx, "AMAPÁ", 0, 8, 22, YEL, font="Poppins")
        ctx.restore()
    crowd(ctx, 5, 120, W - 120, 1830, 1.1, t, seed=8, pose="point" if t >= WK(1, "oiapoque") else "stand")
    for i, (bx, dl) in enumerate(((250, 0.0), (830, 0.25))):
        t0 = WK(1, "oiapoque") + dl
        if t >= t0: bubble(ctx, "OIAPOQUE!", bx, 990 - i * 40, 44, k=eob((t - t0) / 0.3))
    titles(ctx, [("MUITA GENTE RESPONDE", 92, WHITE)], k=clamp((t - S(1) + 0.1) / 0.5) * 1.0, y=500)
    pop_pill(ctx, t, WK(1, "do") - 0.05, "“DO OIAPOQUE AO CHUÍ”", 640, 58, RED)

def north_map(ctx, t, z):
    """mapa do Brasil com zoom no extremo norte (z de 1 a ZN)"""
    P0 = mapproj(BRBB, 540, 1010, 800)
    mx, my = P0(-56.0, 3.4)
    ctx.save(); ctx.translate(540, 980); ctx.scale(z, z); ctx.translate(-lerp(540, mx, (z - 1) / 3.8), -lerp(1010, my, (z - 1) / 3.8))
    P = draw_map(ctx, list(GEO), BRBB, 540, 1010, 800, {"14": (60, 120, 200), "16": (60, 120, 200)}, base=(50, 100, 175), edge=(16, 40, 86), ew=3 / z)
    pts = {k: ctx.user_to_device(*P(*v)) for k, v in (("cab", CAB), ("oia", OIA), ("uir", UIR), ("gui", GUI), ("chui", CHUI))}
    ctx.restore()
    return pts

def sc_mapa(ctx, t, lt):
    map_bg(ctx)
    z = 1.0 + 3.8 * eio(lt / 1.4)
    pts = north_map(ctx, t, z)
    (cx, cy), (ox, oy) = pts["cab"], pts["oia"]
    ko = eob((t - S(2) - 0.2) / 0.4)
    kc = eob((t - WK(2, "caburaí")) / 0.4)
    # linhas de latitude tracejadas
    for (px, py), kk, col in (((ox, oy), ko, WHITE), ((cx, cy), kc, YEL)):
        if kk > 0:
            ctx.save(); ctx.set_dash([18, 14]); line(ctx, [(0, py), (W * kk, py)], col, 4, 0.85); ctx.restore()
    mappin(ctx, ox, oy, 16, WHITE, ko)
    if t >= S(2) + 0.2: text(ctx, "OIAPOQUE", ox, oy + 46, 40, WHITE, stroke=DARK, sw=6)
    # flecha mostrando os 84 km a mais
    ka = clamp((t - WK(2, "oitenta")) / 0.6)
    if ka > 0:
        ax = 900; y0, y1 = oy, lerp(oy, cy, ka)
        line(ctx, [(ax, y0), (ax, y1)], RED, 10)
        poly(ctx, [(ax, y1 - 26), (ax - 20, y1 + 6), (ax + 20, y1 + 6)], RED)
    pop_pill(ctx, t, WK(2, "oitenta"), "84 KM MAIS AO NORTE", 640, 56, RED)
    mappin(ctx, cx, cy, 18, RED, kc)
    if t >= WK(2, "caburaí"):
        text(ctx, "MONTE CABURAÍ", cx + 40, cy + 50, 44, YEL, stroke=DARK, sw=7, anchor="l")
    if t >= WK(2, "guiana"):
        text(ctx, "GUIANA", cx + 170, cy - 80, 40, (200, 210, 230), stroke=DARK, sw=6, a=clamp((t - WK(2, "guiana")) / 0.4))
    titles(ctx, [("O PONTO MAIS AO NORTE", 92, WHITE)], k=clamp((t - S(2) + 0.1) / 0.5) * 1.0, y=500)

def sc_monte(ctx, t, lt):
    ctx.save(); cam(ctx, 1.12 - 0.06 * eo(lt / 3), 0, 20)
    savanna_bg(ctx, t, base=1240)
    tepui(ctx, 560, 1210, 760, 360)
    # nascente do rio Ailã escorrendo do monte
    kn = clamp((t - WK(3, "nascente") + 0.2) / 1.0)
    if kn > 0:
        pts = [(600 + math.sin(u * 7 + t * 2) * 18 + u * 60, lerp(860, 1330, u)) for u in [i / 30 * kn for i in range(31)]]
        line(ctx, pts, (90, 170, 235), 16); line(ctx, pts, (200, 235, 255), 5, 0.7)
        circle(ctx, 600, 860, 16 + 3 * math.sin(t * 5), (120, 200, 250))
    # marco no topo
    rr(ctx, 520, 790, 22, 60, 4); src(ctx, WHITE); ctx.fill()
    forest(ctx, 1330, seed=6, s=0.7, t=t, n=9)
    ctx.restore()
    person(ctx, 230, 1830, 1.2, (198, 134, 88), (240, 120, 40), (60, 60, 70), (20, 14, 10), style="cap", pose="point", facing=1, t=t)
    person(ctx, 880, 1850, 1.15, (241, 194, 150), (28, 92, 170), (40, 50, 80), (120, 70, 30), style="long", pose="phone", facing=-1, t=t)
    titles(ctx, [("SEGUNDO O IBGE", 96, WHITE)], k=clamp((t - S(3) + 0.1) / 0.5) * 1.0, y=500)
    pop_pill(ctx, t, WK(3, "nascente"), "NASCENTE DO RIO AILÃ", 640, 56, BLUE)

def sc_susp(ctx, t, lt):
    z = 1.0 + 0.4 * eio(lt / 2.6) ** 2; shake = math.sin(t * 60) * 4 * clamp((lt - 1.2) / 1.3)
    ctx.save(); cam(ctx, z, shake, 0)
    savanna_bg(ctx, t, night=True); tepui(ctx, 560, 1210, 760, 360, night=True); town(ctx, 1260, seed=5, x0=-120, n=7, night=True)
    ctx.restore()
    for i in range(2): spotlight_beam(ctx, 300 + i * 480, 1900, math.sin(t * 1.3 + i * 2) * 0.5, 1500, 0.28)
    crowd(ctx, 9, -40, W + 40, 1820, 1.0, t, seed=5, pose="stand", look=0)
    titles(ctx, [("E A CIDADE ONDE FICA", 96, WHITE), ("ESSE MONTE É", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=520)
    e0 = WK(4, "é"); e1 = WK(4, "é", end=True)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 960); s = 1 + 0.05 * math.sin(t * 10) + 0.25 * clamp((t - e1) / 1.1); ctx.scale(s, s)
        text(ctx, "?" * n, 0, 0, 200, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_cidade(ctx, t, lt):
    ctx.save(); cam(ctx, 1.15 - 0.1 * eo(lt / 1.5), 0, 20)
    savanna_bg(ctx, t, base=1220)
    tepui(ctx, 760, 1180, 520, 250)
    town(ctx, 1300, seed=1, x0=-100, n=7)
    ctx.restore()
    crowd(ctx, 6, 40, W - 40, 1820, 1.05, t, seed=12, pose="cheer")
    confetti(ctx, t, REV_T, seed=4, n=70)
    k = eob((t - REV_T) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 600); ctx.scale(k, k); ctx.translate(-W / 2, -600)
        rr(ctx, 70, 420, 940, 380, 44); src(ctx, DARK, 0.88); ctx.fill()
        rr(ctx, 70, 420, 940, 380, 44); src(ctx, YEL); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "UIRAMUTÃ", W / 2, 520, 126, YEL)
        pill(ctx, "RORAIMA", W / 2, 614, 34, BLUE, WHITE, padx=26, pady=8, font="Poppins")
        t0 = WK(6, "treze")
        if t >= t0:
            v = POP * eo((t - t0) / 0.8)
            text(ctx, fmt(v) + " HABITANTES", W / 2, 700, 70, WHITE)
            text(ctx, "IBGE, Censo 2022", W / 2, 765, 30, SKY, font="Poppins")
        ctx.restore()
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def card(ctx, t, t0, x, label, draw):
    k = eob((t - t0) / 0.4)
    if k <= 0: return
    ctx.save(); ctx.translate(x, 1020); ctx.scale(k, k)
    rr(ctx, -150, -170, 300, 340, 34); src(ctx, WHITE); ctx.fill()
    ctx.save(); rr(ctx, -132, -152, 264, 230, 24); ctx.clip(); draw(); ctx.restore()
    text(ctx, label, 0, 125, 48, NAVY)
    ctx.restore()

def sc_caminho(ctx, t, lt):
    ctx.save(); cam(ctx, 1.04 + 0.02 * lt)
    savanna_bg(ctx, t, base=1180); tepui(ctx, 540, 1150, 700, 320)
    forest(ctx, 1290, seed=9, s=0.8, t=t, n=10)
    ctx.restore()
    def d_road():
        vgrad(ctx, -132, -152, 264, 230, (130, 200, 245), (200, 235, 250)); rr(ctx, -140, 10, 280, 70, 0); src(ctx, (70, 70, 80)); ctx.fill()
        for i in range(4): rr(ctx, -140 + i * 80 - (t * 120) % 80, 40, 40, 8, 4); src(ctx, YEL); ctx.fill()
        car(ctx, 0, 40, 0.8, RED, t)
    def d_boat():
        vgrad(ctx, -132, -152, 264, 230, (130, 200, 245), (200, 235, 250)); forest(ctx, -40, seed=1, s=0.35, t=t, n=12)
        vgrad(ctx, -140, -10, 280, 100, (110, 150, 140), (80, 120, 110)); canoe(ctx, 0, 30, 0.8, t)
        person(ctx, 0, 30, 0.45, (141, 85, 50), (240, 120, 40), (40, 50, 80), (20, 14, 10), style="cap", pose="stand", t=t)
    def d_trail():
        vgrad(ctx, -132, -152, 264, 230, (60, 120, 80), (40, 90, 60)); forest(ctx, 20, seed=4, s=0.55, t=t, n=12)
        rr(ctx, -140, 40, 280, 40, 0); src(ctx, (140, 110, 70)); ctx.fill()
        person(ctx, -10 + math.sin(t * 2) * 30, 75, 0.55, (198, 134, 88), (28, 92, 170), (60, 60, 70), (20, 14, 10), style="cap", pose="walk", facing=1, t=t)
    card(ctx, t, WK(6, "estrada") - 0.1, 200, "ESTRADA", d_road)
    card(ctx, t, WK(6, "barco") - 0.1, 540, "BARCO", d_boat)
    card(ctx, t, WK(6, "caminhada") - 0.1, 880, "TRILHA", d_trail)
    titles(ctx, [("PRA CHEGAR ATÉ O MONTE", 92, WHITE)], k=clamp(lt / 0.5) * 1.0, y=500)
    pop_pill(ctx, t, WK(6, "mata"), "PELA MATA", 640, 56, (40, 160, 110))

def sc_frase(ctx, t, lt):
    map_bg(ctx)
    ctx.save(); ctx.translate(250, 0)
    P = draw_map(ctx, list(GEO), BRBB, 540 - 250 + 150, 1020, 620, {"14": (60, 120, 200), "43": (60, 120, 200)}, base=(50, 100, 175), edge=(16, 40, 86), ew=2)
    ctx.restore()
    (cx, cy) = P(*CAB); (sx, sy) = P(*CHUI); cx += 250; sx += 250
    kl = clamp((t - S(7) - 0.2) / 1.6)
    if kl > 0:
        pts = [(lerp(cx, sx, u) + math.sin(u * math.pi) * 60, lerp(cy, sy, u)) for u in [i / 30 * kl for i in range(31)]]
        line(ctx, pts, YEL, 7)
    mappin(ctx, cx, cy, 14, RED, eob((t - S(7)) / 0.4)); mappin(ctx, sx, sy, 14, RED, eob((t - S(7) - 1.0) / 0.4))
    # placa da frase: OIAPOQUE riscado, CABURAÍ por cima
    ctx.save(); ctx.translate(320, 960)
    rr(ctx, -270, -150, 540, 300, 30); src(ctx, DARK, 0.85); ctx.fill(); rr(ctx, -270, -150, 540, 300, 30); src(ctx, YEL); ctx.set_line_width(4); ctx.stroke()
    text(ctx, "DO", 0, -95, 46, WHITE)
    text(ctx, "OIAPOQUE", 0, -25, 76, WHITE)
    tc = WK(7, "caburaí")
    if t >= tc - 0.1:
        k = clamp((t - tc + 0.1) / 0.25); line(ctx, [(-170, -25), (-170 + 340 * k, -25)], RED, 12)
        ks = eob((t - tc) / 0.35); ctx.save(); ctx.translate(0, -25); ctx.rotate(-0.08); ctx.scale(ks, ks)
        pill(ctx, "CABURAÍ", 0, 0, 70, YEL, NAVY); ctx.restore()
    text(ctx, "AO CHUÍ", 0, 75, 64, WHITE)
    ctx.restore()
    titles(ctx, [("ENTÃO O CERTO SERIA", 92, WHITE)], k=clamp((t - S(7) + 0.1) / 0.5) * 1.0, y=500)

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (225, 240, 230), (200, 225, 210))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); savanna_bg(ctx, t, base=1120); tepui(ctx, 350, 1110, 300, 150); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (141, 85, 50), (255, 204, 0), (40, 50, 80), (20, 14, 10), style="short", pose="phone", facing=1, t=t)
    cms = ["NUNCA TINHA OUVIDO FALAR", "SOU DE RORAIMA!", "NA ESCOLA FALARAM OIAPOQUE", "QUERO SUBIR ESSE MONTE"]
    for i, s in enumerate(cms):
        t0 = S(8) + 0.5 + i * 0.6; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40
            sz = 46; w = tw(ctx, s, sz) + 140
            if w > 700: sz = 36; w = tw(ctx, s, sz) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a)
            text(ctx, s, x + 30, y, sz, NAVY, a=a)
    titles(ctx, [("VOCÊ JÁ TINHA OUVIDO", 92, WHITE), ("FALAR DE UIRAMUTÃ?", 100, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    pop_pill(ctx, t, WK(8, "comenta"), "COMENTA AÍ", 700, 70, RED)

T_CAM = WK(6, "pra") - 0.15
SCENES = [
    (0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, S(2) - 0.15, sc_oiapoque), (S(2) - 0.15, S(3) - 0.15, sc_mapa), (S(3) - 0.15, S(4) - 0.15, sc_monte),
    (S(4) - 0.15, REV_T, sc_susp), (REV_T, T_CAM, sc_cidade), (T_CAM, S(7) - 0.15, sc_caminho), (S(7) - 0.15, S(8) - 0.15, sc_frase),
    (S(8) - 0.15, TOTAL + 0.1, sc_comment)]
TR = 0.32
NO_TR = {REV_T}  # a revelação entra com flash no instante da voz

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
