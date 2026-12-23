# Vídeo 11 (23/12): as 5 maiores cidades do Sul (IBGE, Censo 2022) — formato novo
import json, math, random, subprocess, sys
import cairocffi as cairo
from lib import *

TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
def S(n): return LINES[n]["start"]
def WT(n, i): return S(n) + LINES[n]["words"][i][1]
def WE(n, i): return S(n) + LINES[n]["words"][i][2]

# dados: IBGE SIDRA 4709, Censo 2022 — Sul: 1.191 municípios, 29.937.706 hab. (soma conferida com o total da região)
SUL = [tuple(r) for r in json.load(open("sul_ibge_4709.json"))]; assert len(SUL) == 1191 and sum(v for _, v in SUL) == 29937706
POPD = dict(SUL)
POP = {"CWB": POPD["Curitiba - PR"], "POA": POPD["Porto Alegre - RS"], "JOI": POPD["Joinville - SC"], "LDB": POPD["Londrina - PR"], "FLN": POPD["Florianópolis - SC"]}
assert sorted(SUL, key=lambda r: -r[1])[:5] == [("Curitiba - PR", POP["CWB"]), ("Porto Alegre - RS", POP["POA"]), ("Joinville - SC", POP["JOI"]), ("Londrina - PR", POP["LDB"]), ("Florianópolis - SC", POP["FLN"])]
assert POP["JOI"] + POP["LDB"] + POP["FLN"] < POP["CWB"]
LOC = {"CWB": (-49.27, -25.43), "POA": (-51.23, -30.03), "JOI": (-48.85, -26.30), "LDB": (-51.16, -23.31), "FLN": (-48.55, -27.59)}
UFC = {"CWB": "41", "POA": "43", "JOI": "42", "LDB": "41", "FLN": "42"}
STATE = {"CWB": "PARANÁ", "POA": "RIO GRANDE DO SUL", "JOI": "SANTA CATARINA", "LDB": "PARANÁ", "FLN": "SANTA CATARINA"}
SUL_COD = ["41", "42", "43"]; SULBB = None
REV_T = S(8) - 0.06   # voz começa ~60 ms antes do tempo da palavra (conferido pela energia do áudio)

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

def rank_title(ctx, t, n, label):
    if t < WT(n, 2) - 0.1: titles(ctx, [(label, 120, YEL)], k=clamp((t - S(n) + 0.1) / 0.4) * 1.0, y=560)

# ---------------------------------------------------------------- cenas
def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.35 - 0.25 * eo(lt / 3.0), 0, 0, -0.06 + 0.03 * lt / 3.0); aerial(ctx, t, seed=11); ctx.restore()
    k = eob((lt + 0.35) / 0.5); bounce = abs(math.sin(lt * 4)) * 26
    ctx.save(); ctx.translate(W / 2, 980 - bounce); ctx.scale(k, k)
    poly(ctx, [(-80, -140), (80, -140), (0, 40)], RED); circle(ctx, 0, -200, 115, RED); circle(ctx, 0, -200, 82, WHITE)
    text(ctx, "?", 0, -196, 130, RED); ctx.restore()

def sc_regiao(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (16, 40, 86), DARK)
    for x in range(0, W, 90): line(ctx, [(x, 0), (x, H)], (30, 58, 110), 2)
    for y in range(0, H, 90): line(ctx, [(0, y), (W, y)], (30, 58, 110), 2)
    ctx.save(); cam(ctx, 1.0 + 0.04 * lt)
    P = draw_map(ctx, SUL_COD, SULBB, 600, 1000, 720, {}, base=(50, 110, 180), edge=(16, 40, 86), ew=4)
    # pontinhos = municípios (decorativo, aparecem enquanto conta)
    kc = clamp((t - WT(1, 3)) / 1.6); rnd = random.Random(1)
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
    for i, k in enumerate(["FLN", "LDB", "JOI", "POA", "CWB"]):
        x, y = P(*LOC[k]); kk = eob((t - WT(1, 13) - i * 0.12) / 0.35)
        mappin(ctx, x, y - (1 - clamp(kk)) * 120, 22, YEL, kk)
    ctx.restore()
    person(ctx, 170, 1830, 1.15, (241, 194, 150), (40, 160, 110), (40, 50, 80), (120, 70, 30), style="long", pose="point", facing=1, t=t)
    if t >= WT(1, 3):
        v = int(round(1191 * eo((t - WT(1, 3)) / 1.6)))
        titles(ctx, [(f"{fmt(v)} CIDADES", 120, YEL)], k=1.0, y=520)
    else:
        titles(ctx, [("O SUL TEM", 110, WHITE)], k=clamp((t - S(1)) / 0.4) * 1.0, y=520)
    if t >= WT(1, 13):
        k = eob((t - WT(1, 13)) / 0.35); ctx.save(); ctx.translate(W / 2, 660); ctx.scale(k, k); pill(ctx, "TOP 5", 0, 0, 70, RED, WHITE); ctx.restore()

