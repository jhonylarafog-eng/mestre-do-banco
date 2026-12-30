# Vídeo 19 (30/12): as 5 maiores cidades do Norte (IBGE, Censo 2022) — formato a, motion 2D com suspense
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

# dados: IBGE SIDRA 4709, Censo 2022 — Norte: 450 municípios, 17.354.884 hab. (soma conferida com o total da região)
NORTE = [(r["D1N"], int(r["V"])) for r in json.load(open("norte_ibge_4709.json"))]
assert len(NORTE) == 450 and sum(v for _, v in NORTE) == 17354884
POPD = dict(NORTE)
NAMES = {"MAO": "Manaus - AM", "BEL": "Belém - PA", "ANA": "Ananindeua - PA", "PVH": "Porto Velho - RO", "MCP": "Macapá - AP",
         "BVB": "Boa Vista - RR", "RBR": "Rio Branco - AC", "PMW": "Palmas - TO"}
POP = {k: POPD[v] for k, v in NAMES.items()}
TOP5 = sorted(NORTE, key=lambda r: -r[1])[:5]
assert [n for n, _ in TOP5] == [NAMES[k] for k in ("MAO", "BEL", "ANA", "PVH", "MCP")]
CAPS5 = ["PVH", "MCP", "BVB", "RBR", "PMW"]                       # capitais que Ananindeua ultrapassa
assert all(POP["ANA"] > POP[k] for k in CAPS5)
assert POP["MAO"] > sum(POP[k] for k in CAPS5)                    # Manaus > RO+AP+RR+AC+TO (capitais) juntas
LOC = {"MAO": (-60.02, -3.12), "BEL": (-48.50, -1.46), "ANA": (-48.37, -1.37), "PVH": (-63.90, -8.76), "MCP": (-51.07, 0.03)}
UFC = {"MAO": "13", "BEL": "15", "ANA": "15", "PVH": "11", "MCP": "16"}
STATE = {"MAO": "AMAZONAS", "BEL": "PARÁ", "ANA": "PARÁ", "PVH": "RONDÔNIA", "MCP": "AMAPÁ"}
SUL_COD = ["11", "12", "13", "14", "15", "16", "17"]; SULBB = None
REV_T = S(7) - 0.13   # voz começa ~130 ms antes do tempo da palavra (conferido pela energia do áudio)

def cam(ctx, z=1.0, px=0, py=0, rot=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + px, cy + py); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- overlays
SOURCE = "Fonte: IBGE · Censo 2022"
def header(ctx):
    sw = max(500, tw(ctx, SOURCE, 26, "Poppins") + 60)
    rr(ctx, W / 2 - sw / 2, 262, sw, 112, 30); src(ctx, DARK, 0.72); ctx.fill()
    a, b = "RAIO-X ", "DAS CIDADES"; wa = tw(ctx, a, 46); wb = tw(ctx, b, 46); x0 = W / 2 - (wa + wb) / 2
    text(ctx, a, x0, 300, 46, YEL, anchor="l"); text(ctx, b, x0 + wa, 300, 46, WHITE, anchor="l")
    text(ctx, SOURCE, W / 2, 350, 26, SKY, font="Poppins")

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

from lib import _bbox
SULBB = _bbox(SUL_COD)

def city_card(ctx, t, rank, name, key, t_in, t_num0, t_num1):
    k = eob((t - t_in) / 0.45)
    if k <= 0: return
    ctx.save(); ctx.translate(W / 2, 610); ctx.scale(k, k); ctx.translate(-W / 2, -610)
    rr(ctx, 70, 420, 940, 380, 44); src(ctx, DARK, 0.88); ctx.fill()
    rr(ctx, 70, 420, 940, 380, 44); src(ctx, YEL); ctx.set_line_width(5); ctx.stroke()
    circle(ctx, 215, 610, 100, YEL); text(ctx, f"{rank}º", 215, 612, 120, NAVY)
    sz = fit(ctx, name, 112, 600); text(ctx, name, 640, 520, sz, WHITE)
    pill(ctx, STATE[key], 640, 612, 30, BLUE, WHITE, padx=26, pady=8, font="Poppins")
    if t >= t_num0:
        v = POP[key] * eo((t - t_num0) / max(0.3, t_num1 - t_num0))
        text(ctx, fmt(v), 640, 700, 92, YEL)
        text(ctx, "HABITANTES", 640, 770, 32, WHITE, font="Poppins")
    ctx.restore()

