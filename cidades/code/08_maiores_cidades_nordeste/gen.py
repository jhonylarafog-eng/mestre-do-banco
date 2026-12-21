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
    d.text((W / 2, 352), "Fonte: IBGE · Censos 2010 e 2022", font=F(PB, 30), fill=SKY, anchor="mm")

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

# dados: IBGE Censo 2022, SIDRA 4709 (5.570 municípios, total 203.080.756 conferido); Censo 2010 (Salvador 2.675.656, Fortaleza 2.452.185)
POP = {"FOR": 2428708, "SSA": 2417678, "REC": 1488920, "SLZ": 1037775, "MCZ": 957916}
P2010 = {"SSA": 2675656, "FOR": 2452185}
GAP22 = POP["FOR"] - POP["SSA"]; GAP10 = P2010["SSA"] - P2010["FOR"]
assert GAP22 == 11030 and GAP10 == 223471
LOC = {"MCZ": (-35.74, -9.65), "SLZ": (-44.30, -2.53), "REC": (-34.88, -8.05), "SSA": (-38.50, -12.97), "FOR": (-38.54, -3.72)}
UFC = {"AL": "27", "MA": "21", "PE": "26", "BA": "29", "CE": "23"}
NE_COD = ["21", "22", "23", "24", "25", "26", "27", "28", "29"]
RANKS = [(2, 5, "MACEIÓ", "AL", "MCZ"), (3, 4, "SÃO LUÍS", "MA", "SLZ"), (4, 3, "RECIFE", "PE", "REC"), (5, 2, "SALVADOR", "BA", "SSA")]
NAMES = {"MCZ": "Maceió (AL)", "SLZ": "São Luís (MA)", "REC": "Recife (PE)", "SSA": "Salvador (BA)"}
MAXP = 2700000; HMAX = 560
def first_of(n, keys, after=0):
    for i, w in enumerate(LINES[n]["words"]):
        if i >= after and w[0].lower().strip(",.?") in keys: return i
    return 0
def TW(n, *keys): return WT(n, first_of(n, keys))
def tower(d, cx, base, w, pop, g, col, t, label=None, lab_col=WHITE):
    h = HMAX * pop / MAXP * g
    if h < 2: return
    d.rectangle([cx - w / 2, base - h, cx + w / 2, base], fill=col)
    d.rectangle([cx - w * 0.12, base - h - 26, cx + w * 0.12, base - h], fill=col)
    cols = max(2, int(w // 46)); rows = int(h // 44)
    for r in range(rows):
        for c in range(cols):
            on = (r * 7 + c * 3) % 5 != 0
            x = cx - w / 2 + 14 + c * ((w - 28) / cols); y = base - h + 16 + r * 44
            d.rectangle([x, y, x + (w - 28) / cols - 12, y + 22], fill=(255, 230, 120) if on else (20, 40, 80))
    if label: d.text((cx, base + 40), label, font=F(AN, 48), fill=lab_col, anchor="mm")
def minimap(im, d, cx, cy, size, key, uf):
    put_map(im, cx, cy, size, {UFC[uf]: YEL, **{c: (60, 100, 160) for c in NE_COD if c != UFC[uf]}})
    px, py = proj(*LOC[key], cx, cy, size)
    d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=WHITE, width=3)
random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(-3, 3), random.uniform(5, 11), random.choice([YEL, WHITE, SKY, RED]), random.uniform(0, 6.28)) for _ in range(120)]
def scene_of(t):
    k = 0
    for i, L in enumerate(LINES):
        if t >= L["start"] - 0.02: k = i
    return k
def board(d, upto):
    done = sorted([r for r in RANKS if r[1] > upto], key=lambda r: r[1]); y = 1460
    for r in done:
        d.text((W / 2, y), f"{r[1]}º  {NAMES[r[4]]}  ·  {fmt(POP[r[4]])}", font=F(PB, 34), fill=(170, 200, 235), anchor="mm"); y += 48
