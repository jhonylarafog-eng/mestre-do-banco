# Vídeo 10 (22/12): Cabaceiras (PB), a "Roliúde Nordestina" — formato novo (cenários + personagens + dados)
import json, math, random, subprocess, sys
import cairocffi as cairo
from lib import *

TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
def S(n): return LINES[n]["start"]
def WT(n, i): return S(n) + LINES[n]["words"][i][1]
def WE(n, i): return S(n) + LINES[n]["words"][i][2]

# dados: IBGE Censo 2022 (SIDRA 4709: Cabaceiras-PB 5.335 hab.); fatos em 2+ fontes (ver README)
POP = 5335
CAB = (-36.287, -7.489); JPA = (-34.863, -7.115)
REV_T = S(7) - 0.08   # a voz começa ~80 ms antes do tempo da palavra (conferido pela energia do áudio)

def cam(ctx, z=1.0, px=0, py=0, rot=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + px, cy + py); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- overlays
SOURCE = "Fonte: IBGE · Jornal da Paraíba · Correio Braziliense"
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

# ---------------------------------------------------------------- cenas
def sertao_bg(ctx, t, night=False, base=1240):
    if night:
        sky(ctx, (8, 14, 40), (30, 40, 80))
        rnd = random.Random(3)
        for i in range(70): circle(ctx, rnd.uniform(-200, W + 200), rnd.uniform(-100, 1000), rnd.uniform(1.5, 3.5), WHITE, 0.5 + 0.5 * abs(math.sin(t * 2 + i)))
        circle(ctx, 820, 720, 60, (240, 240, 220))
        hills(ctx, base - 40, (40, 40, 60), seed=5, h=200); hills(ctx, base, (55, 50, 70), seed=9, h=120)
        sertao_ground(ctx, base, c1=(60, 52, 64), c2=(40, 36, 50))
    else:
        sky(ctx, (120, 195, 245), (250, 225, 170)); sun(ctx, 830, 700, 80, t)
        hills(ctx, base - 40, (190, 140, 95), seed=5, h=220); hills(ctx, base, (170, 120, 78), seed=9, h=130)
        sertao_ground(ctx, base)

def town(ctx, base, seed=1, x0=-60, n=6, night=False):
    cols = [(250, 220, 150), (240, 180, 140), (200, 225, 200), (245, 240, 225), (230, 200, 120), (190, 215, 235)]
    for i in range(n):
        c = cols[(i + seed) % 6]
        if night: c = mix(c, DARK, 0.6)
        house(ctx, x0 + i * 190, base, 185, 200 + (i % 2) * 30, c, seed=i + seed, roof=(180, 90, 55) if not night else (70, 40, 40))

def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.25 - 0.2 * eo(lt / 4.0), 0, 30)
    sertao_bg(ctx, t)
    for x, h in ((120, 260), (980, 300), (760, 200)): cactus(ctx, x, 1300, h)
    town(ctx, 1260, seed=2, x0=-120, n=7)
    rock(ctx, 300, 1330, 1.2); rock(ctx, 820, 1350, 0.9)
    ctx.restore()
    # letreiro escondido: interrogações na encosta
    k = eob((lt + 0.35) / 0.45)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 800 - abs(math.sin(lt * 4)) * 20); ctx.scale(k, k)
        clapper(ctx, 0, 0, 1.25, "?", t, open_=abs(math.sin(lt * 5)) * 0.6); ctx.restore()
    for i, (x, f) in enumerate(((260, 1), (820, -1))):
        person(ctx, x, 1830, 1.2, SKINS[i * 2], (40, 160, 110) if i else (255, 204, 0), PANTS[i], HAIRS[i], style=("cap", "long")[i], pose="point" if lt > 1.0 else "think", facing=f, t=t)

