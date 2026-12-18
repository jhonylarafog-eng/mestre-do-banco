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
    d.text((W / 2, 352), "Fonte: IBGE · PPM 2025 e Censo 2022", font=F(PB, 30), fill=SKY, anchor="mm")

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

# dados (IBGE: PPM 2025 tabela 3939; Censo 2022 tabela 4709; área malhas v3)
BOIS = 2730818; MORA = 65418; AREA = 84213
SFX = (-52.2527, -7.2334)
def first_of(n, keys):
    for i, w in enumerate(LINES[n]["words"]):
        if w[0].lower().strip(",.?") in keys: return i
    return 0
def TW(n, *keys): return WT(n, first_of(n, keys))

def cow(d, cx, cy, s, body=WHITE, spot=DARK):
    # vaquinha estilizada de lado (s = largura do corpo)
    w, h = s, s * 0.55
    for lx in (-0.38, -0.2, 0.2, 0.36):
        d.rounded_rectangle([cx + lx * w - s * 0.05, cy + h * 0.3, cx + lx * w + s * 0.05, cy + h * 0.95], radius=s * 0.03, fill=body)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h * 0.45, fill=body)
    d.ellipse([cx - w * 0.15, cy - h * 0.35, cx + w * 0.1, cy + h * 0.05], fill=spot)
    d.ellipse([cx - w * 0.42, cy - h * 0.05, cx - w * 0.25, cy + h * 0.3], fill=spot)
    hx, hy = cx + w * 0.52, cy - h * 0.35
    d.ellipse([hx - s * 0.17, hy - s * 0.15, hx + s * 0.17, hy + s * 0.2], fill=body)
    d.ellipse([hx - s * 0.12, hy + s * 0.05, hx + s * 0.2, hy + s * 0.26], fill=(245, 170, 180))
    d.polygon([(hx - s * 0.12, hy - s * 0.1), (hx - s * 0.2, hy - s * 0.28), (hx - s * 0.05, hy - s * 0.14)], fill=YEL)
    d.polygon([(hx + s * 0.08, hy - s * 0.12), (hx + s * 0.14, hy - s * 0.3), (hx + s * 0.16, hy - s * 0.1)], fill=YEL)
    d.ellipse([hx - s * 0.02, hy - s * 0.06, hx + s * 0.05, hy + s * 0.01], fill=DARK)
    d.line([(cx - w / 2, cy - h * 0.1), (cx - w * 0.62, cy + h * 0.25)], fill=body, width=max(2, int(s * 0.04)))
def person(d, cx, cy, s, col):
    d.ellipse([cx - s * 0.22, cy - s * 0.62, cx + s * 0.22, cy - s * 0.18], fill=col)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.12, cx + s * 0.32, cy + s * 0.6], radius=s * 0.22, fill=col)

random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(-3, 3), random.uniform(5, 11), random.choice([YEL, WHITE, SKY, RED]), random.uniform(0, 6.28)) for _ in range(120)]
def scene_of(t):
    k = 0
    for i, L in enumerate(LINES):
        if t >= L["start"] - 0.02: k = i
    return k