def mini_map(ctx, t, key, t_in, x=880, y=930):
    k = eob((t - t_in) / 0.4)
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    circle(ctx, 0, 0, 122, WHITE); circle(ctx, 0, 0, 112, (215, 235, 250))
    P = draw_map(ctx, SUL_COD, SULBB, 0, 0, 180, {UFC[key]: YEL}, base=(120, 160, 210), edge=WHITE, ew=2)
    px, py = P(*LOC[key]); pulse = 1 + 0.15 * math.sin(t * 8)
    circle(ctx, px, py, 16 * pulse, RED, 0.3); mappin(ctx, px, py, 11, RED)
    ctx.restore()

def walkers(ctx, lt, y, s, seed, n=3, speed=110):
    for i in range(n):
        r = random.Random(seed + i)
        d = r.choice([-1, 1]); x0 = r.uniform(-100, W + 100)
        x = (x0 + d * speed * lt * r.uniform(0.8, 1.2)) % (W + 400) - 200
        person(ctx, x, y + r.uniform(-15, 15), s * r.uniform(0.9, 1.05), r.choice(SKINS), r.choice(SHIRTS), r.choice(PANTS),
               r.choice(HAIRS), style=r.choice(["short", "long", "curly", "cap", "bun"]), pose="walk", phase=lt * 7 + i, facing=d, t=lt)

def rank_title(ctx, t, n, label, tk):
    if t < tk - 0.1: titles(ctx, [(label, 120, YEL)], k=clamp((t - S(n) + 0.1) / 0.4) * 1.0, y=560)

# ---------------------------------------------------------------- cenas (Norte)
FOREST = [(30, 110, 60), (40, 130, 70), (24, 90, 52)]
def tree(ctx, x, y, s, col, t=0.0):
    sw = math.sin(t * 1.4 + x * 0.05) * 4 * s
    rr(ctx, x - 8 * s, y - 70 * s, 16 * s, 70 * s, 5 * s); src(ctx, (90, 60, 35)); ctx.fill()
    for dx, dy, r in ((0, -110, 52), (-38, -80, 40), (38, -82, 42), (0, -150, 36)):
        circle(ctx, x + (dx + sw) * s, y + dy * s, r * s, col)

def forest(ctx, base, seed=3, s=1.0, t=0.0, n=12, x0=-60, x1=W + 60):
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + i * (x1 - x0) / (n - 1) + rnd.uniform(-30, 30)
        tree(ctx, x, base + rnd.uniform(-10, 20), s * rnd.uniform(0.8, 1.2), rnd.choice(FOREST), t)

def river(ctx, y0, y1, t, c1=(150, 120, 80), c2=(120, 95, 60)):
    sea(ctx, y0, y1, t, c1, c2)

def boat(ctx, x, y, s, t, col=WHITE, roof=(40, 120, 180)):
    """barco de rio de dois andares"""
    ctx.save(); ctx.translate(x, y + math.sin(t * 2.2 + x) * 3); ctx.scale(s, s)
    poly(ctx, [(-150, 0), (150, 0), (120, 40), (-130, 40)], col)
    rr(ctx, -120, -60, 230, 60, 6); src(ctx, col); ctx.fill(); rr(ctx, -120, -70, 230, 14, 4); src(ctx, roof); ctx.fill()
    rr(ctx, -90, -120, 170, 50, 6); src(ctx, col); ctx.fill(); rr(ctx, -95, -128, 180, 12, 4); src(ctx, roof); ctx.fill()
    for i in range(6): rr(ctx, -108 + i * 36, -48, 22, 22, 4); src(ctx, (120, 180, 220)); ctx.fill()
    line(ctx, [(-150, 20), (150, 20)], RED, 5)
    ctx.restore()