def sc_seca(ctx, t, lt):
    ctx.save(); cam(ctx, 1.05 + 0.03 * lt, -10 * lt)
    sky(ctx, (250, 200, 120), (255, 230, 170))
    sun(ctx, W / 2, 760, 120 + 6 * math.sin(t * 3), t)
    hills(ctx, 1200, (200, 140, 90), seed=6, h=180); sertao_ground(ctx, 1240, c1=(225, 170, 105), c2=(200, 145, 85))
    for x, h in ((60, 300), (1000, 260)): cactus(ctx, x, 1330, h)
    # ar quente subindo
    for i in range(6):
        pts = [(150 + i * 160 + math.sin(y / 40 + t * 4 + i) * 10, y) for y in range(1000, 1240, 20)]
        line(ctx, pts, WHITE, 4, 0.18)
    ctx.restore()
    # nuvem de chuva cortada
    k = eob((t - WT(1, 6)) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(780, 1000); ctx.scale(k, k)
        cloud(ctx, -58, -5, 1.0, 1.0)
        for d in (-40, 0, 40): line(ctx, [(d, 60), (d - 10, 100)], (90, 160, 230), 8)
        circle(ctx, 0, 30, 150, RED, 0.0)
        ctx.new_path(); ctx.arc(0, 20, 140, 0, 2 * math.pi); src(ctx, RED); ctx.set_line_width(16); ctx.stroke()
        line(ctx, [(-100, 120), (100, -80)], RED, 16)
        ctx.restore()
    person(ctx, 300, 1840, 1.3, (198, 134, 88), (255, 255, 255), (60, 60, 70), (20, 14, 10), style="cap", pose="think", facing=1, t=t)
    # gotas de suor
    for i in range(2):
        yy = 1470 + ((t * 60 + i * 30) % 60)
        circle(ctx, 350 + i * 12, yy, 7, (150, 210, 255))
    titles(ctx, [("A CIDADE ONDE MENOS", 92, WHITE), ("CHOVE NO BRASIL", 104, YEL)], k=clamp((t - WT(1, 4)) / 0.5) * 1.0, y=500)

def sc_set(ctx, t, lt):
    ctx.save(); cam(ctx, 1.04 + 0.02 * lt, 15 * lt)
    sertao_bg(ctx, t, base=1200)
    for x, h in ((80, 240), (1000, 280)): cactus(ctx, x, 1260, h)
    rock(ctx, 640, 1280, 1.4)
    ctx.restore()
    camera(ctx, 250, 1760, 1.3, t)
    director_chair(ctx, 900, 1800, 1.1)
    person(ctx, 600, 1820, 1.15, (241, 194, 150), (150, 80, 190), (40, 50, 80), (120, 70, 30), style="long", pose="wave", facing=-1, t=t)
    person(ctx, 740, 1850, 1.15, (110, 66, 40), (240, 120, 40), (60, 60, 70), (20, 14, 10), style="short", pose="stand", facing=-1, t=t)
    tc = WT(2, 13)
    open_ = 0.6 if t < tc - 0.15 else clamp((tc - t) / 0.15) * 0.6 if t < tc else 0
    kc = eob((t - S(2) - 0.3) / 0.4)
    if kc > 0:
        ctx.save(); ctx.translate(420, 1160); ctx.rotate(-0.15); ctx.scale(kc * 0.8, kc * 0.8); clapper(ctx, 0, 0, 1, "CENA 1", t, open_); ctx.restore()
    titles(ctx, [("SOL QUASE O ANO TODO", 92, YEL)], k=clamp((t - WT(2, 4)) / 0.5) * 1.0, y=500)
    if t >= tc:
        k = eob((t - tc) / 0.3); ctx.save(); ctx.translate(W / 2, 640); ctx.scale(k, k); pill(ctx, "ATRAIU O CINEMA", 0, 0, 62, RED, WHITE); ctx.restore()

def sc_tela(ctx, t, lt):
    ctx.save(); cam(ctx, 1.02 + 0.03 * lt)
    sky(ctx, (60, 50, 110), (240, 140, 90)); hills(ctx, 1200, (90, 60, 70), seed=3, h=160)
    sertao_ground(ctx, 1240, c1=(150, 110, 80), c2=(120, 85, 60))
    town(ctx, 1240, seed=4, x0=-140, n=7)
    # telão
    rr(ctx, 180, 640, 720, 420, 10); src(ctx, (30, 30, 36)); ctx.fill()
    rr(ctx, 200, 660, 680, 380, 6); src(ctx, (250, 245, 225)); ctx.fill()
    line(ctx, [(260, 1060), (260, 1300)], (30, 30, 36), 14); line(ctx, [(820, 1060), (820, 1300)], (30, 30, 36), 14)
    ctx.restore()
    # contagem de produções na tela
    t0 = WT(3, 2); v = int(round(50 * eo((t - t0) / 0.9))) if t >= t0 else 0
    if t >= S(3) - 0.1:
        text(ctx, f"+{v}", W / 2, 820, 190, RED, stroke=DARK, sw=8)
        if t >= WT(3, 3) - 0.05: text(ctx, "FILMES E SÉRIES", W / 2, 960, 64, NAVY)
    crowd(ctx, 8, -40, W + 40, 1820, 1.0, t, seed=21, pose="stand", look=0)
    # claquetes voando
    for i in range(4):
        p = (t - S(3) - 0.2 - i * 0.45) / 1.6
        if 0 <= p <= 1:
            ctx.save(); ctx.translate(lerp(-150, W + 150, p) if i % 2 == 0 else lerp(W + 150, -150, p), 600 + i * 30 - math.sin(p * math.pi) * 120); ctx.rotate(p * 6)
            clapper(ctx, 0, 0, 0.35); ctx.restore()

def sc_auto(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (24, 60, 120), DARK)
    for i in range(2): spotlight_beam(ctx, 200 + i * 680, 1900, math.sin(t * 1.4 + i * 2) * 0.35, 1600, 0.22)
    vgrad(ctx, 0, 1500, W, 420, (40, 80, 140), (20, 40, 80))
    camera(ctx, 840, 1760, 1.1, t)
    k = eob((t - WT(4, 1) + 0.15) / 0.45)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 880); ctx.rotate(-0.05); ctx.scale(1.9 * k, 1.9 * k)
        clapper(ctx, 0, 0, 1, "O AUTO DA COMPADECIDA", t, open_=0.0); ctx.restore()
        pill(ctx, "FILME DE 2000", W / 2, 1180, 52, YEL, NAVY)
    person(ctx, 230, 1830, 1.2, (224, 172, 125), (28, 92, 170), (40, 50, 80), (40, 26, 18), style="cap", pose="wave", facing=1, t=t)
    titles(ctx, [("INCLUSIVE", 96, WHITE)], k=clamp((t - S(4) + 0.1) / 0.4) * 1.0, y=500)

