import json, math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
AN = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
PB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
NAVY = (12, 30, 66); BLUE = (28, 92, 170); SKY = (96, 188, 240); YEL = (255, 204, 0)
WHITE = (255, 255, 255); DARK = (8, 20, 46); RED = (235, 64, 64)
TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
_fc = {}
def F(path, s):
    k = (path, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, s)
    return _fc[k]

def clamp(x, a=0, b=1): return max(a, min(b, x))
def eob(x):  # ease out back
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def S(n): return LINES[n]["start"]
def WT(n, i): return S(n) + LINES[n]["words"][i][1]
def fmt(v): return f"{int(v):,}".replace(",", ".")

# ---------- background (drawn once)
random.seed(4)
BG = Image.new("RGB", (W, H), NAVY); bd = ImageDraw.Draw(BG)
for y in range(H):
    k = y / H; c = tuple(int(NAVY[i] * (1 - k * 0.35) + DARK[i] * k * 0.35) for i in range(3))
    bd.line([(0, y), (W, y)], fill=c)
for x in range(0, W, 90): bd.line([(x, 0), (x, H)], fill=(20, 42, 86), width=2)
for y in range(0, H, 90): bd.line([(0, y), (W, y)], fill=(20, 42, 86), width=2)
x = -20
while x < W:
    w = random.randint(70, 150); h = random.randint(120, 330)
    bd.rectangle([x, H - h, x + w - 8, H], fill=(22, 52, 104))
    for yy in range(H - h + 20, H - 10, 40):
        for xx in range(x + 14, x + w - 30, 30):
            if random.random() < 0.25: bd.rectangle([xx, yy, xx + 12, yy + 18], fill=(255, 204, 0) if random.random() < .5 else (60, 100, 160))
    x += w

