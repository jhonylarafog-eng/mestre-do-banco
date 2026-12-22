# Formato novo: cenários + personagens + dados. Amostra: maiores cidades do Nordeste (Censo 2022)
import json, math, random, subprocess, sys
import cairocffi as cairo
from lib import *

TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = 50.0
def S(n): return LINES[n]["start"]
def WT(n, i): return S(n) + LINES[n]["words"][i][1]
def WE(n, i): return S(n) + LINES[n]["words"][i][2]

# dados: IBGE Censo 2022 (SIDRA 4709) e Censo 2010
POP = {"FOR": 2428708, "SSA": 2417678, "REC": 1488920, "SLZ": 1037775, "MCZ": 957916}
P2010 = {"SSA": 2675656, "FOR": 2452185}
assert POP["FOR"] - POP["SSA"] == 11030 and P2010["SSA"] - P2010["FOR"] == 223471
LOC = {"MCZ": (-35.74, -9.65), "SLZ": (-44.30, -2.53), "REC": (-34.88, -8.05), "SSA": (-38.50, -12.97), "FOR": (-38.54, -3.72)}
UFC = {"MCZ": "27", "SLZ": "21", "REC": "26", "SSA": "29", "FOR": "23"}
STATE = {"MCZ": "ALAGOAS", "SLZ": "MARANHÃO", "REC": "PERNAMBUCO", "SSA": "BAHIA", "FOR": "CEARÁ"}

def cam(ctx, z=1.0, px=0, py=0, rot=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + px, cy + py); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- overlays
def header(ctx):
    rr(ctx, W / 2 - 250, 262, 500, 112, 30); src(ctx, DARK, 0.72); ctx.fill()
    a, b = "RAIO-X ", "DAS CIDADES"; wa = tw(ctx, a, 46); wb = tw(ctx, b, 46); x0 = W / 2 - (wa + wb) / 2
    text(ctx, a, x0, 300, 46, YEL, anchor="l"); text(ctx, b, x0 + wa, 300, 46, WHITE, anchor="l")
    text(ctx, "Fonte: IBGE · Censos 2010 e 2022", W / 2, 350, 28, SKY, font="Poppins")

def caption(ctx, t, n, size=80):
    ws = LINES[n]["words"]; st = S(n)
    # blocos que NUNCA atravessam o fim de uma frase (pedido do dono, 22/12):
    # "MUITA GENTE CHUTA SALVADOR." / "MAS O ÚLTIMO" ... nunca "SALVADOR. MAS".
    # Cada frase vira blocos de 3 palavras; se sobrar 1 palavra sozinha, ela junta no bloco anterior (fica com 4).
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

def city_card(ctx, t, rank, name, key, t_in, t_num0, t_num1):
    k = eob((t - t_in) / 0.45)
    if k <= 0: return
    ctx.save(); ctx.translate(W / 2, 610); ctx.scale(k, k); ctx.translate(-W / 2, -610)
    rr(ctx, 70, 420, 940, 380, 44); src(ctx, DARK, 0.88); ctx.fill()
    rr(ctx, 70, 420, 940, 380, 44); src(ctx, YEL); ctx.set_line_width(5); ctx.stroke()
    circle(ctx, 215, 610, 100, YEL); text(ctx, f"{rank}º", 215, 612, 120, NAVY)
    sz = fit(ctx, name, 112, 600); text(ctx, name, 640, 520, sz, WHITE)
    pill(ctx, STATE[key], 640, 612, 32, BLUE, WHITE, padx=26, pady=8, font="Poppins")
    v = POP[key] * eo((t - t_num0) / max(0.3, t_num1 - t_num0)) if t >= t_num0 else 0
    if t >= t_num0:
        text(ctx, fmt(v), 640, 700, 92, YEL)
        text(ctx, "HABITANTES", 640, 770, 32, WHITE, font="Poppins")
    ctx.restore()