NE_COD = ["21", "22", "23", "24", "25", "26", "27", "28", "29"]
def sc_mapa(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (16, 40, 86), DARK)
    for x in range(0, W, 90): line(ctx, [(x, 0), (x, H)], (30, 58, 110), 2)
    for y in range(0, H, 90): line(ctx, [(0, y), (W, y)], (30, 58, 110), 2)
    z = 1.0 + 1.1 * eio((t - WT(5, 3)) / 1.5)
    P0 = mapproj(NEBB, 540, 980, 760); cx, cy = P0(*CAB)
    ctx.save(); ctx.translate(540, 980); ctx.scale(z, z); ctx.translate(-lerp(540, cx, (z - 1) / 1.1), -lerp(980, cy, (z - 1) / 1.1))
    P = draw_map(ctx, NE_COD, NEBB, 540, 980, 760, {"25": YEL}, base=(50, 100, 175), edge=(16, 40, 86), ew=3 / z)
    x1, y1 = P(*CAB); x2, y2 = P(*JPA)
    kr = clamp((t - WT(5, 8)) / 1.0)
    if kr > 0:
        pts = [(lerp(x1, x2, u), lerp(y1, y2, u) - math.sin(u * math.pi) * 18) for u in [i / 30 * kr for i in range(31)]]
        line(ctx, pts, RED, 6 / z)
    mappin(ctx, x1, y1, 14 / z, RED, eob((t - WT(5, 3)) / 0.4))
    if t >= WT(5, 13): mappin(ctx, x2, y2, 11 / z, WHITE, eob((t - WT(5, 13)) / 0.4))
    jx, jy = ctx.user_to_device(x2, y2)
    ctx.restore()
    if t >= WT(5, 13):
        text(ctx, "JOÃO PESSOA", min(jx, W - 170), jy + 50, 44, WHITE, stroke=DARK, sw=6)
    if t >= WT(5, 8):
        k = eob((t - WT(5, 8)) / 0.4); ctx.save(); ctx.translate(W / 2, 640); ctx.scale(k, k); pill(ctx, "≈ 190 KM DE JOÃO PESSOA", 0, 0, 52, RED, WHITE); ctx.restore()
    titles(ctx, [("CARIRI DA PARAÍBA", 100, YEL)], k=clamp((t - WT(5, 3)) / 0.5) * 1.0, y=500)
    # carro na estrada embaixo
    rr(ctx, -20, 1560, W + 40, 120, 0); src(ctx, (70, 70, 80)); ctx.fill()
    for i in range(-1, 8): rr(ctx, i * 180 - (t * 200) % 180, 1612, 90, 12, 5); src(ctx, YEL, 0.8); ctx.fill()
    for i, x in enumerate((90, 980)): cactus(ctx, x, 1560, 160)
    car(ctx, 520 + math.sin(t * 1.5) * 30, 1640, 1.0, RED, t)