def theater(ctx, cx, base, s=1.0):
    """teatro com cúpula colorida (inspirado no Teatro Amazonas)"""
    ctx.save(); ctx.translate(cx, base); ctx.scale(s, s)
    rr(ctx, -300, -260, 600, 260, 6); src(ctx, (235, 160, 170)); ctx.fill()
    for i in range(7):
        rr(ctx, -270 + i * 88, -230, 30, 230, 4); src(ctx, (250, 245, 235)); ctx.fill()
    poly(ctx, [(-320, -260), (0, -330), (320, -260)], (245, 240, 230))
    rr(ctx, -110, -380, 220, 70, 8); src(ctx, (245, 240, 230)); ctx.fill()
    ctx.new_path(); ctx.arc(0, -380, 120, math.pi, 2 * math.pi); ctx.close_path(); src(ctx, (40, 120, 70)); ctx.fill()
    for k in range(9):  # azulejos amarelos e azuis da cúpula
        a0 = math.pi + k * math.pi / 9
        ctx.new_path(); ctx.move_to(0, -380); ctx.arc(0, -380, 120, a0, a0 + math.pi / 18); ctx.close_path()
        src(ctx, (250, 200, 40) if k % 2 == 0 else (40, 90, 170)); ctx.fill()
    rr(ctx, -10, -530, 20, 40, 4); src(ctx, (250, 245, 235)); ctx.fill()
    ctx.restore()

def tents(ctx, x0, base, n, t):
    """barracas de feira à beira do rio (inspirado no Ver-o-Peso)"""
    cols = [(240, 120, 40), (40, 160, 110), (230, 60, 70), (250, 200, 40), (40, 120, 200)]
    for i in range(n):
        x = x0 + i * 170
        poly(ctx, [(x, base - 140), (x + 75, base - 200), (x + 150, base - 140)], cols[i % 5])
        rr(ctx, x + 6, base - 140, 138, 140, 4); src(ctx, (250, 245, 230)); ctx.fill()
        rr(ctx, x + 20, base - 70, 110, 40, 6); src(ctx, cols[(i + 2) % 5]); ctx.fill()
        for j in range(4): circle(ctx, x + 35 + j * 27, base - 82, 12, [(250, 190, 40), RED, (90, 160, 60), (150, 60, 140)][j])

def towers(ctx, x, base, s, t):
    """torre com relógio do porto (casa de máquinas) e o trem"""
    ctx.save(); ctx.translate(x, base); ctx.scale(s, s)
    rr(ctx, -40, -300, 80, 300, 6); src(ctx, (200, 120, 80)); ctx.fill()
    circle(ctx, 0, -240, 26, WHITE); line(ctx, [(0, -240), (0, -258)], DARK, 4); line(ctx, [(0, -240), (12, -236)], DARK, 4)
    poly(ctx, [(-50, -300), (0, -350), (50, -300)], (120, 70, 50))
    ctx.restore()

def train(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rr(ctx, -140, -110, 200, 110, 10); src(ctx, (40, 40, 50)); ctx.fill()
    rr(ctx, 60, -150, 90, 150, 10); src(ctx, (180, 40, 40)); ctx.fill()
    rr(ctx, 75, -135, 60, 50, 6); src(ctx, (250, 230, 170)); ctx.fill()
    rr(ctx, -120, -170, 40, 60, 6); src(ctx, (60, 60, 70)); ctx.fill()
    for k in range(3):
        p = (t * 0.8 + k / 3) % 1; circle(ctx, -100 - p * 60, -190 - p * 140, 20 + p * 26, (235, 235, 235), 0.6 * (1 - p))
    for wx in (-100, -30, 40, 110):
        circle(ctx, wx, 0, 26, DARK); circle(ctx, wx, 0, 10, (150, 150, 160))
    ctx.restore()

def equator_line(ctx, y, t):
    """marco do equador (Macapá fica em cima da linha do Equador)"""
    ctx.save(); ctx.set_dash([26, 16]); line(ctx, [(-100, y), (W + 100, y)], YEL, 6, 0.9); ctx.restore()

def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.35 - 0.25 * eo(lt / 3.0), 0, 0, -0.06 + 0.03 * lt / 3.0); aerial(ctx, t, seed=21); ctx.restore()
    k = eob((lt + 0.35) / 0.5); bounce = abs(math.sin(lt * 4)) * 26
    ctx.save(); ctx.translate(W / 2, 980 - bounce); ctx.scale(k, k)
    poly(ctx, [(-80, -140), (80, -140), (0, 40)], RED); circle(ctx, 0, -200, 115, RED); circle(ctx, 0, -200, 82, WHITE)
    text(ctx, "?", 0, -196, 130, RED); ctx.restore()
    titles(ctx, [("AS 5 MAIORES CIDADES", 92, WHITE), ("DO NORTE", 120, YEL)], k=1.0, y=500, gap=120)