def mini_map(ctx, t, key, t_in, x=880, y=930):
    k = eob((t - t_in) / 0.4)
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    circle(ctx, 0, 0, 122, WHITE); circle(ctx, 0, 0, 112, (215, 235, 250))
    P = draw_map(ctx, NE_COD, NEBB, 0, 0, 180, {UFC[key]: YEL}, base=(120, 160, 210), edge=WHITE, ew=2)
    px, py = P(*LOC[key]); pulse = 1 + 0.15 * math.sin(t * 8)
    circle(ctx, px, py, 16 * pulse, RED, 0.3); mappin(ctx, px, py, 11, RED)
    ctx.restore()

# ---------------------------------------------------------------- cenas
def walkers(ctx, lt, y, s, seed, n=3, speed=110):
    for i in range(n):
        r = random.Random(seed + i)
        d = r.choice([-1, 1]); x0 = r.uniform(-100, W + 100)
        x = (x0 + d * speed * lt * r.uniform(0.8, 1.2)) % (W + 400) - 200
        person(ctx, x, y + r.uniform(-20, 20), s * r.uniform(0.9, 1.05), r.choice(SKINS), r.choice(SHIRTS), r.choice(PANTS),
               r.choice(HAIRS), style=r.choice(["short", "long", "curly", "cap", "bun"]), pose="walk", phase=lt * 7 + i, facing=d, t=lt)

def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.35 - 0.25 * eo(lt / 2.9), 0, 0, -0.06 + 0.03 * lt / 2.9); aerial(ctx, t); ctx.restore()
    vgrad(ctx, 0, 0, W, 700, DARK, DARK) if False else None
    k = eob((lt - 0.1) / 0.5); bounce = abs(math.sin(lt * 4)) * 26
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 980 - bounce); ctx.scale(k, k)
        poly(ctx, [(-80, -140), (80, -140), (0, 40)], RED); circle(ctx, 0, -200, 115, RED); circle(ctx, 0, -200, 82, WHITE)
        text(ctx, "?", 0, -196, 130, RED); ctx.restore()
    vgrad(ctx, 0, 1250, W, 670, (0, 0, 0), DARK) if False else None


def sc_guess(ctx, t, lt):
    ctx.save(); cam(ctx, 1.04 + 0.03 * lt, -10 * lt)
    sky(ctx, (120, 200, 245), (205, 235, 250)); clouds(ctx, t, 300, seed=7)
    xs = -60; cols = [(250, 200, 90), (120, 200, 170), (240, 140, 120), (160, 190, 240), (245, 225, 150), (200, 150, 210)]
    for i in range(7): house(ctx, xs + i * 205, 1250, 200, 300 + (i % 3) * 30, cols[i % len(cols)], seed=i)
    street(ctx, 1250, 0)
    ctx.restore()
    folks = [(250, (241, 194, 150), (235, 64, 64), "long", 1), (540, (141, 85, 50), (255, 204, 0), "cap", -1), (830, (198, 134, 88), (40, 160, 110), "curly", -1)]
    for i, (x, sk, sh, st_, f) in enumerate(folks):
        tb = WT(1, 3) + i * 0.18
        person(ctx, x, 1610, 1.25, sk, sh, PANTS[i], HAIRS[i], style=st_, pose="point" if t > tb else "think", facing=f, t=t)
        bubble(ctx, "SALVADOR!" if i < 2 else "SALVADOR?", x + (0 if i != 0 else 40), 1110 - i % 2 * 50, 50, eob((t - tb) / 0.35), tail=(0, 1))
    titles(ctx, [("MUITA GENTE CHUTA", 96, WHITE)], k=clamp((t - S(1)) / 0.5) * 1.0, y=520)