def txt(d, xy, s, font, fill, stroke=8, sfill=DARK, anchor="mm"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def fit(d, s, path, size, maxw):
    while size > 20 and d.textlength(s, font=F(path, size)) > maxw: size -= 4
    return F(path, size)

def pill(d, cx, cy, s, font, bg, fg, padx=40, pady=22):
    tw = d.textlength(s, font=font); b = font.getbbox(s); th = b[3] - b[1]
    d.rounded_rectangle([cx - tw / 2 - padx, cy - th / 2 - pady, cx + tw / 2 + padx, cy + th / 2 + pady], radius=(th + 2 * pady) // 2, fill=bg)
    d.text((cx, cy), s, font=font, fill=fg, anchor="mm")

def house(d, x, y, s, col):
    d.rectangle([x, y, x + s, y + s * .8], fill=col)
    d.polygon([(x - s * .15, y), (x + s / 2, y - s * .55), (x + s * 1.15, y)], fill=col)
    d.rectangle([x + s * .38, y + s * .4, x + s * .62, y + s * .8], fill=NAVY)

def pin(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.polygon([(cx - r * .8, cy + r * .5), (cx + r * .8, cy + r * .5), (cx, cy + r * 2)], fill=col)
    d.ellipse([cx - r * .42, cy - r * .42, cx + r * .42, cy + r * .42], fill=NAVY)

def header(d):
    f = F(AN, 46)
    a, b = "RAIO-X ", "DAS CIDADES"; wa = d.textlength(a, font=f); wb = d.textlength(b, font=f)
    x0 = W / 2 - (wa + wb) / 2
    d.text((x0, 300), a, font=f, fill=YEL, anchor="lm"); d.text((x0 + wa, 300), b, font=f, fill=WHITE, anchor="lm")
    d.text((W / 2, 352), "Fonte: IBGE · Censo 2022 e histórico municipal", font=F(PB, 30), fill=SKY, anchor="mm")

def caption(d, t, n):
    ws = LINES[n]["words"]; st = S(n)
    words = [w[0].upper() for w in ws]
    # group in chunks of 3 words
    chunks = [list(range(i, min(i + 3, len(ws)))) for i in range(0, len(ws), 3)]
    cur = None
    for ch in chunks:
        if st + ws[ch[0]][1] - 0.05 <= t: cur = ch
    if cur is None: return
    f = F(AN, 96); parts = [words[i] for i in cur]
    tot = sum(d.textlength(p, font=f) for p in parts) + 26 * (len(parts) - 1)
    x = W / 2 - tot / 2
    for i, p in zip(cur, parts):
        on = st + ws[i][1] - 0.03 <= t
        col = YEL if on and (i == len(ws) - 1 or t < st + ws[i + 1][1] - 0.03) else WHITE
        d.text((x, 1420), p, font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=DARK)
        x += d.textlength(p, font=f) + 26


# ---------- mapa do Brasil por UF (malha IBGE)
GEO = json.load(open("br_uf.json"))
UF = {"11":"RO","12":"AC","13":"AM","14":"RR","15":"PA","16":"AP","17":"TO","21":"MA","22":"PI","23":"CE","24":"RN","25":"PB","26":"PE","27":"AL","28":"SE","29":"BA","31":"MG","32":"ES","33":"RJ","35":"SP","41":"PR","42":"SC","43":"RS","50":"MS","51":"MT","52":"GO","53":"DF"}
COD = {v: k for k, v in UF.items()}
COUNT = {"MG":853,"SP":645,"RS":497,"BA":417,"PR":399,"SC":295,"GO":246,"PI":224,"PB":223,"MA":217,"PE":185,"CE":184,"RN":167,"PA":144,"MT":141,"TO":139,"AL":102,"RJ":92,"MS":79,"ES":78,"SE":75,"AM":62,"RO":52,"AC":22,"AP":16,"RR":15,"DF":1}
assert sum(COUNT.values()) == 5570
NORTE = ["AM","PA","AC","RO","RR","AP","TO"]; assert sum(COUNT[u] for u in NORTE) == 450
allpts = [p for rings in GEO.values() for r in rings for p in r]
LON0, LON1 = min(p[0] for p in allpts), max(p[0] for p in allpts)
LAT0, LAT1 = min(p[1] for p in allpts), max(p[1] for p in allpts)
CLAT = math.cos(math.radians((LAT0 + LAT1) / 2))
MW, MH = (LON1 - LON0) * CLAT, (LAT1 - LAT0)
def proj(lon, lat, cx, cy, size):
    k = size / max(MW, MH)
    return (cx + ((lon - LON0) * CLAT - MW / 2) * k, cy - ((lat - LAT0) - MH / 2) * k)
def centroid(uf):
    r = max(GEO[COD[uf]], key=len); return (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
DIM = (34, 66, 120); EDGE = (12, 30, 66)
_mc = {}
def map_img(size, fills):
    key = (size, tuple(sorted(fills.items())))
    if key in _mc: return _mc[key]
    s2 = size * 2; pad = 20
    im = Image.new("RGBA", (s2 + 2 * pad, s2 + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for cod, rings in GEO.items():
        col = fills.get(UF[cod], DIM)
        for r in rings:
            pts = [proj(lo, la, s2 / 2 + pad, s2 / 2 + pad, s2) for lo, la in r]
            d.polygon(pts, fill=col, outline=EDGE, width=4)
    im = im.resize((size + pad, size + pad), Image.LANCZOS)
    if len(_mc) > 80: _mc.clear()
    _mc[key] = im; return im
def put_map(im, cx, cy, size, fills, glow=None):
    m = map_img(size, fills); im.paste(m, (int(cx - m.width / 2), int(cy - m.height / 2)), m)
def ufxy(uf, cx, cy, size):
    lo, la = centroid(uf); return proj(lo, la, cx, cy, size)

def first_of(n, keys):
    for i, w in enumerate(LINES[n]["words"]):
        if w[0].lower().strip(",.?") in keys: return i
    return 0

# ---------- mapa do Brasil por UF (malha IBGE)
GEO = json.load(open("br_uf.json"))
allpts = [p for rings in GEO.values() for r in rings for p in r]
LON0, LON1 = min(p[0] for p in allpts), max(p[0] for p in allpts)
LAT0, LAT1 = min(p[1] for p in allpts), max(p[1] for p in allpts)
CLAT = math.cos(math.radians((LAT0 + LAT1) / 2))
MW, MH = (LON1 - LON0) * CLAT, (LAT1 - LAT0)
def proj(lon, lat, cx, cy, size):
    k = size / max(MW, MH)
    return (cx + ((lon - LON0) * CLAT - MW / 2) * k, cy - ((lat - LAT0) - MH / 2) * k)
DIM = (34, 66, 120); EDGE = (12, 30, 66)
_mc = {}
def map_img(size, fills):
    key = (size, tuple(sorted(fills.items())))
    if key in _mc: return _mc[key]
    s2 = size * 2; pad = 20
    im = Image.new("RGBA", (s2 + 2 * pad, s2 + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for cod, rings in GEO.items():
        col = fills.get(cod, DIM)
        for r in rings:
            d.polygon([proj(lo, la, s2 / 2 + pad, s2 / 2 + pad, s2) for lo, la in r], fill=col, outline=EDGE, width=4)
    im = im.resize((size + pad, size + pad), Image.LANCZOS); _mc[key] = im; return im
def put_map(im, cx, cy, size, fills):
    m = map_img(size, fills); im.paste(m, (int(cx - m.width / 2), int(cy - m.height / 2)), m)

# dados: nomes e população dos 5.570 municípios (IBGE, SIDRA 4709, Censo 2022); contagem de letras em código
NAME_LINES = ["VILA BELA", "DA", "SANTÍSSIMA", "TRINDADE"]
NLET = sum(c.isalpha() for c in "".join(NAME_LINES)); assert NLET == 28
POP = 16774
VB = (-59.95, -15.01); CUI = (-56.10, -15.60)
def first_of(n, keys, after=0):
    for i, w in enumerate(LINES[n]["words"]):
        if i >= after and w[0].lower().strip(",.?") in keys: return i
    return 0
def TW(n, *keys): return WT(n, first_of(n, keys))
random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(-3, 3), random.uniform(5, 11), random.choice([YEL, WHITE, SKY, RED]), random.uniform(0, 6.28)) for _ in range(120)]
def scene_of(t):
    k = 0
    for i, L in enumerate(LINES):
        if t >= L["start"] - 0.02: k = i
    return k

TS, GAP = 84, 8
def tiles(d, cy, t, shown=None, reveal_t=None, jit=0.0, count_to=None, scale=1.0, col_q=BLUE):
    """desenha os 28 ladrilhos em 4 linhas; shown = nº de ladrilhos visíveis; reveal_t = instante em que as letras viram"""
    ts = TS * scale; gp = GAP * scale; k = 0
    y = cy - (len(NAME_LINES) * (ts + gp) - gp) / 2
    for line in NAME_LINES:
        words = line.split(" ")
        lw = sum(len(w) for w in words) * (ts + gp) - gp + (len(words) - 1) * ts * 0.5
        x = W / 2 - lw / 2
        for wi, w in enumerate(words):
            for ch in w:
                if shown is not None and k >= shown: return
                rx, ry = (random.uniform(-jit, jit), random.uniform(-jit, jit)) if jit else (0, 0)
                flip = None
                if reveal_t is not None and t >= reveal_t + k * 0.022:
                    flip = clamp((t - reveal_t - k * 0.022) / 0.12)
                if flip is None:
                    d.rounded_rectangle([x + rx, y + ry, x + ts + rx, y + ts + ry], radius=12 * scale, fill=col_q, outline=SKY, width=3)
                    lab = str(k + 1) if count_to is not None else "?"
                    d.text((x + ts / 2 + rx, y + ts / 2 + ry), lab, font=F(AN, int(ts * (0.45 if count_to is not None else 0.62))), fill=WHITE, anchor="mm")
                else:
                    sq = abs(1 - 2 * flip) if flip < 1 else 1
                    hh = ts / 2 * max(0.08, sq)
                    fill = YEL if flip >= 0.5 else col_q
                    d.rounded_rectangle([x, y + ts / 2 - hh, x + ts, y + ts / 2 + hh], radius=12 * scale, fill=fill)
                    if flip >= 0.8:
                        d.text((x + ts / 2, y + ts / 2), ch, font=F(AN, int(ts * 0.7)), fill=NAVY, anchor="mm")
                x += ts + gp; k += 1
            x += ts * 0.5 - gp + gp
        y += ts + gp

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    n = scene_of(t); lt = t - S(n); shake = (0, 0); zoom = 1.0 + 0.05 * math.exp(-lt * 6)
    header(d)
    if n == 0:
        txt(d, (W / 2, 470), "QUAL CIDADE TEM", F(AN, 124), WHITE)
        tc = TW(0, "nome")
        if t >= tc - 0.05:
            k = eob((t - tc + 0.05) / 0.35)
            pill(d, W / 2, 615, "O NOME MAIS COMPRIDO?", F(AN, max(10, int(84 * k))), RED, WHITE, padx=44, pady=22)
        tiles(d, 1000, t, jit=2)
        caption(d, t, 0)
    elif n == 1:
        txt(d, (W / 2, 470), "O NOME DELA TEM", F(AN, 116), WHITE)
        tv = TW(1, "vinte")
        sh = int(28 * eo((t - tv + 0.3) / 1.4)) if t >= tv - 0.3 else 0
        tiles(d, 960, t, shown=sh, count_to=True)
        if t >= tv - 0.05:
            k = eob((t - tv + 0.05) / 0.35)
            txt(d, (W / 2, 1330), "28 LETRAS", F(AN, max(10, int(150 * k))), YEL, stroke=12)
    elif n == 2:
        tm = TW(2, "mato")
        txt(d, (W / 2, 470), "ELA FICA EM", F(AN, 116), WHITE)
        if t >= tm - 0.05: txt(d, (W / 2, 600), "MATO GROSSO", F(AN, 120), YEL)
        fills = {"51": YEL} if t >= tm - 0.05 else {}
        put_map(im, W / 2 + 60, 1000, 560, fills); d = ImageDraw.Draw(im)
        if t >= tm - 0.05:
            px, py = proj(*VB, W / 2 + 60, 1000, 560)
            pin(d, px, py - 50 - abs(math.sin((t - tm) * 5)) * 18, 30, RED)
        tb = TW(2, "bolívia")
        tf = TW(2, "fronteira")
        if t >= tf - 0.05:
            px, py = proj(*VB, W / 2 + 60, 1000, 560)
            d.line([(px - 20, py), (150, py + 90)], fill=WHITE, width=5)
            if t >= tb - 0.05:
                pill(d, 200, py + 140, "BOLÍVIA", F(AN, max(10, int(60 * eob((t - tb + 0.05) / 0.3)))), RED, WHITE, padx=26, pady=14)
            else:
                pill(d, 210, py + 140, "FRONTEIRA", F(AN, 52), BLUE, WHITE, padx=24, pady=14)
    elif n == 3:
        tc = TW(3, "capital")
        txt(d, (W / 2, 470), "JÁ FOI A", F(AN, 116), WHITE)
        if t >= tc - 0.05:
            k = eob((t - tc + 0.05) / 0.35)
            txt(d, (W / 2, 620), "CAPITAL DO ESTADO", F(AN, max(10, int(110 * k))), YEL, stroke=10)
        # linha do tempo
        y = 960
        d.rounded_rectangle([140, y - 8, 940, y + 8], radius=8, fill=SKY)
        k1 = eob((t - S(3) - 0.2) / 0.4)
        if k1 > 0.05:
            d.ellipse([200 - 30 * k1, y - 30 * k1, 200 + 30 * k1, y + 30 * k1], fill=YEL)
            d.text((200, y - 90), "1752", font=F(AN, 80), fill=YEL, anchor="mm")
            d.text((200, y + 90), "ELA", font=F(AN, 60), fill=WHITE, anchor="mm")
            d.text((200, y + 150), "capital", font=F(PB, 38), fill=SKY, anchor="mm")
        tcu = TW(3, "cuiabá")
        if t >= tcu - 0.05:
            k2 = eob((t - tcu + 0.05) / 0.35)
            d.ellipse([880 - 30 * k2, y - 30 * k2, 880 + 30 * k2, y + 30 * k2], fill=WHITE)
            d.text((880, y - 90), "1835", font=F(AN, 80), fill=WHITE, anchor="mm")
            d.text((880, y + 90), "CUIABÁ", font=F(AN, 60), fill=WHITE, anchor="mm")
            d.text((880, y + 150), "nova capital", font=F(PB, 38), fill=SKY, anchor="mm")
        ta = TW(3, "antes")
        if t >= ta - 0.05:
            d.text((W / 2, 1300), "muito antes de Cuiabá", font=F(PB, 46), fill=WHITE, anchor="mm")
    elif n == 4:
        te = S(4) + LINES[4]["words"][-1][1]; T5 = S(5); prog = clamp((t - S(4)) / (T5 - S(4)))
        txt(d, (W / 2, 470), "O NOME DESSA", F(AN, 120), WHITE)
        txt(d, (W / 2, 600), "CIDADE", F(AN, 120), YEL)
        tiles(d, 1000, t, jit=2 + 10 * prog ** 2, col_q=(28, 70, 130))
        a = (prog ** 2) * 30; sx, sy = random.uniform(-a, a), random.uniform(-a, a)
        sc = 1 + 0.25 * prog ** 2; bw, bh = 170 * sc, 150 * sc
        d.rounded_rectangle([W / 2 - bw + sx, 1000 - bh + sy, W / 2 + bw + sx, 1000 + bh + sy], radius=40, fill=BLUE, outline=YEL, width=10)
        q = 1 + (0.05 + 0.15 * prog) * math.sin(t * (10 + 30 * prog))
        txt(d, (W / 2 + sx, 1000 + sy), "?", F(AN, int(240 * sc * q)), WHITE, stroke=0)
        if t >= te - 0.05:
            kk = eob((t - te + 0.05) / 0.3)
            txt(d, (W / 2, 1380), "É...", F(AN, max(10, int(130 * kk))), WHITE, stroke=10)
    elif n == 5:
        if lt < 0.22:
            im.paste((255, 255, 255), [0, 0, W, H]); d = ImageDraw.Draw(im); header(d)
        for (cx, cy, vx, sz, col, ph) in CONF:
            y = cy + lt * 520; x = cx + vx * lt * 60 + 30 * math.sin(lt * 4 + ph)
            if 380 < y < 1560: d.rectangle([x, y, x + sz, y + sz * 1.6], fill=col)
        tiles(d, 960, t, reveal_t=S(5))
        if lt > 0.7:
            pill(d, W / 2, 1300, "MATO GROSSO", F(AN, 64), BLUE, WHITE)
        txt(d, (W / 2, 520), "O MAIOR NOME DO BRASIL", F(AN, 84), WHITE)
        if lt < 0.45: shake = (random.randint(-16, 16), random.randint(-16, 16))
    elif n == 6:
        tiles(d, 700, t, reveal_t=-10, scale=0.62)
        txt(d, (W / 2, 470), "28 LETRAS", F(AN, 120), YEL, stroke=10)
        tt3 = TW(6, "três")
        if t >= tt3 - 0.05:
            k = eob((t - tt3 + 0.05) / 0.35)
            txt(d, (W / 2, 1010), "CONTRA SÓ 3", F(AN, max(10, int(110 * k))), WHITE, stroke=9)
        for i, (nm, key) in enumerate((("ITU", "itu"), ("UBÁ", "ubá"), ("ICÓ", "icó"))):
            tk = TW(6, key)
            if t < tk - 0.05: continue
            k = eob((t - tk + 0.05) / 0.3); y = 1150 + i * 110; ts = 80 * k
            x0 = W / 2 - (3 * 88) / 2
            for j, ch in enumerate(nm):
                x = x0 + j * 88
                d.rounded_rectangle([x, y, x + ts, y + ts], radius=12, fill=SKY)
                if k > 0.5: d.text((x + 40, y + 40), ch, font=F(AN, 56), fill=NAVY, anchor="mm")
    elif n == 7:
        tf = TW(7, "fundada")
        txt(d, (W / 2, 470), "FUNDADA EM" if t >= tf - 0.05 else "ELA FOI", F(AN, 116), WHITE)
        tm = TW(7, "mil")
        if t >= tm - 0.05:
            yr = int(1500 + 252 * eo((t - tm) / 1.2))
            txt(d, (W / 2, 650), str(yr), F(AN, 220), YEL, stroke=12)
        th = TW(7, "hoje")
        if t >= th - 0.05:
            txt(d, (W / 2, 880), "HOJE:", F(AN, 90), WHITE)
            td = TW(7, "dezesseis")
            if t >= td - 0.05:
                c = POP * eo((t - td) / 0.9)
                txt(d, (W / 2, 1040), fmt(c), F(AN, 180), SKY, stroke=10)
                txt(d, (W / 2, 1190), "MORADORES", F(AN, 90), WHITE)
                d.text((W / 2, 1300), "Censo 2022 do IBGE", font=F(PB, 38), fill=SKY, anchor="mm")
    else:
        b = 1 + 0.06 * math.sin(lt * 8)
        txt(d, (W / 2, 470), "E O NOME DA", F(AN, 120), WHITE)
        txt(d, (W / 2, 600), "SUA CIDADE?", F(AN, 120), YEL)
        tg = TW(8, "grande")
        if t >= tg - 0.05:
            k = eob((t - tg + 0.05) / 0.3)
            for j in range(8):
                x = 100 + j * 64
                d.rounded_rectangle([x, 820, x + 56 * k, 820 + 56 * k], radius=8, fill=YEL)
            d.text((350, 930), "GRANDE", font=F(AN, 60), fill=YEL, anchor="mm")
        tp = TW(8, "pequeno?", "pequeno")
        if t >= tp - 0.05:
            k = eob((t - tp + 0.05) / 0.3)
            for j in range(3):
                x = 760 + j * 64
                d.rounded_rectangle([x, 820, x + 56 * k, 820 + 56 * k], radius=8, fill=SKY)
            d.text((850, 930), "PEQUENO", font=F(AN, 60), fill=SKY, anchor="mm")
        tc = TW(8, "comenta")
        if t >= tc - 0.05:
            pill(d, W / 2, 1180, "COMENTA AÍ", F(AN, int(100 * b)), YEL, NAVY, padx=60, pady=30)
            ay = 1300 + 18 * math.sin(lt * 9)
            d.polygon([(W / 2 - 50, ay), (W / 2 + 50, ay), (W / 2, ay + 60)], fill=YEL)
    if zoom > 1.002:
        zw, zh = int(W * zoom), int(H * zoom)
        im = im.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    if shake != (0, 0):
        im2 = Image.new("RGB", (W, H), NAVY); im2.paste(im, shake); im = im2
    return im

if __name__ == "__main__":
    OUT = "/home/claude/v7/build"
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]): random.seed(int(tt * 30)); frame(tt).save(f"{OUT}/still_{tt:05.2f}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/silent.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            random.seed(i); p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