def sc_regiao(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (16, 40, 86), DARK)
    for x in range(0, W, 90): line(ctx, [(x, 0), (x, H)], (30, 58, 110), 2)
    for y in range(0, H, 90): line(ctx, [(0, y), (W, y)], (30, 58, 110), 2)
    ctx.save(); cam(ctx, 1.0 + 0.04 * lt)
    P = draw_map(ctx, SUL_COD, SULBB, 540, 1020, 860, {}, base=(40, 120, 90), edge=(16, 40, 86), ew=4)
    t_mun = WK(1, "quatrocentas")
    kc = clamp((t - t_mun) / 1.6); rnd = random.Random(1)
    ctx.save(); ctx.new_path()
    for c in SUL_COD:
        for r in GEO[c]:
            ctx.move_to(*P(*r[0]))
            for lo, la in r[1:]: ctx.line_to(*P(lo, la))
            ctx.close_path()
    ctx.clip()
    lo0, lo1, la0, la1 = SULBB
    for i in range(int(700 * kc)):
        x, y = P(rnd.uniform(lo0, lo1), rnd.uniform(la0, la1)); circle(ctx, x, y, 4, SKY, 0.75)
    ctx.restore()
    t5 = WK(1, "cinco")
    for i, k in enumerate(["MCP", "PVH", "ANA", "BEL", "MAO"]):
        x, y = P(*LOC[k]); kk = eob((t - t5 - i * 0.12) / 0.35)
        mappin(ctx, x, y - (1 - clamp(kk)) * 120, 22, YEL, kk)
    ctx.restore()
    person(ctx, 170, 1830, 1.15, (198, 134, 88), (40, 160, 110), (40, 50, 80), (20, 14, 10), style="cap", pose="point", facing=1, t=t)
    if t >= WK(1, "dezessete"):
        k = eob((t - WK(1, "dezessete")) / 0.35); ctx.save(); ctx.translate(W / 2, 660); ctx.scale(k, k)
        pill(ctx, "+ DE 17 MILHÕES DE PESSOAS", 0, 0, 50, RED, WHITE); ctx.restore()
    if t >= t_mun:
        v = int(round(450 * eo((t - t_mun) / 1.6)))
        titles(ctx, [(f"{fmt(v)} CIDADES", 120, YEL)], k=1.0, y=520)
    else:
        titles(ctx, [("O NORTE TEM", 110, WHITE)], k=clamp((t - S(1)) / 0.4) * 1.0, y=520)
    if t >= WK(1, "topo"):
        k = eob((t - WK(1, "topo")) / 0.35); ctx.save(); ctx.translate(W / 2, 780); ctx.scale(k, k); pill(ctx, "TOP 5", 0, 0, 70, RED, WHITE); ctx.restore()

def sc_mcp(ctx, t, lt):
    ctx.save(); cam(ctx, 1.08 - 0.03 * lt, -12 * lt)
    sky(ctx, (100, 185, 240), (215, 236, 250)); sun(ctx, 860, 860, 60, t); clouds(ctx, t, 860, seed=4, n=3)
    forest(ctx, 1110, seed=3, s=0.7, t=t, n=12)
    river(ctx, 1110, 1380, t)
    boat(ctx, (lt * 60) % (W + 400) - 100, 1250, 0.8, t)
    vgrad(ctx, -400, 1380, W + 800, 900, (120, 160, 80), (90, 130, 60))
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 51)
    city_card(ctx, t, 5, "MACAPÁ", "MCP", WK(2, "macapá") - 0.1, WK(2, "com"), WK(2, "habitantes", end=True) - 0.4)
    mini_map(ctx, t, "MCP", WK(2, "macapá") + 0.3, y=1000)
    rank_title(ctx, t, 2, "5º LUGAR", WK(2, "macapá"))