def sc_censo(ctx, t, lt):
    ctx.save(); cam(ctx, 1.02 + 0.03 * lt, 0)
    sky(ctx, (110, 190, 240), (200, 232, 250)); sun(ctx, 160, 760, 60, t); clouds(ctx, t, 330, seed=2)
    house(ctx, 470, 1330, 470, 420, (250, 205, 110), seed=3, door=False)
    rr(ctx, 680, 1330 - 190, 92, 190, 40); src(ctx, (95, 60, 40)); ctx.fill()
    rr(ctx, 690, 1150, 72, 180, 30); src(ctx, (40, 28, 20)); ctx.fill()
    for x in range(-60, 470, 70): rr(ctx, x, 1250, 16, 90, 4); src(ctx, WHITE); ctx.fill()
    rr(ctx, -60, 1268, 530, 14, 4); src(ctx, WHITE); ctx.fill()
    street(ctx, 1330, 0)
    ctx.restore()
    wx = lerp(-120, 520, eo(lt / 1.3)); walking = lt < 1.3
    person(ctx, 730, 1600, 1.25, (110, 66, 40), (240, 120, 40), (60, 60, 70), (20, 14, 10), style="curly", pose="wave" if lt > 1.0 else "stand", facing=-1, t=t)
    person(ctx, wx, 1640, 1.3, (224, 172, 125), (28, 92, 170), (40, 50, 80), (40, 26, 18), style="cap", pose="walk" if walking else "hold",
           phase=lt * 8, facing=1, t=t, prop=None if walking else "tablet", label="IBGE")
    titles(ctx, [("MAS O CENSO 2022", 100, WHITE)], k=clamp((t - WT(1, 4)) / 0.5) * 1.0, y=520)
    k = eob((t - WT(1, 8)) / 0.3)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 650); ctx.rotate(-0.06); ctx.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k)
        pill(ctx, "MUDOU O RANKING", 0, 0, 64, RED, WHITE, padx=40, pady=16, a=clamp(k * 1.5)); ctx.restore()

def data_bg(ctx, t):
    vgrad(ctx, 0, 0, W, H, (16, 40, 86), DARK)
    for x in range(0, W, 90): line(ctx, [(x, 0), (x, H)], (30, 58, 110), 2)
    for y in range(0, H, 90): line(ctx, [(0, y), (W, y)], (30, 58, 110), 2)

ORDER = ["MCZ", "SLZ", "REC", "SSA", "FOR"]
def sc_top5(ctx, t, lt):
    data_bg(ctx, t)
    ctx.save(); cam(ctx, 1.0 + 0.04 * lt)
    P = draw_map(ctx, NE_COD, NEBB, 560, 960, 760, {}, base=(50, 100, 175), edge=(16, 40, 86), ew=4)
    for i, k in enumerate(ORDER):
        x, y = P(*LOC[k]); kk = eob((lt - 0.15 - i * 0.16) / 0.35)
        mappin(ctx, x, y - (1 - clamp(kk)) * 120, 22, YEL, kk)
    ctx.restore()
    person(ctx, 170, 1600, 1.15, (198, 134, 88), (255, 204, 0), (40, 50, 80), (20, 14, 10), style="short", pose="point", facing=1, t=t)
    titles(ctx, [("TOP 5 DO NORDESTE", 104, YEL)], k=clamp(lt / 0.4) * 1.0, y=500)

def sc_mcz(ctx, t, lt):
    ctx.save(); cam(ctx, 1.08 - 0.03 * lt, -12 * lt)
    sky(ctx, (90, 185, 245), (190, 232, 250)); sun(ctx, 860, 880, 70, t); clouds(ctx, t, 860, seed=4, n=3)
    sea(ctx, 980, 1260, t, (70, 215, 190), (30, 160, 170))
    for i, x in enumerate((220, 560, 900)): jangada(ctx, x, 1150 - i % 2 * 60, 0.9 - i % 2 * 0.2, t)
    sand(ctx, 1260, 2400); foam(ctx, 1262, t)
    palm(ctx, 60, 1560, 520, t, 0.12); palm(ctx, 1020, 1620, 560, t, -0.18)
    ctx.restore()
    walkers(ctx, lt, 1620, 1.05, 11)
    city_card(ctx, t, 5, "MACEIÓ", "MCZ", WT(2, 3) - 0.1, WT(2, 4), WE(2, 10) - 0.4); mini_map(ctx, t, "MCZ", WT(2, 3) + 0.3, y=950)
    if t < WT(2, 3) - 0.1: titles(ctx, [("5º LUGAR", 120, YEL)], k=clamp((t - S(2) + 0.1) / 0.4) * 1.0, y=560)