def sc_fln(ctx, t, lt):
    ctx.save(); cam(ctx, 1.08 - 0.03 * lt, -12 * lt)
    sky(ctx, (90, 180, 240), (200, 230, 250)); sun(ctx, 860, 860, 60, t); clouds(ctx, t, 860, seed=4, n=3)
    hills(ctx, 1080, (60, 140, 90), seed=7, h=200)
    sea(ctx, 1080, 1360, t, (60, 170, 210), (25, 110, 170))
    suspension_bridge(ctx, -100, W + 100, 1120, 300)
    sand(ctx, 1360, 2400); foam(ctx, 1364, t)
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 51)
    city_card(ctx, t, 5, "FLORIANÓPOLIS", "FLN", WT(2, 3) - 0.1, WT(2, 4), WE(2, 11) - 0.4); mini_map(ctx, t, "FLN", WT(2, 3) + 0.3, y=1000)
    rank_title(ctx, t, 2, "5º LUGAR")

def sc_surpresa(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (24, 60, 120), DARK)
    for i in range(3): spotlight_beam(ctx, 180 + i * 360, 1900, math.sin(t + i) * 0.2, 1700, 0.16)
    vgrad(ctx, 0, 1500, W, 420, (40, 80, 140), (20, 40, 80))
    kin = eob((t - WT(3, 3)) / 0.6)
    data = [("JOINVILLE", "JOI", (40, 160, 110)), ("LONDRINA", "LDB", (240, 120, 40)), ("FLORIANÓPOLIS", "FLN", RED)]
    for i, (nm, key, col) in enumerate(data):
        x = 200 + i * 340; h = POP[key] / 650000 * 520 * clamp(kin, 0, 1.15)
        rr(ctx, x - 140, 1520 - h, 280, h, 16); src(ctx, col); ctx.fill()
        if kin > 0.3:
            sz = fit(ctx, nm, 46, 260); text(ctx, nm, x, 1520 - h + 50, sz, WHITE)
            text(ctx, fmt(POP[key]), x, 1520 - h + 102, 40, YEL if col != YEL else NAVY)
            person(ctx, x, 1520 - h, 0.8, SKINS[i + 1], WHITE, PANTS[i], HAIRS[i], style=("cap", "curly", "long")[i],
                   pose=("cheer" if i < 2 else "shrug"), t=t + i, facing=1, label=("SC", "PR", "SC")[i])
    titles(ctx, [("A CAPITAL DE SC", 100, WHITE), ("FICOU ATRÁS!", 110, YEL)], k=clamp((t - S(3)) / 0.5) * 1.0, y=500, gap=118)

def sc_ldb(ctx, t, lt):
    ctx.save(); cam(ctx, 1.06, 20 - 15 * lt)
    sky(ctx, (110, 185, 240), (215, 235, 250)); clouds(ctx, t, 860, seed=9, n=3)
    skyline(ctx, -200, W + 200, 1120, 13, 220, 460, [(235, 235, 240), (200, 215, 235), (240, 225, 205)])
    coffee_rows(ctx, 1120, 1500, t)
    vgrad(ctx, -400, 1500, W + 800, 900, (150, 70, 45), (120, 55, 35))
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 61)
    city_card(ctx, t, 4, "LONDRINA", "LDB", WT(4, 2) - 0.1, WT(4, 5), WE(4, 12) - 0.3); mini_map(ctx, t, "LDB", WT(4, 2) + 0.3, y=980)
    rank_title(ctx, t, 4, "4º LUGAR")