def sc_pvh(ctx, t, lt):
    ctx.save(); cam(ctx, 1.06, 20 - 15 * lt)
    sky(ctx, (110, 185, 240), (215, 235, 250)); clouds(ctx, t, 860, seed=9, n=3)
    forest(ctx, 1110, seed=8, s=0.7, t=t, n=12)
    river(ctx, 1110, 1300, t)
    towers(ctx, 840, 1330, 0.9, t)
    vgrad(ctx, -400, 1300, W + 800, 900, (150, 110, 70), (120, 85, 55))
    for i in range(14): rr(ctx, -40 + i * 90, 1372, 60, 12, 3); src(ctx, (90, 60, 40)); ctx.fill()
    line(ctx, [(-50, 1366), (W + 50, 1366)], (120, 120, 130), 6); line(ctx, [(-50, 1390), (W + 50, 1390)], (120, 120, 130), 6)
    train(ctx, lerp(-260, 380, eo(lt / 2.5)), 1366, 0.9, t)
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 61)
    city_card(ctx, t, 4, "PORTO VELHO", "PVH", WK(3, "porto") - 0.1, WK(3, "com"), WK(3, "mil", end=True) - 0.3)
    mini_map(ctx, t, "PVH", WK(3, "porto") + 0.3, y=980)
    rank_title(ctx, t, 3, "4º LUGAR", WK(3, "porto"))

def sc_ana(ctx, t, lt):
    ctx.save(); cam(ctx, 1.05 + 0.03 * lt, 0)
    sky(ctx, (110, 180, 235), (210, 232, 248)); clouds(ctx, t, 880, seed=17, n=3)
    skyline(ctx, -200, W + 200, 1180, 37, 160, 360, [(240, 235, 225), (215, 225, 235), (245, 225, 200)], wmin=80, wmax=130)
    palm(ctx, 90, 1360, 380, t); palm(ctx, 990, 1340, 360, t, lean=-0.15)
    cols = [(250, 220, 150), (240, 180, 140), (200, 225, 200), (245, 240, 225), (230, 200, 120)]
    for i in range(6): house(ctx, -60 + i * 190, 1380, 185, 200, cols[i % 5], seed=i + 3, roof=(180, 90, 55))
    vgrad(ctx, -400, 1380, W + 800, 900, (110, 170, 90), (80, 140, 70))
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 71)
    city_card(ctx, t, 3, "ANANINDEUA", "ANA", WK(4, "ananindeua") - 0.1, WK(4, "com"), WK(4, "mil", end=True) - 0.3)
    mini_map(ctx, t, "ANA", WK(4, "ananindeua") + 0.3, y=980)
    if t < WK(4, "ananindeua") - 0.1:
        titles(ctx, [("3º LUGAR", 120, YEL)], k=clamp((t - S(4) + 0.1) / 0.4) * 1.0, y=560)
        if t >= WK(4, "surpresa"):
            k = eob((t - WK(4, "surpresa")) / 0.3); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k); pill(ctx, "SURPRESA!", 0, 0, 64, RED, WHITE); ctx.restore()

def sc_capitais(ctx, t, lt):
    """Ananindeua (não é capital) contra 5 capitais"""
    vgrad(ctx, 0, 0, W, H, (24, 60, 120), DARK)
    for i in range(3): spotlight_beam(ctx, 180 + i * 360, 1900, math.sin(t + i) * 0.2, 1700, 0.16)
    vgrad(ctx, 0, 1500, W, 420, (40, 80, 140), (20, 40, 80))
    kin = eob((t - WK(4, "nem") + 0.1) / 0.6)
    data = [("ANANINDEUA", "ANA", YEL)] + [(n, k, c) for (n, k), c in zip((("PORTO VELHO", "PVH"), ("MACAPÁ", "MCP"), ("BOA VISTA", "BVB"), ("RIO BRANCO", "RBR"), ("PALMAS", "PMW")),
                                                                            ((240, 120, 40), (40, 160, 110), RED, (150, 60, 170), (40, 120, 200)))]
    for i, (nm, key, col) in enumerate(data):
        x = 110 + i * 172; h = POP[key] / 500000 * 560 * clamp(kin - i * 0.05, 0, 1.1)
        rr(ctx, x - 76, 1520 - h, 152, h, 14); src(ctx, col); ctx.fill()
        if kin > 0.4:
            ctx.save(); ctx.translate(x, 1520 - h / 2); ctx.rotate(-math.pi / 2)
            sz = fit(ctx, nm, 44, max(60, h - 40)); text(ctx, nm, 0, -12, sz, NAVY if col == YEL else WHITE)
            text(ctx, fmt(POP[key]), 0, 30, 30, NAVY if col == YEL else WHITE, font="Poppins"); ctx.restore()
    if t >= WK(4, "capital"):
        k = eob((t - WK(4, "capital")) / 0.35); ctx.save(); ctx.translate(110, 1520 - POP["ANA"] / 500000 * 560 - 60); ctx.scale(k, k)
        pill(ctx, "NÃO É CAPITAL", 0, 0, 30, RED, WHITE, padx=16, pady=8); ctx.restore()
    titles(ctx, [("NEM É CAPITAL", 100, WHITE), ("E PASSA 5 CAPITAIS!", 104, YEL)], k=clamp((t - WK(4, "nem") + 0.1) / 0.5) * 1.0, y=500, gap=118)