def sc_slz(ctx, t, lt):
    ctx.save(); cam(ctx, 1.06, 30 - 20 * lt)
    sky(ctx, (100, 180, 240), (205, 232, 250)); clouds(ctx, t, 880, seed=8, n=3)
    cols = [(245, 240, 230), (250, 210, 120), (240, 240, 245), (130, 190, 200), (245, 180, 150), (240, 240, 230)]
    for i in range(7): house(ctx, -150 + i * 210, 1330, 205, 330 + (i % 2) * 40, cols[i % 6], tiles=i % 2 == 0, seed=i)
    vgrad(ctx, -400, 1330, W + 800, 900, (200, 180, 150), (170, 150, 125))
    for y in range(1350, 2100, 34):
        line(ctx, [(-400, y), (W + 400, y)], (190, 170, 140), 3)
    ctx.restore()
    walkers(ctx, lt, 1640, 1.1, 21)
    city_card(ctx, t, 4, "SÃO LUÍS", "SLZ", WT(3, 2) - 0.1, WT(3, 4), WE(3, 9) - 0.3); mini_map(ctx, t, "SLZ", WT(3, 2) + 0.3, y=980)
    if t < WT(3, 2) - 0.1: titles(ctx, [("4º LUGAR", 120, YEL)], k=clamp((t - S(3) + 0.1) / 0.4) * 1.0, y=560)

def sc_rec(ctx, t, lt):
    ctx.save(); cam(ctx, 1.05 + 0.03 * lt, 0)
    sky(ctx, (110, 175, 235), (210, 230, 245)); clouds(ctx, t, 860, seed=12, n=3)
    skyline(ctx, -200, W + 200, 1080, 6, 180, 420, [(230, 235, 240), (180, 200, 220), (240, 220, 200), (150, 170, 200)])
    vgrad(ctx, -400, 1080, W + 800, 260, (70, 140, 170), (40, 100, 140))
    for i in range(6): line(ctx, [(x, 1110 + i * 38 + math.sin(x / 60 + t * 2) * 4) for x in range(-400, W + 420, 40)], WHITE, 3, 0.25)
    rr(ctx, -400, 1035, W + 800, 30, 4); src(ctx, (230, 225, 215)); ctx.fill()
    for x in range(-200, W + 200, 260):
        ctx.new_path(); ctx.arc(x + 130, 1065, 110, math.pi, 2 * math.pi); src(ctx, (230, 225, 215)); ctx.set_line_width(22); ctx.stroke()
    for i in range(3):
        bx = (i * 420 + t * 60) % (W + 400) - 200; by = 1230 + i % 2 * 50 + math.sin(t * 2 + i) * 4
        poly(ctx, [(bx - 70, by), (bx + 70, by), (bx + 50, by + 24), (bx - 50, by + 24)], [RED, YEL, WHITE][i])
        rr(ctx, bx - 30, by - 26, 50, 26, 6); src(ctx, WHITE); ctx.fill()
    vgrad(ctx, -400, 1340, W + 800, 900, (215, 200, 175), (185, 170, 150))
    ctx.restore()
    walkers(ctx, lt, 1640, 1.1, 31)
    city_card(ctx, t, 3, "RECIFE", "REC", WT(4, 2) - 0.1, WT(4, 3), WE(4, 8) - 0.3); mini_map(ctx, t, "REC", WT(4, 2) + 0.3, y=960)
    if t < WT(4, 2) - 0.1: titles(ctx, [("3º LUGAR", 120, YEL)], k=clamp((t - S(4) + 0.1) / 0.4) * 1.0, y=560)