def sc_susp(ctx, t, lt):
    z = 1.0 + 0.4 * eio(lt / 3.0) ** 2; shake = math.sin(t * 60) * 4 * clamp((lt - 1.5) / 1.3)
    ctx.save(); cam(ctx, z, shake, 0)
    sertao_bg(ctx, t, night=True); town(ctx, 1240, seed=5, x0=-120, n=7, night=True)
    ctx.restore()
    for i in range(2): spotlight_beam(ctx, 300 + i * 480, 1900, math.sin(t * 1.3 + i * 2) * 0.5, 1500, 0.28)
    crowd(ctx, 9, -40, W + 40, 1820, 1.0, t, seed=5, pose="stand", look=0)
    titles(ctx, [("E O NOME DESSA", 104, WHITE), ("CIDADE É", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=520)
    e0, e1 = WT(6, 5), WE(6, 5)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 960); s = 1 + 0.05 * math.sin(t * 10) + 0.25 * clamp((t - e1) / 1.1); ctx.scale(s, s)
        text(ctx, "?" * n, 0, 0, 200, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_cab(ctx, t, lt):
    ctx.save(); cam(ctx, 1.15 - 0.1 * eo(lt / 1.5), 0, 20)
    sertao_bg(ctx, t, base=1220)
    # letreiro na encosta (sobe letra por letra no "letreiro")
    kl = clamp((t - WT(8, 13) + 0.1) / 1.6)
    letreiro(ctx, W / 2 + 40, 1010, 0.72, kl)
    for x, h in ((70, 280), (1010, 240)): cactus(ctx, x, 1290, h)
    town(ctx, 1290, seed=1, x0=-100, n=7)
    sertao_ground(ctx, 1290)
    ctx.restore()
    pf = t >= WT(8, 13)
    crowd(ctx, 6, 40, W - 40, 1820, 1.05, t, seed=12, pose="cheer" if not pf else "stand")
    if pf: person(ctx, 930, 1860, 1.15, (241, 194, 150), (0, 150, 170), (40, 50, 80), (40, 26, 18), style="bun", pose="phone", facing=-1, t=t)
    confetti(ctx, t, REV_T, seed=4, n=70)
    # cartão do nome
    k = eob((t - REV_T) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 600); ctx.scale(k, k); ctx.translate(-W / 2, -600)
        rr(ctx, 70, 420, 940, 380, 44); src(ctx, DARK, 0.88); ctx.fill()
        rr(ctx, 70, 420, 940, 380, 44); src(ctx, YEL); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "CABACEIRAS", W / 2, 520, 120, YEL)
        pill(ctx, "PARAÍBA", W / 2, 612, 34, BLUE, WHITE, padx=26, pady=8, font="Poppins")
        t0 = WT(8, 6)
        if t >= t0:
            v = POP * eo((t - t0) / 0.7)
            text(ctx, fmt(v) + " HABITANTES", W / 2, 700, 70, WHITE)
            text(ctx, "IBGE, Censo 2022", W / 2, 765, 30, SKY, font="Poppins")
        ctx.restore()
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()
    if t >= WT(8, 18):
        k = eob((t - WT(8, 18)) / 0.35); ctx.save(); ctx.translate(W / 2, 860); ctx.scale(k, k)
        pill(ctx, "“ROLIÚDE NORDESTINA”", 0, 0, 56, RED, WHITE); ctx.restore()

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (250, 225, 190), (235, 200, 160))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    rr(ctx, 140, 780, 420, 440, 12); src(ctx, (250, 215, 160)); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); hills(ctx, 1150, (200, 150, 100), seed=2, h=120); cactus(ctx, 420, 1220, 160); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (141, 85, 50), (255, 204, 0), (40, 50, 80), (20, 14, 10), style="short", pose="phone", facing=1, t=t)
    cms = ["A MINHA TEM!", "AQUI É A TERRA DO QUEIJO", "TEM FESTA FAMOSA AQUI", "QUERO VISITAR!"]
    for i, s in enumerate(cms):
        t0 = S(9) + 0.5 + i * 0.6; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40
            sz = 46; w = tw(ctx, s, sz) + 140
            if w > 700: sz = 38; w = tw(ctx, s, sz) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a)
            text(ctx, s, x + 30, y, sz, NAVY, a=a)
    titles(ctx, [("E A SUA CIDADE, TEM", 92, WHITE), ("ALGUMA FAMA ASSIM?", 96, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    if t >= WT(9, 8):
        k = eob((t - WT(9, 8)) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
        pill(ctx, "COMENTA AÍ", 0, 0, 70, RED, WHITE); ctx.restore()

SCENES = [
    (0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, S(2) - 0.15, sc_seca), (S(2) - 0.15, S(3) - 0.15, sc_set), (S(3) - 0.15, S(4) - 0.15, sc_tela),
    (S(4) - 0.15, S(5) - 0.15, sc_auto), (S(5) - 0.15, S(6) - 0.15, sc_mapa), (S(6) - 0.15, REV_T, sc_susp), (REV_T, S(9) - 0.15, sc_cab),
    (S(9) - 0.15, TOTAL + 0.1, sc_comment)]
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