def sc_joi(ctx, t, lt):
    ctx.save(); cam(ctx, 1.05 + 0.03 * lt, 0)
    sky(ctx, (110, 180, 235), (210, 232, 248)); clouds(ctx, t, 880, seed=17, n=3)
    hills(ctx, 1150, (70, 150, 90), seed=3, h=180)
    araucaria(ctx, 80, 1340, 420, t=t); araucaria(ctx, 1010, 1320, 380, t=t)
    cols = [(250, 245, 230), (245, 225, 200), (255, 250, 240), (240, 235, 220)]
    for i in range(5): enxaimel(ctx, -40 + i * 230, 1360, 210, 240, cols[i % 4])
    vgrad(ctx, -400, 1360, W + 800, 900, (110, 170, 90), (80, 140, 70))
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 71)
    city_card(ctx, t, 3, "JOINVILLE", "JOI", WT(5, 2) - 0.1, WT(5, 3), WE(5, 9) - 0.3); mini_map(ctx, t, "JOI", WT(5, 2) + 0.3, y=980)
    rank_title(ctx, t, 5, "3º LUGAR")
    if t >= WT(5, 10):
        k = eob((t - WT(5, 10)) / 0.35); ctx.save(); ctx.translate(W / 2, 880); ctx.scale(k, k)
        pill(ctx, "A MAIOR DE SANTA CATARINA", 0, 0, 52, RED, WHITE); ctx.restore()

def sc_poa(ctx, t, lt):
    ctx.save(); cam(ctx, 1.07 - 0.02 * lt, 10 * lt)
    sky(ctx, (250, 150, 90), (255, 210, 150)); sun(ctx, 760, 1060, 90, t)
    skyline(ctx, -200, W + 200, 1100, 27, 180, 420, [(200, 170, 160), (180, 150, 150), (220, 190, 170)])
    sea(ctx, 1100, 1380, t, (230, 140, 100), (150, 90, 90))
    for i in range(2):
        bx = (i * 520 + t * 50) % (W + 400) - 200; by = 1250 + i * 50 + math.sin(t * 2 + i) * 4
        poly(ctx, [(bx - 70, by), (bx + 70, by), (bx + 50, by + 24), (bx - 50, by + 24)], WHITE)
        line(ctx, [(bx, by), (bx, by - 110)], (90, 60, 30), 4); poly(ctx, [(bx + 3, by - 108), (bx + 60, by - 10), (bx + 3, by - 10)], WHITE)
    vgrad(ctx, -400, 1380, W + 800, 900, (190, 170, 150), (160, 140, 125))
    ctx.restore()
    walkers(ctx, lt, 1830, 1.05, 81)
    city_card(ctx, t, 2, "PORTO ALEGRE", "POA", WT(6, 2) - 0.1, WT(6, 4), WE(6, 11) - 0.3); mini_map(ctx, t, "POA", WT(6, 2) + 0.3, x=200, y=1000)
    rank_title(ctx, t, 6, "2º LUGAR")