def sc_ssa(ctx, t, lt):
    ctx.save(); cam(ctx, 1.07 - 0.02 * lt, 10 * lt)
    sky(ctx, (100, 175, 240), (215, 235, 250)); sun(ctx, 170, 860, 60, t); clouds(ctx, t, 900, seed=15, n=2)
    sea(ctx, 1150, 1340, t)
    # encosta da cidade alta + casarões
    poly(ctx, [(560, 1000), (W + 400, 1000), (W + 400, 1340), (600, 1340)], (120, 150, 80))
    cols = [(250, 120, 140), (120, 190, 240), (250, 210, 90), (160, 220, 150), (240, 150, 80)]
    for i in range(5): house(ctx, 590 + i * 150, 1000, 146, 210, cols[i], seed=i, door=False)
    # Elevador Lacerda
    rr(ctx, 400, 860, 140, 480, 8); src(ctx, (238, 232, 215)); ctx.fill()
    for x in range(415, 540, 28): rr(ctx, x, 900, 12, 420, 4); src(ctx, (200, 190, 170)); ctx.fill()
    rr(ctx, 380, 820, 180, 70, 10); src(ctx, (250, 246, 232)); ctx.fill()
    rr(ctx, 540, 960, 70, 30, 4); src(ctx, (238, 232, 215)); ctx.fill()
    text(ctx, "LACERDA", 470, 856, 34, (120, 110, 90))
    vgrad(ctx, -400, 1340, W + 800, 900, (205, 195, 180), (175, 165, 150))
    ctx.restore()
    walkers(ctx, lt, 1640, 1.1, 41)
    city_card(ctx, t, 2, "SALVADOR", "SSA", WT(5, 2) - 0.1, WT(5, 3), WE(5, 9) - 0.3); mini_map(ctx, t, "SSA", WT(5, 2) + 0.3, x=200, y=1000)
    if t < WT(5, 2) - 0.1: titles(ctx, [("2º LUGAR", 120, YEL)], k=clamp((t - S(5) + 0.1) / 0.4) * 1.0, y=560)