def sc_bel(ctx, t, lt):
    ctx.save(); cam(ctx, 1.07 - 0.02 * lt, 10 * lt)
    sky(ctx, (250, 150, 90), (255, 210, 150)); sun(ctx, 760, 1000, 90, t)
    skyline(ctx, -200, W + 200, 1080, 27, 160, 380, [(200, 170, 160), (180, 150, 150), (220, 190, 170)])
    river(ctx, 1080, 1260, t, (230, 150, 100), (160, 100, 80))
    boat(ctx, (t * 50) % (W + 400) - 200, 1190, 0.6, t)
    vgrad(ctx, -400, 1260, W + 800, 900, (190, 170, 150), (160, 140, 125))
    tents(ctx, -40, 1400, 7, t)
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 81)
    city_card(ctx, t, 2, "BELÉM", "BEL", WK(5, "belém") - 0.1, WK(5, "com"), WK(5, "mil", end=True) - 0.3)
    mini_map(ctx, t, "BEL", WK(5, "belém") + 0.3, x=200, y=1000)
    rank_title(ctx, t, 5, "2º LUGAR", WK(5, "belém"))

def sc_susp(ctx, t, lt):
    z = 1.0 + 0.5 * eio(lt / 3.2) ** 2; shake = math.sin(t * 60) * 4 * clamp((lt - 1.8) / 1.4)
    ctx.save(); cam(ctx, z, shake, 0, 0.02 * lt); aerial(ctx, t, night=True, seed=9); ctx.restore()
    for i in range(2): spotlight_beam(ctx, 300 + i * 480, 1900, math.sin(t * 1.3 + i * 2) * 0.5, 1500, 0.28)
    crowd(ctx, 9, -40, W + 40, 1830, 1.0, t, seed=5, pose="stand", look=0)
    titles(ctx, [("E A MAIOR CIDADE", 104, WHITE), ("DO NORTE É", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=520)
    e0, e1 = WK(6, "é"), WK(6, "é", end=True)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 960); s = 1 + 0.05 * math.sin(t * 10) + 0.25 * clamp((t - e1) / 1.1); ctx.scale(s, s)
        text(ctx, "?" * n, 0, 0, 200, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_mao(ctx, t, lt):
    ctx.save(); cam(ctx, 1.12 - 0.08 * eo(lt / 1.2), 0)
    sky(ctx, (100, 175, 235), (215, 232, 248)); clouds(ctx, t, 820, seed=19, n=3)
    forest(ctx, 1150, seed=5, s=0.6, t=t, n=14)
    skyline(ctx, 560, W + 300, 1180, 31, 220, 460, [(230, 232, 238), (195, 210, 230), (245, 235, 220)], wmin=80, wmax=120)
    theater(ctx, 300, 1300, 0.8)
    vgrad(ctx, -400, 1300, W + 800, 900, (190, 170, 150), (160, 140, 125))
    ctx.restore()
    crowd(ctx, 7, 60, W - 60, 1830, 1.05, t, seed=8, pose="cheer")
    confetti(ctx, t, REV_T)
    city_card(ctx, t, 1, "MANAUS", "MAO", REV_T + 0.02, WK(8, "mais") - 0.3, WK(8, "pessoas", end=True) - 0.3)
    mini_map(ctx, t, "MAO", REV_T + 0.4, x=880, y=1000)
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def sc_soma(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (24, 60, 120), DARK)
    for i in range(3): spotlight_beam(ctx, 180 + i * 360, 1900, math.sin(t + i) * 0.2, 1700, 0.16)
    vgrad(ctx, 0, 1500, W, 420, (40, 80, 140), (20, 40, 80))
    sc_ = 760 / 2.1e6; base = 1520
    hC = POP["MAO"] * sc_ * clamp(eob(lt / 0.5), 0, 1.1)
    rr(ctx, 160, base - hC, 300, hC, 16); src(ctx, YEL); ctx.fill()
    text(ctx, "MANAUS", 310, base - hC + 50, 50, NAVY); text(ctx, fmt(POP["MAO"]), 310, base - hC + 104, 42, NAVY)
    person(ctx, 310, base - hC, 0.8, (198, 134, 88), (28, 92, 170), (40, 50, 80), (20, 14, 10), style="cap", pose="cheer" if t > WK(8, "juntas") else "stand", t=t, label="AM")
    y = base
    parts = [("PORTO VELHO", "PVH", (240, 120, 40), "rondônia"), ("MACAPÁ", "MCP", (40, 160, 110), "amapá"), ("BOA VISTA", "BVB", RED, "roraima"),
             ("RIO BRANCO", "RBR", (150, 60, 170), "acre"), ("PALMAS", "PMW", (40, 120, 200), "tocantins")]
    for nm, key, col, wkey in parts:
        tw_ = WK(8, wkey)
        if t < tw_ - 0.05: continue
        k = eob((t - tw_ + 0.05) / 0.35); h = POP[key] * sc_ * clamp(k, 0, 1)
        rr(ctx, 620, y - h, 300, h - 4, 12); src(ctx, col); ctx.fill()
        if k > 0.6:
            sz = fit(ctx, nm, 34, 280); text(ctx, nm + "  " + fmt(POP[key]), 770, y - h / 2, min(sz, 30), WHITE)
        y -= h
    if t >= WK(8, "juntas"):
        tot = sum(POP[k] for k in CAPS5)
        pill(ctx, "JUNTAS: " + fmt(tot), 770, y - 60, 44, WHITE, NAVY)
    titles(ctx, [("SOZINHA, TEM MAIS GENTE", 92, WHITE), ("QUE 5 CAPITAIS JUNTAS", 96, YEL)], k=clamp((t - WK(8, "sozinha")) / 0.5) * 1.0, y=470, gap=112)

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (225, 240, 230), (200, 225, 210))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    rr(ctx, 140, 780, 420, 440, 12); src(ctx, (120, 190, 240)); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); forest(ctx, 1150, seed=2, s=0.5, t=t, n=7, x0=140, x1=560); theater(ctx, 350, 1220, 0.45); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (198, 134, 88), (255, 204, 0), (40, 50, 80), (20, 14, 10), style="long", pose="phone", facing=1, t=t)
    cms = ["SOU DE SANTARÉM!", "MARABÁ AQUI", "PARAUAPEBAS!", "SOU DE MANAUS!"]
    for i, s in enumerate(cms):
        t0 = S(9) + 0.5 + i * 0.5; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40; w = tw(ctx, s, 46) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a)
            text(ctx, s, x + 30, y, 46, NAVY, a=a)
    titles(ctx, [("E VOCÊ, É DE QUAL", 96, WHITE), ("CIDADE DO NORTE?", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    if t >= WK(9, "comenta"):
        k = eob((t - WK(9, "comenta")) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
        pill(ctx, "COMENTA AÍ", 0, 0, 70, RED, WHITE); ctx.restore()

T_CAPS = WK(4, "ela") - 0.15
T_SOMA = WK(8, "sozinha") - 0.2
SCENES = [
    (0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, S(2) - 0.15, sc_regiao), (S(2) - 0.15, S(3) - 0.15, sc_mcp), (S(3) - 0.15, S(4) - 0.15, sc_pvh),
    (S(4) - 0.15, T_CAPS, sc_ana), (T_CAPS, S(5) - 0.15, sc_capitais), (S(5) - 0.15, S(6) - 0.15, sc_bel), (S(6) - 0.15, REV_T, sc_susp),
    (REV_T, T_SOMA, sc_mao), (T_SOMA, S(9) - 0.15, sc_soma), (S(9) - 0.15, TOTAL + 0.1, sc_comment)]
TR = 0.32
NO_TR = {REV_T}  # a revelação entra com flash no instante da voz (sem esperar o círculo)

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