def herd(d, t0, t, n, x0, y0, cols, dx, dy, s, rate=0.06):
    for i in range(n):
        ti = t0 + i * rate
        if t < ti: break
        k = eob((t - ti) / 0.25); r, c = divmod(i, cols)
        cow(d, x0 + c * dx + (dx / 2 if r % 2 else 0), y0 + r * dy - 6 * math.sin(t * 6 + i), s * max(0.05, k))

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    n = scene_of(t); lt = t - S(n); shake = (0, 0); zoom = 1.0 + 0.05 * math.exp(-lt * 6)
    header(d)
    if n == 0:
        txt(d, (W / 2, 470), "QUAL CIDADE TEM", F(AN, 124), WHITE)
        tb = TW(0, "boi")
        if t >= tb - 0.05:
            k = eob((t - tb + 0.05) / 0.35)
            pill(d, W / 2, 615, "MAIS BOI DO QUE TODAS?", F(AN, max(10, int(86 * k))), RED, WHITE, padx=44, pady=22)
        for i, (x, y) in enumerate([(230, 860), (540, 820), (850, 860), (385, 1060), (695, 1060)]):
            cow(d, x, y + 10 * math.sin(t * 5 + i), 190)
        q = 1 + 0.08 * math.sin(t * 14)
        txt(d, (W / 2, 1230), "?", F(AN, int(200 * q)), YEL, stroke=12)
        caption(d, t, 0)
    elif n == 1:
        txt(d, (W / 2, 470), "LÁ SÃO MAIS DE", F(AN, 110), WHITE)
        tc = TW(1, "dois")
        c = BOIS * eo((t - tc) / 1.6) if t >= tc else 0
        if t >= tc - 0.05: txt(d, (W / 2, 640), fmt(c), F(AN, 190), YEL, stroke=12)
        tb = TW(1, "bois")
        if t >= tb - 0.05: txt(d, (W / 2, 790), "BOIS", F(AN, 120), WHITE)
        herd(d, S(1) + 0.2, t, 24, 150, 960, 6, 160, 125, 105, 0.09)
    elif n == 2:
        txt(d, (W / 2, 470), "E SÓ", F(AN, 110), WHITE)
        tc = TW(2, "sessenta")
        c = MORA * eo((t - tc) / 0.9) if t >= tc else 0
        if t >= tc - 0.05: txt(d, (W / 2, 640), fmt(c), F(AN, 190), SKY, stroke=12)
        tm = TW(2, "moradores")
        if t >= tm - 0.05: txt(d, (W / 2, 790), "MORADORES", F(AN, 120), WHITE)
        for i in range(5):
            ti = S(2) + 0.2 + i * 0.12
            if t >= ti: person(d, 260 + i * 140, 1060, 150 * eob((t - ti) / 0.3), SKY)
    elif n == 3:
        tq = TW(3, "quarenta")
        txt(d, (W / 2, 470), "MAIS DE", F(AN, 100), WHITE)
        if t >= tq - 0.05:
            k = eob((t - tq + 0.05) / 0.35)
            txt(d, (W / 2, 620), "40 BOIS", F(AN, max(10, int(190 * k))), YEL, stroke=12)
        tp = TW(3, "pessoa")
        if t >= TW(3, "para") - 0.05: txt(d, (W / 2, 770), "PARA CADA PESSOA", F(AN, 92), WHITE)
        if t >= tp - 0.1:
            person(d, W / 2, 960 - 8 * abs(math.sin(t * 6)), 170 * eob((t - tp + 0.1) / 0.3), SKY)
        herd(d, S(3) + 0.15, t, 40, 120, 1120, 8, 115, 85, 72, 0.045)
    elif n == 4:
        tpa = TW(4, "pará")
        fills = {"15": YEL} if t >= tpa - 0.05 else {}
        put_map(im, W / 2, 860, 560, fills)
        txt(d, (W / 2, 450), "ELA FICA NO PARÁ" if t >= tpa - 0.05 else "ELA FICA NO...", F(AN, 104), WHITE)
        if t >= tpa - 0.05:
            px, py = proj(*SFX, W / 2, 860, 560)
            pin(d, px, py - 50 - abs(math.sin((t - tpa) * 5)) * 18, 30, RED)
        tt_ = TW(4, "território")
        if t >= tt_ - 0.05:
            k = eob((t - tt_ + 0.05) / 0.35)
            txt(d, (W / 2, 1230), fmt(AREA) + " km²", F(AN, max(10, int(110 * k))), YEL, stroke=10)
        th = TW(4, "holanda.", "holanda")
        if t >= TW(4, "países") - 0.05:
            pill(d, W / 2, 1370, "MAIOR QUE A HOLANDA" if t >= th - 0.05 else "MAIOR QUE PAÍSES INTEIROS", F(AN, 64), RED, WHITE)
    elif n == 5:
        ws5 = LINES[5]["words"]; te = S(5) + ws5[-1][1]
        T6 = S(6); prog = clamp((t - S(5)) / (T6 - S(5)))
        txt(d, (W / 2, 470), "O NOME DESSA", F(AN, 120), WHITE)
        txt(d, (W / 2, 600), "CIDADE", F(AN, 120), YEL)
        a = (prog ** 2) * 30; sx, sy = random.uniform(-a, a), random.uniform(-a, a)
        sc = 1 + 0.25 * prog ** 2; bw, bh = 300 * sc, 190 * sc; cy = 930
        d.rounded_rectangle([W / 2 - bw + sx, cy - bh + sy, W / 2 + bw + sx, cy + bh + sy], radius=40, fill=BLUE, outline=YEL, width=10)
        q = 1 + (0.05 + 0.15 * prog) * math.sin(t * (10 + 30 * prog))
        txt(d, (W / 2 + sx, cy + sy), "?", F(AN, int(290 * sc * q)), WHITE, stroke=0)
        if t >= te - 0.05:
            kk = eob((t - te + 0.05) / 0.3)
            txt(d, (W / 2, 1300), "É...", F(AN, max(10, int(130 * kk))), WHITE, stroke=10)
    elif n == 6:
        if lt < 0.25:
            im.paste((255, 255, 255), [0, 0, W, H]); d = ImageDraw.Draw(im); header(d)
        put_map(im, W / 2, 1050, 520, {"15": YEL})
        px, py = proj(*SFX, W / 2, 1050, 520)
        pin(d, px, py - 50 - abs(math.sin(lt * 5)) * 18, 32, RED)
        for (cx, cy, vx, sz, col, ph) in CONF:
            y = cy + lt * 520; x = cx + vx * lt * 60 + 30 * math.sin(lt * 4 + ph)
            if 380 < y < 1500: d.rectangle([x, y, x + sz, y + sz * 1.6], fill=col)
        k = eob(lt / 0.4)
        if k > 0.05:
            txt(d, (W / 2, 510), "SÃO FÉLIX", F(AN, int(170 * k)), YEL, stroke=12)
            txt(d, (W / 2, 680), "DO XINGU", F(AN, int(170 * k)), YEL, stroke=12)
        if lt > 0.3: pill(d, W / 2, 1390, "PARÁ", F(AN, 64), BLUE, WHITE)
        if lt < 0.45: shake = (random.randint(-16, 16), random.randint(-16, 16))
    elif n == 7:
        tz = TW(7, "dez")
        txt(d, (W / 2, 450), "HÁ MAIS DE 10 ANOS" if t >= tz - 0.05 else "HÁ MAIS DE", F(AN, 108), WHITE)
        tm = TW(7, "maior")
        if t >= tm - 0.05:
            k = eob((t - tm + 0.05) / 0.35)
            pill(d, W / 2, 590, "O MAIOR REBANHO DO BRASIL", F(AN, max(10, int(70 * k))), RED, WHITE, padx=40, pady=20)
            rows = [("1º", "São Félix do Xingu (PA)", 2730818, YEL), ("2º", "Corumbá (MS)", 2154749, SKY), ("3º", "Porto Velho (RO)", 1678295, SKY)]
            for i, (p, nm, v, col) in enumerate(rows):
                ti = tm + 0.3 + i * 0.35
                if t < ti: break
                y = 760 + i * 190; g = eo((t - ti) / 0.6); bwid = 600 * v / 2730818 * g
                d.text((110, y), p, font=F(AN, 80), fill=col, anchor="lm")
                d.text((220, y - 40), nm, font=F(PB, 40), fill=WHITE, anchor="lm")
                d.rounded_rectangle([220, y + 5, 220 + bwid, y + 55], radius=20, fill=col)
                d.text((230 + bwid, y + 30), f"{v / 1e6:.2f} mi".replace(".", ","), font=F(AN, 44), fill=WHITE, anchor="lm")
        ts = TW(7, "segundo")
        if t >= ts - 0.05:
            d.text((W / 2, 1380), "bois por município · IBGE, PPM 2025", font=F(PB, 38), fill=SKY, anchor="mm")
    else:
        b = 1 + 0.06 * math.sin(lt * 8)
        txt(d, (W / 2, 470), "E NA SUA CIDADE?", F(AN, 124), WHITE)
        tg = TW(8, "gente"); tb = TW(8, "boi?", "boi")
        if t >= tg - 0.05:
            person(d, 330, 820, 230 * eob((t - tg + 0.05) / 0.3), SKY)
            d.text((330, 1000), "MAIS GENTE", font=F(AN, 62), fill=SKY, anchor="mm")
        if t >= TW(8, "ou") - 0.05: txt(d, (W / 2, 800), "OU", F(AN, 90), WHITE)
        if t >= tb - 0.05:
            cow(d, 800, 800, 240 * eob((t - tb + 0.05) / 0.3))
            d.text((800, 1000), "MAIS BOI", font=F(AN, 62), fill=YEL, anchor="mm")
        tc = TW(8, "comenta")
        if t >= tc - 0.05:
            pill(d, W / 2, 1200, "COMENTA AÍ", F(AN, int(100 * b)), YEL, NAVY, padx=60, pady=30)
            ay = 1320 + 18 * math.sin(lt * 9)
            d.polygon([(W / 2 - 50, ay), (W / 2 + 50, ay), (W / 2, ay + 60)], fill=YEL)
    if zoom > 1.002:
        zw, zh = int(W * zoom), int(H * zoom)
        im = im.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    if shake != (0, 0):
        im2 = Image.new("RGB", (W, H), NAVY); im2.paste(im, shake); im = im2
    return im

if __name__ == "__main__":
    OUT = "/home/claude/v5/build"
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]): random.seed(int(tt * 30)); frame(tt).save(f"{OUT}/still_{tt:05.2f}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/silent.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            random.seed(i); p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