def sc_susp(ctx, t, lt):
    z = 1.0 + 0.5 * eio(lt / 3.2) ** 2; shake = math.sin(t * 60) * 4 * clamp((lt - 1.8) / 1.4)
    ctx.save(); cam(ctx, z, shake, 0, 0.02 * lt); aerial(ctx, t, night=True, seed=9); ctx.restore()
    for i in range(2): spotlight_beam(ctx, 300 + i * 480, 1900, math.sin(t * 1.3 + i * 2) * 0.5, 1500, 0.28)
    crowd(ctx, 9, -40, W + 40, 1830, 1.0, t, seed=5, pose="stand", look=0)
    titles(ctx, [("E A MAIOR CIDADE", 104, WHITE), ("DO SUL É", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=520)
    e0, e1 = WT(7, 6), WE(7, 6)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 960); s = 1 + 0.05 * math.sin(t * 10) + 0.25 * clamp((t - e1) / 1.1); ctx.scale(s, s)
        text(ctx, "?" * n, 0, 0, 200, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_cwb(ctx, t, lt):
    ctx.save(); cam(ctx, 1.12 - 0.08 * eo(lt / 1.2), 0)
    sky(ctx, (100, 175, 235), (215, 232, 248)); clouds(ctx, t, 820, seed=19, n=3)
    skyline(ctx, 380, W + 300, 1180, 31, 260, 520, [(230, 232, 238), (195, 210, 230), (245, 235, 220)], wmin=80, wmax=120)
    vgrad(ctx, -400, 1180, W + 800, 900, (110, 170, 90), (80, 140, 70))
    greenhouse(ctx, 260, 1300, 1.0)
    for i in range(6): rr(ctx, 40 + i * 80, 1330, 50, 30, 10); src(ctx, [RED, YEL, (240, 120, 180)][i % 3]); ctx.fill()
    araucaria(ctx, 640, 1300, 360, t=t); araucaria(ctx, 1000, 1330, 420, t=t)
    ctx.restore()
    crowd(ctx, 7, 60, W - 60, 1830, 1.05, t, seed=8, pose="cheer")
    confetti(ctx, t, REV_T)
    city_card(ctx, t, 1, "CURITIBA", "CWB", REV_T + 0.02, WT(9, 1) - 0.4, WE(9, 7) - 0.3); mini_map(ctx, t, "CWB", REV_T + 0.4, x=880, y=1000)
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def sc_soma(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (24, 60, 120), DARK)
    for i in range(3): spotlight_beam(ctx, 180 + i * 360, 1900, math.sin(t + i) * 0.2, 1700, 0.16)
    vgrad(ctx, 0, 1500, W, 420, (40, 80, 140), (20, 40, 80))
    sc = 700 / 1.9e6; base = 1520
    hC = POP["CWB"] * sc * clamp(eob(lt / 0.5), 0, 1.1)
    rr(ctx, 160, base - hC, 300, hC, 16); src(ctx, YEL); ctx.fill()
    text(ctx, "CURITIBA", 310, base - hC + 50, 50, NAVY); text(ctx, fmt(POP["CWB"]), 310, base - hC + 104, 42, NAVY)
    person(ctx, 310, base - hC, 0.8, (224, 172, 125), (28, 92, 170), (40, 50, 80), (40, 26, 18), style="cap", pose="cheer" if t > WT(9, 18) else "stand", t=t, label="PR")
    y = base; parts = [("JOINVILLE", "JOI", (40, 160, 110), 14), ("LONDRINA", "LDB", (240, 120, 40), 15), ("FLORIANÓPOLIS", "FLN", RED, 17)]
    for nm, key, col, wi in parts:
        if t < WT(9, wi) - 0.05: continue
        k = eob((t - WT(9, wi) + 0.05) / 0.35); h = POP[key] * sc * clamp(k, 0, 1)
        rr(ctx, 620, y - h, 300, h - 4, 12); src(ctx, col); ctx.fill()
        if k > 0.6:
            sz = fit(ctx, nm, 40, 280); text(ctx, nm, 770, y - h / 2 - 16, sz, WHITE); text(ctx, fmt(POP[key]), 770, y - h / 2 + 30, 34, WHITE)
        y -= h
    if t >= WT(9, 18):
        tot = POP["JOI"] + POP["LDB"] + POP["FLN"]
        pill(ctx, "JUNTAS: " + fmt(tot), 770, y - 60, 44, WHITE, NAVY)
    titles(ctx, [("SOZINHA, TEM MAIS GENTE", 92, WHITE), ("QUE AS 3 JUNTAS", 104, YEL)], k=clamp((t - WT(9, 8)) / 0.5) * 1.0, y=470, gap=112)

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (250, 225, 190), (235, 200, 160))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    rr(ctx, 140, 780, 420, 440, 12); src(ctx, (120, 190, 240)); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); araucaria(ctx, 260, 1220, 300, t=t); skyline(ctx, 330, 580, 1220, 44, 120, 300, [(240, 240, 245), (200, 215, 235)]); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (241, 194, 150), (40, 160, 110), (40, 50, 80), (120, 70, 30), style="long", pose="phone", facing=1, t=t)
    cms = ["SOU DE CASCAVEL!", "MARINGÁ AQUI", "CAXIAS DO SUL!", "BLUMENAU!"]
    for i, s in enumerate(cms):
        t0 = S(10) + 0.5 + i * 0.5; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40; w = tw(ctx, s, 46) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a)
            text(ctx, s, x + 30, y, 46, NAVY, a=a)
    titles(ctx, [("E VOCÊ, É DE QUAL", 96, WHITE), ("CIDADE DO SUL?", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    if t >= WT(10, 8):
        k = eob((t - WT(10, 8)) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
        pill(ctx, "COMENTA AÍ", 0, 0, 70, RED, WHITE); ctx.restore()

SCENES = [
    (0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, S(2) - 0.15, sc_regiao), (S(2) - 0.15, S(3) - 0.15, sc_fln), (S(3) - 0.15, S(4) - 0.15, sc_surpresa),
    (S(4) - 0.15, S(5) - 0.15, sc_ldb), (S(5) - 0.15, S(6) - 0.15, sc_joi), (S(6) - 0.15, S(7) - 0.15, sc_poa), (S(7) - 0.15, REV_T, sc_susp),
    (REV_T, WT(9, 8) - 0.2, sc_cwb), (WT(9, 8) - 0.2, S(10) - 0.15, sc_soma), (S(10) - 0.15, TOTAL + 0.1, sc_comment)]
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