def sc_susp(ctx, t, lt):
    z = 1.0 + 0.5 * eio(lt / 3.6) ** 2
    shake = (math.sin(t * 60) * 4 * clamp((lt - 2.0) / 1.5))
    ctx.save(); cam(ctx, z, shake, 0, 0.02 * lt); aerial(ctx, t, night=True, seed=9); ctx.restore()
    for i in range(2):
        a = math.sin(t * 1.3 + i * 2) * 0.5
        ctx.save(); ctx.translate(300 + i * 480, 1900); ctx.rotate(a)
        g = cairo.LinearGradient(0, 0, 0, -1500); g.add_color_stop_rgba(0, 1, 1, 0.85, 0.28); g.add_color_stop_rgba(1, 1, 1, 0.85, 0)
        ctx.new_path(); ctx.move_to(-30, 0); ctx.line_to(-220, -1500); ctx.line_to(220, -1500); ctx.line_to(30, 0); ctx.close_path(); ctx.set_source(g); ctx.fill(); ctx.restore()
    crowd(ctx, 9, -40, W + 40, 1720, 1.0, t, seed=5, pose="stand", look=0)
    titles(ctx, [("E A MAIOR CIDADE", 104, WHITE), ("DO NORDESTE", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=520)
    e0, e1 = WT(6, 6), WE(6, 6)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 960); s = 1 + 0.06 * math.sin(t * 10); ctx.scale(s, s)
        text(ctx, "É" + "." * n, 0, 0, 190, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_for(ctx, t, lt):
    ctx.save(); cam(ctx, 1.12 - 0.08 * eo(lt / 1.2), 0)
    sky(ctx, (70, 170, 245), (190, 230, 250)); sun(ctx, 150, 880, 70, t); clouds(ctx, t, 880, seed=19, n=3)
    sea(ctx, 960, 1240, t)
    for i, x in enumerate((120, 380)): jangada(ctx, x, 1130 - i * 50, 0.9 - i * 0.15, t)
    skyline(ctx, 520, W + 300, 1240, 23, 260, 560, [(240, 240, 245), (200, 220, 240), (245, 230, 210)], wmin=80, wmax=120)
    sand(ctx, 1240, 2400); foam(ctx, 1244, t)
    palm(ctx, 40, 1520, 480, t, 0.15)
    ctx.restore()
    crowd(ctx, 7, 60, W - 60, 1680, 1.05, t, seed=8, pose="cheer")
    confetti(ctx, t, S(7))
    city_card(ctx, t, 1, "FORTALEZA", "FOR", S(7) + 0.02, WT(7, 1), WE(7, 10) - 0.3); mini_map(ctx, t, "FOR", WT(7, 1), x=890, y=960)
    fl = 1 - clamp(lt / 0.35)
    if fl > 0: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def stage(ctx, t):
    vgrad(ctx, 0, 0, W, H, (24, 60, 120), DARK)
    for i in range(3):
        ctx.save(); ctx.translate(180 + i * 360, -60); ctx.rotate(math.sin(t + i) * 0.2)
        g = cairo.LinearGradient(0, 0, 0, 1700); g.add_color_stop_rgba(0, 1, 1, 1, 0.16); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.new_path(); ctx.move_to(-20, 0); ctx.line_to(-260, 1700); ctx.line_to(260, 1700); ctx.line_to(20, 0); ctx.close_path(); ctx.set_source(g); ctx.fill(); ctx.restore()
    vgrad(ctx, 0, 1500, W, 420, (40, 80, 140), (20, 40, 80))

def block(ctx, x, base, w, h, col, name, val, a=1.0):
    rr(ctx, x - w / 2, base - h, w, h, 16); src(ctx, col); ctx.fill()
    rr(ctx, x - w / 2, base - h, w, 20, 10); src(ctx, WHITE, 0.25); ctx.fill()
    sz = fit(ctx, name, 54, w - 24); text(ctx, name, x, base - h + 60, sz, WHITE if col != YEL else NAVY)
    if val: text(ctx, val, x, base - h + 118, 44, YEL if col != YEL else NAVY)

def sc_duel(ctx, t, lt):
    stage(ctx, t)
    k10 = eio((t - WT(9, 4)) / 0.9)   # 2022 -> 2010 em "dez"
    kin = eob(lt / 0.5)
    hF = lerp(POP["FOR"], P2010["FOR"], k10) / 2.7e6 * 560 * clamp(kin, 0, 1.2)
    hS = lerp(POP["SSA"], P2010["SSA"], k10) / 2.7e6 * 560 * clamp(kin, 0, 1.2)
    base = 1520
    vF = fmt(lerp(POP["FOR"], P2010["FOR"], k10)); vS = fmt(lerp(POP["SSA"], P2010["SSA"], k10))
    block(ctx, 320, base, 330, hF, YEL if k10 < 0.5 else BLUE, "FORTALEZA", vF)
    block(ctx, 760, base, 330, hS, BLUE if k10 < 0.5 else YEL, "SALVADOR", vS)
    in2010 = t >= WT(9, 4)
    person(ctx, 320, base - hF, 0.85, (198, 134, 88), (255, 255, 255), (40, 50, 80), (20, 14, 10), style="cap",
           pose=("shrug" if in2010 else "cheer"), facing=1, t=t, label="CE")
    person(ctx, 760, base - hS, 0.85, (141, 85, 50), (235, 64, 64), (30, 70, 140), (20, 14, 10), style="curly",
           pose=("cheer" if in2010 else "stand"), facing=-1, t=t, label="BA")
    if not in2010 and t < S(9):
        titles(ctx, [("DIFERENÇA DE SÓ", 92, WHITE), ("11.030 PESSOAS", 116, YEL)], k=clamp((t - WT(8, 1)) / 0.5) * 1.0, y=500, gap=120)
    if t >= S(9) - 0.2:
        kc = eob((t - S(9) + 0.2) / 0.4)
        ctx.save(); ctx.translate(W / 2, 500); ctx.scale(kc * 0.85, kc * 0.85)
        rr(ctx, -170, -110, 340, 220, 30); src(ctx, WHITE); ctx.fill()
        rr(ctx, -170, -110, 340, 64, 30); src(ctx, RED); ctx.fill(); ctx.rectangle(-170, -76, 340, 30); ctx.fill()
        yr = "2010" if in2010 else "2022"
        text(ctx, "CENSO", 0, -76, 36, WHITE); text(ctx, yr, 0, 30, 120, NAVY); ctx.restore()
        if t >= WT(9, 13):
            pill(ctx, "SALVADOR +" + fmt(P2010["SSA"] - P2010["FOR"]), W / 2, 650, 60, RED, WHITE)

def sc_br4(ctx, t, lt):
    stage(ctx, t)
    data = [("SÃO PAULO", 500), ("RIO DE JANEIRO", 430), ("BRASÍLIA", 360), ("FORTALEZA", 290)]
    folks = [((224, 172, 125), (40, 160, 110), "short"), ((141, 85, 50), (150, 80, 190), "long"), ((241, 194, 150), (0, 150, 170), "bun"), ((198, 134, 88), (255, 255, 255), "cap")]
    for i, (nm, h) in enumerate(data):
        x = 150 + i * 260; kk = eob((lt - 0.05 - i * 0.12) / 0.45); hh = h * clamp(kk, 0, 1.15)
        col = YEL if i == 3 else (50, 100, 175)
        rr(ctx, x - 118, 1520 - hh, 236, hh, 14); src(ctx, col); ctx.fill()
        text(ctx, f"{i + 1}º", x, 1520 - hh + 60, 72, NAVY if i == 3 else WHITE)
        sz = fit(ctx, nm, 40, 220); text(ctx, nm, x, 1520 - hh + 125, sz, NAVY if i == 3 else WHITE)
        if kk > 0.3:
            sk, sh, st_ = folks[i]
            person(ctx, x, 1520 - hh, 0.85, sk, sh, (40, 50, 80), (30, 20, 15), style=st_, pose="cheer" if i == 3 else "wave", t=t + i, label="CE" if i == 3 else None)
    titles(ctx, [("FORTALEZA É A 4ª", 100, WHITE), ("MAIOR DO BRASIL", 100, YEL)], k=clamp((t - WT(10, 1)) / 0.5) * 1.0, y=500)
    if t >= WT(10, 1): confetti(ctx, t, WT(10, 4), seed=3, n=40)

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (250, 225, 190), (235, 200, 160))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    rr(ctx, 140, 780, 420, 440, 12); src(ctx, (120, 190, 240)); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); skyline(ctx, 120, 580, 1220, 44, 120, 330, [(240, 240, 245), (200, 215, 235)]); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (198, 134, 88), (235, 64, 64), (40, 50, 80), (20, 14, 10), style="curly", pose="phone", facing=1, t=t)
    cms = ["SOU DE NATAL!", "TERESINA AQUI", "JOÃO PESSOA!", "ARACAJU!", "SOU DE CARUARU"]
    for i, s in enumerate(cms):
        t0 = S(11) + 0.6 + i * 0.5; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40
            w = tw(ctx, s, 46) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a)
            text(ctx, s, x + 30, y, 46, NAVY, a=a)
    titles(ctx, [("E VOCÊ, É DE QUAL", 96, WHITE), ("CIDADE DO NORDESTE?", 96, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    if t >= WT(11, 8):
        k = eob((t - WT(11, 8)) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
        pill(ctx, "COMENTA AÍ", 0, 0, 70, RED, WHITE); ctx.restore()

SCENES = [
    (0.0, 2.9, sc_hook), (2.9, S(1) + 1.85, sc_guess), (S(1) + 1.85, S(1) + 4.25, sc_censo), (S(1) + 4.25, S(2) - 0.1, sc_top5),
    (S(2) - 0.1, S(3) - 0.15, sc_mcz), (S(3) - 0.15, S(4) - 0.15, sc_slz), (S(4) - 0.15, S(5) - 0.15, sc_rec), (S(5) - 0.15, S(6) - 0.15, sc_ssa),
    (S(6) - 0.15, S(7), sc_susp), (S(7), S(8) - 0.2, sc_for), (S(8) - 0.2, S(10) - 0.15, sc_duel), (S(10) - 0.15, S(11) - 0.15, sc_br4),
    (S(11) - 0.15, TOTAL + 0.1, sc_comment)]
TR = 0.32

def frame(ctx, t):
    for i, (a, b, f) in enumerate(SCENES):
        if a <= t < b: break
    lt = t - a
    if i > 0 and lt < TR:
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
                          "-i", "audio_old.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "copy", "-shortest", "-movflags", "+faststart", "out.mp4"], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for fi in range(n):
        ctx = cairo.Context(surf); ctx.set_source_rgb(0, 0, 0); ctx.paint(); frame(ctx, fi / FPS)
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
        if fi % 150 == 0: print(fi, flush=True)
    p.stdin.close(); p.wait()