BASE = 1290

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    n = scene_of(t); lt = t - S(n); shake = (0, 0); zoom = 1.0 + 0.05 * math.exp(-lt * 6)
    header(d)
    if n == 0:
        txt(d, (W / 2, 470), "QUAL É A MAIOR", F(AN, 124), WHITE)
        tn = TW(0, "cidade")
        if t >= tn - 0.05:
            k = eob((t - tn + 0.05) / 0.35)
            pill(d, W / 2, 615, "CIDADE DO NORDESTE?", F(AN, max(10, int(86 * k))), RED, WHITE, padx=44, pady=22)
        put_map(im, W / 2, 1000, 560, {c: (YEL if (int(t * 8) + i) % 9 == 0 else (60, 100, 160)) for i, c in enumerate(NE_COD)}); d = ImageDraw.Draw(im)
        q = 1 + 0.08 * math.sin(t * 14)
        txt(d, (W / 2 + 160, 900), "?", F(AN, int(230 * q)), YEL, stroke=14)
        caption(d, t, 0)
    elif n == 1:
        ts = TW(1, "salvador")
        txt(d, (W / 2, 470), "MUITA GENTE CHUTA", F(AN, 106), WHITE)
        if t >= ts - 0.05:
            k = eob((t - ts + 0.05) / 0.35)
            txt(d, (W / 2, 610), "SALVADOR", F(AN, max(10, int(130 * k))), SKY, stroke=10)
        tc = TW(1, "censo")
        if t >= tc - 0.05:
            k = eob((t - tc + 0.05) / 0.35)
            pill(d, W / 2, 800, "MAS O CENSO 2022 MUDOU", F(AN, max(10, int(70 * k))), RED, WHITE, padx=40, pady=20)
        tb = TW(1, "top")
        if t >= tb - 0.05:
            k = eob((t - tb + 0.05) / 0.3); f = F(AN, max(10, int(160 * k)))
            ww = d.textlength("TOP 5", font=f)
            d.rounded_rectangle([W / 2 - ww / 2 - 50, 1080 - 110 * k, W / 2 + ww / 2 + 50, 1080 + 110 * k], radius=40, fill=YEL)
            d.text((W / 2, 1080), "TOP 5", font=f, fill=NAVY, anchor="mm")
            d.text((W / 2, 1260), "cidades mais populosas do Nordeste", font=F(PB, 40), fill=SKY, anchor="mm")
    elif 2 <= n <= 5:
        _, pos, name, uf, key = RANKS[n - 2]
        sl = eo(lt / 0.35); dx = int((1 - sl) * W); k = eob(lt / 0.4)
        d.ellipse([200 - 95 + dx, 395, 200 + 95 + dx, 585], fill=YEL)
        d.text((200 + dx, 492), f"{pos}º", font=F(AN, max(10, int(150 * k))), fill=NAVY, anchor="mm")
        tn = WT(n, first_of(n, ("maceió", "são", "recife", "salvador")))
        if t >= tn - 0.05:
            kk = eob((t - tn + 0.05) / 0.3)
            txt(d, (W / 2 + dx, 680), name, F(AN, max(10, int(130 * kk))), WHITE, stroke=10)
            minimap(im, d, 850 + dx, 490, 230, key, uf); d = ImageDraw.Draw(im)
        tnum = TW(n, "com")
        g = eo((t - tnum) / 0.9) if t >= tnum else 0
        tower(d, W / 2 + dx, BASE, 300, POP[key], max(0.02, g), BLUE, t)
        if t >= tnum:
            txt(d, (W / 2, 1370), f"{fmt(POP[key] * g)} HABITANTES", F(AN, 76), YEL, stroke=8)
        board(d, pos)
    elif n == 6:
        te = S(6) + LINES[6]["words"][-1][1]; T7 = S(7); prog = clamp((t - S(6)) / (T7 - S(6)))
        txt(d, (W / 2, 460), "E A MAIOR CIDADE", F(AN, 116), WHITE)
        tm = TW(6, "nordeste")
        if t >= tm - 0.05: txt(d, (W / 2, 590), "DO NORDESTE", F(AN, 116), YEL)
        tower(d, W / 2, BASE, 300, POP["FOR"], 0.3 + 0.7 * prog, (40, 70, 120), t)
        a = (prog ** 2) * 30; sx, sy = random.uniform(-a, a), random.uniform(-a, a)
        sc = 1 + 0.25 * prog ** 2; bw, bh = 200 * sc, 170 * sc; cy = 1000
        d.rounded_rectangle([W / 2 - bw + sx, cy - bh + sy, W / 2 + bw + sx, cy + bh + sy], radius=40, fill=BLUE, outline=YEL, width=10)
        q = 1 + (0.05 + 0.15 * prog) * math.sin(t * (10 + 30 * prog))
        txt(d, (W / 2 + sx, cy + sy), "?", F(AN, int(270 * sc * q)), WHITE, stroke=0)
        if t >= te - 0.05:
            kk = eob((t - te + 0.05) / 0.3)
            txt(d, (W / 2, 1390), "É...", F(AN, max(10, int(130 * kk))), WHITE, stroke=10)
    elif n == 7:
        if lt < 0.25:
            im.paste((255, 255, 255), [0, 0, W, H]); d = ImageDraw.Draw(im); header(d)
        tnum = TW(7, "com")
        g = eo((t - tnum) / 1.0) if t >= tnum else 0
        tower(d, W / 2, BASE, 320, POP["FOR"], 0.15 + 0.85 * eo(lt / 0.6), YEL, t)
        for (cx, cy, vx, sz, col, ph) in CONF:
            y = cy + lt * 520; x = cx + vx * lt * 60 + 30 * math.sin(lt * 4 + ph)
            if 380 < y < 1560: d.rectangle([x, y, x + sz, y + sz * 1.6], fill=col)
        k = eob(lt / 0.4)
        d.ellipse([200 - 95, 395, 200 + 95, 585], fill=YEL)
        d.text((200, 492), "1º", font=F(AN, max(10, int(150 * k))), fill=NAVY, anchor="mm")
        minimap(im, d, 850, 490, 230, "FOR", "CE"); d = ImageDraw.Draw(im)
        kk = eob((lt - 0.03) / 0.4)
        if kk > 0.05: txt(d, (W / 2, 680), "FORTALEZA", F(AN, int(150 * kk)), YEL, stroke=12)
        if t >= tnum:
            txt(d, (W / 2, 1380), f"{fmt(POP['FOR'] * g)} HABITANTES", F(AN, 84), WHITE, stroke=9)
        if lt < 0.45: shake = (random.randint(-16, 16), random.randint(-16, 16))
    elif n == 8:
        txt(d, (W / 2, 470), "A DIFERENÇA É DE SÓ", F(AN, 100), WHITE)
        to = TW(8, "onze")
        if t >= to - 0.05:
            k = eob((t - to + 0.05) / 0.35)
            txt(d, (W / 2, 620), f"{fmt(GAP22)} PESSOAS", F(AN, max(10, int(116 * k))), YEL, stroke=10)
        tower(d, 330, BASE, 260, POP["FOR"], eo(lt / 0.6), YEL, t, "FORTALEZA", YEL)
        tower(d, 750, BASE, 260, POP["SSA"], eo(lt / 0.6), SKY, t, "SALVADOR", SKY)
        d.text((330, BASE + 95), fmt(POP["FOR"]), font=F(PB, 38), fill=WHITE, anchor="mm")
        d.text((750, BASE + 95), fmt(POP["SSA"]), font=F(PB, 38), fill=WHITE, anchor="mm")
    elif n == 9:
        tz = TW(9, "dois")
        txt(d, (W / 2, 470), "EM 2010", F(AN, 130), WHITE)
        sw = clamp((t - TW(9, "salvador")) / 0.6)
        tower(d, 330, BASE, 260, P2010["FOR"], eo(lt / 0.6), (90, 110, 150), t, "FORTALEZA", WHITE)
        tower(d, 750, BASE, 260, P2010["SSA"], eo(lt / 0.6), SKY, t, "SALVADOR", SKY)
        d.text((330, BASE + 95), fmt(P2010["FOR"]), font=F(PB, 38), fill=WHITE, anchor="mm")
        d.text((750, BASE + 95), fmt(P2010["SSA"]), font=F(PB, 38), fill=WHITE, anchor="mm")
        tv = TW(9, "vantagem.", "vantagem")
        if t >= TW(9, "duzentos") - 0.05:
            k = eob((t - TW(9, "duzentos") + 0.05) / 0.35)
            pill(d, W / 2, 610, f"SALVADOR +{fmt(GAP10)}", F(AN, max(10, int(80 * k))), BLUE, WHITE, padx=40, pady=20)
    elif n == 10:
        txt(d, (W / 2, 470), "HOJE, FORTALEZA É A", F(AN, 96), WHITE)
        tq = TW(10, "quarta")
        if t >= tq - 0.05:
            k = eob((t - tq + 0.05) / 0.35)
            txt(d, (W / 2, 630), "4ª MAIOR DO BRASIL", F(AN, max(10, int(110 * k))), YEL, stroke=10)
        rows = [("1º", "São Paulo", "11.451.999"), ("2º", "Rio de Janeiro", "6.211.223"), ("3º", "Brasília", "2.817.381"), ("4º", "Fortaleza", "2.428.708")]
        for i, (p, nm, v) in enumerate(rows):
            ti = S(10) + 0.3 + i * 0.3
            if t < ti: break
            y = 820 + i * 130; hl = i == 3
            d.rounded_rectangle([140, y - 50, 940, y + 50], radius=26, fill=YEL if hl else (30, 60, 110))
            col = NAVY if hl else WHITE
            d.text((190, y), p, font=F(AN, 60), fill=col, anchor="lm")
            d.text((300, y), nm, font=F(AN, 58), fill=col, anchor="lm")
            d.text((900, y), v, font=F(PB, 40), fill=col, anchor="rm")
    else:
        b = 1 + 0.06 * math.sin(lt * 8)
        txt(d, (W / 2, 470), "E VOCÊ, É DE QUAL", F(AN, 110), WHITE)
        txt(d, (W / 2, 600), "CIDADE DO NORDESTE?", F(AN, 100), YEL)
        put_map(im, W / 2, 960, 480, {c: (YEL if i <= int(lt * 6) else (60, 100, 160)) for i, c in enumerate(NE_COD)}); d = ImageDraw.Draw(im)
        tc = TW(11, "comenta")
        if t >= tc - 0.05:
            pill(d, W / 2, 1300, "COMENTA AÍ", F(AN, int(100 * b)), YEL, NAVY, padx=60, pady=30)
            ay = 1420 + 18 * math.sin(lt * 9)
            d.polygon([(W / 2 - 50, ay), (W / 2 + 50, ay), (W / 2, ay + 60)], fill=YEL)
    if zoom > 1.002:
        zw, zh = int(W * zoom), int(H * zoom)
        im = im.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    if shake != (0, 0):
        im2 = Image.new("RGB", (W, H), NAVY); im2.paste(im, shake); im = im2
    return im

if __name__ == "__main__":
    OUT = "/home/claude/v8/build"
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]): random.seed(int(tt * 30)); frame(tt).save(f"{OUT}/still_{tt:05.2f}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/silent.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            random.seed(i); p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
