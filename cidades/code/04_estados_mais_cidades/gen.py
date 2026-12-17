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
    d.text((W / 2, 352), "Fonte: IBGE · municípios do Censo 2022", font=F(PB, 30), fill=SKY, anchor="mm")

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

RANKS = [(2, 5, "PARANÁ", "PR", 399), (3, 4, "BAHIA", "BA", 417), (4, 3, "RIO GRANDE DO SUL", "RS", 497), (5, 2, "SÃO PAULO", "SP", 645)]
NAMES = {"PR": "Paraná", "BA": "Bahia", "RS": "Rio Grande do Sul", "SP": "São Paulo"}
MCX, MCY, MS = W / 2, 1010, 560
random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(-3, 3), random.uniform(5, 11), random.choice([YEL, WHITE, SKY, RED]), random.uniform(0, 6.28)) for _ in range(120)]
ORDER = sorted(COUNT, key=lambda u: -COUNT[u])

def scene_of(t):
    k = 0
    for i, L in enumerate(LINES):
        if t >= L["start"] - 0.02: k = i
    return k

def board(d, upto):
    done = sorted([r for r in RANKS if r[1] > upto], key=lambda r: r[1])
    y = 1450
    for r in done:
        s = f"{r[1]}º  {NAMES[r[3]]}  ·  {r[4]} municípios"
        d.text((W / 2, y), s, font=F(PB, 34), fill=(170, 200, 235), anchor="mm"); y += 48

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    n = scene_of(t); lt = t - S(n); shake = (0, 0); zoom = 1.0 + 0.05 * math.exp(-lt * 6)
    header(d)
    if n == 0:
        txt(d, (W / 2, 480), "QUAL É O ESTADO", F(AN, 128), WHITE)
        tm = WT(0, first_of(0, ("mais",)))
        if t >= tm - 0.05:
            k = eob((t - tm + 0.05) / 0.35)
            pill(d, W / 2, 625, "COM MAIS CIDADES?", F(AN, max(10, int(96 * k))), RED, WHITE, padx=50, pady=24)
        hop = ORDER[int(t * 9) % 27]
        put_map(im, MCX, MCY + 30, 520, {hop: YEL})
        q = 1 + 0.08 * math.sin(t * 14)
        txt(d, (W / 2, MCY + 30), "?", F(AN, int(260 * q)), WHITE, stroke=14)
        caption(d, t, 0)
    elif n == 1:
        txt(d, (W / 2, 470), "O BRASIL TEM", F(AN, 120), WHITE)
        tc = WT(1, first_of(1, ("cinco",)))
        c = 5570 * eo((t - tc) / 1.6) if t >= tc else 0
        txt(d, (W / 2, 640), fmt(c), F(AN, 230), YEL, stroke=12)
        txt(d, (W / 2, 800), "MUNICÍPIOS", F(AN, 100), WHITE)
        lit = int(clamp((t - tc) / 2.0) * 27 + 0.999) if t >= tc else 0
        tb = WT(1, first_of(1, ("top",)))
        if t < tb - 0.05: put_map(im, MCX, 1150, 420, {u: SKY for u in ORDER[:lit]})
        if t >= tb - 0.05:
            k = eob((t - tb + 0.05) / 0.3); f = F(AN, max(10, int(170 * k)))
            ww = d.textlength("TOP 5", font=f)
            d.rounded_rectangle([W / 2 - ww / 2 - 50, 1150 - 110 * k, W / 2 + ww / 2 + 50, 1150 + 110 * k], radius=40, fill=RED)
            d.text((W / 2, 1150), "TOP 5", font=f, fill=WHITE, anchor="mm")
            d.text((W / 2, 1330), "estados com mais cidades", font=F(PB, 42), fill=SKY, anchor="mm")
    elif 2 <= n <= 5:
        _, pos, name, uf, cnt = RANKS[n - 2]
        sl = eo(lt / 0.35); dx = int((1 - sl) * W)
        k = eob(lt / 0.4)
        d.ellipse([W / 2 - 95 + dx, 395, W / 2 + 95 + dx, 585], fill=YEL)
        d.text((W / 2 + dx, 492), f"{pos}º", font=F(AN, max(10, int(150 * k))), fill=NAVY, anchor="mm")
        ci = first_of(n, ("paraná", "bahia", "rio", "são"))
        tn = WT(n, ci)
        fills = {r[3]: BLUE for r in RANKS if r[1] > pos}
        if t >= tn - 0.05:
            kk = eob((t - tn + 0.05) / 0.3)
            txt(d, (W / 2 + dx, 680), name, fit(d, name, AN, int(120 * kk) if kk > 0.05 else 10, 1000), WHITE, stroke=10)
            fills[uf] = YEL
        put_map(im, MCX + dx, MCY, MS, fills)
        if t >= tn - 0.05:
            px, py = ufxy(uf, MCX + dx, MCY, MS)
            b = abs(math.sin((t - tn) * 5)) * 22
            pin(d, px, py - 70 - b, 32, RED)
        ni = first_of(n, ("com",)); tnum = WT(n, ni)
        if t >= tnum:
            c = cnt * eo((t - tnum) / 0.7)
            txt(d, (W / 2, 1340), f"{int(c)} MUNICÍPIOS", F(AN, 96), YEL, stroke=9)
        board(d, pos)
    elif n == 6:
        ws6 = LINES[6]["words"]; te = S(6) + ws6[-1][1]
        T7 = S(7); prog = clamp((t - S(6)) / (T7 - S(6)))
        txt(d, (W / 2, 450), "E O ESTADO COM", F(AN, 112), WHITE)
        tm = WT(6, first_of(6, ("mais",)))
        if t >= tm - 0.05:
            txt(d, (W / 2, 575), "MAIS CIDADES DO BRASIL", fit(d, "MAIS CIDADES DO BRASIL", AN, 104, 1000), YEL)
        rate = 4 + 18 * prog
        hop = ORDER[int((t - S(6)) * rate * 3) % 27]
        put_map(im, MCX, MCY + 20, MS, {hop: (80, 120, 180)})
        a = (prog ** 2) * 30
        sx, sy = random.uniform(-a, a), random.uniform(-a, a)
        sc = 1 + 0.25 * prog ** 2
        bw, bh = 200 * sc, 170 * sc; cy = MCY + 20
        d.rounded_rectangle([W / 2 - bw + sx, cy - bh + sy, W / 2 + bw + sx, cy + bh + sy], radius=40, fill=BLUE, outline=YEL, width=10)
        q = 1 + (0.05 + 0.15 * prog) * math.sin(t * (10 + 30 * prog))
        txt(d, (W / 2 + sx, cy + sy), "?", F(AN, int(270 * sc * q)), WHITE, stroke=0)
        if t >= te - 0.05:
            kk = eob((t - te + 0.05) / 0.3)
            txt(d, (W / 2, 1400), "É...", F(AN, max(10, int(130 * kk))), WHITE, stroke=10)
    elif n == 7:
        if lt < 0.25:
            im.paste((255, 255, 255), [0, 0, W, H]); d = ImageDraw.Draw(im); header(d)
        put_map(im, MCX, MCY + 40, MS, {"MG": YEL, "SP": BLUE, "RS": BLUE, "BA": BLUE, "PR": BLUE})
        for (cx, cy, vx, sz, col, ph) in CONF:
            y = cy + lt * 520; x = cx + vx * lt * 60 + 30 * math.sin(lt * 4 + ph)
            if 380 < y < 1560: d.rectangle([x, y, x + sz, y + sz * 1.6], fill=col)
        k = eob(lt / 0.4)
        d.ellipse([W / 2 - 95, 395, W / 2 + 95, 585], fill=YEL)
        d.text((W / 2, 492), "1º", font=F(AN, max(10, int(150 * k))), fill=NAVY, anchor="mm")
        kk = eob((lt - 0.05) / 0.4)
        if kk > 0.05: txt(d, (W / 2, 700), "MINAS GERAIS", F(AN, int(150 * kk)), YEL, stroke=12)
        px, py = ufxy("MG", MCX, MCY + 40, MS)
        pin(d, px, py - 70 - abs(math.sin(lt * 5)) * 22, 34, RED)
        tnum = WT(7, first_of(7, ("com",)))
        if t >= tnum:
            txt(d, (W / 2, 1390), f"{int(853 * eo((t - tnum) / 1.0))} MUNICÍPIOS", F(AN, 110), WHITE, stroke=10)
        if lt < 0.45: shake = (random.randint(-16, 16), random.randint(-16, 16))
    elif n == 8:
        txt(d, (W / 2, 450), "SÓ MINAS GERAIS TEM", fit(d, "SÓ MINAS GERAIS TEM", AN, 104, 1000), WHITE)
        tdb = WT(8, first_of(8, ("dobro",)))
        if t >= tdb - 0.05:
            k = eob((t - tdb + 0.05) / 0.35)
            pill(d, W / 2, 580, "QUASE O DOBRO", F(AN, max(10, int(90 * k))), RED, WHITE, padx=46, pady=22)
        tn = WT(8, first_of(8, ("norte.", "norte")))
        tr = WT(8, first_of(8, ("toda",)))
        fills = {"MG": YEL}
        lit = int(clamp((t - tr) / 0.8) * 7 + 0.999) if t >= tr else 0
        for u in NORTE[:lit]: fills[u] = SKY
        put_map(im, 330, 930, 470, fills)
        # barras
        bx = 640; base = 1180; maxh = 470
        hm = maxh * eo((t - S(8) - 0.1) / 0.7)
        d.rectangle([bx, base - hm, bx + 150, base], fill=YEL)
        d.text((bx + 75, base - hm - 40), "853", font=F(AN, 64), fill=YEL, anchor="mm")
        d.text((bx + 75, base + 45), "MINAS", font=F(AN, 44), fill=WHITE, anchor="mm")
        if t >= tr - 0.05:
            hn = maxh * 450 / 853 * eo((t - tr) / 0.9)
            d.rectangle([bx + 200, base - hn, bx + 350, base], fill=SKY)
            d.text((bx + 275, base - hn - 40), str(int(450 * eo((t - tr) / 0.9))), font=F(AN, 64), fill=SKY, anchor="mm")
            d.text((bx + 275, base + 45), "REGIÃO", font=F(AN, 44), fill=WHITE, anchor="mm")
            d.text((bx + 275, base + 95), "NORTE", font=F(AN, 44), fill=WHITE, anchor="mm")
        if t >= tn - 0.1:
            d.text((W / 2, 1360), "os 7 estados do Norte, somados", font=F(PB, 40), fill=SKY, anchor="mm")
    elif n == 9:
        txt(d, (W / 2, 450), "NA OUTRA PONTA", F(AN, 120), WHITE)
        trr = WT(9, first_of(9, ("roraima",))); tdf = WT(9, first_of(9, ("distrito",)))
        fills = {}
        if t >= trr - 0.05: fills["RR"] = RED
        if t >= tdf - 0.05: fills["DF"] = RED
        put_map(im, MCX, MCY, MS, fills)
        if t >= trr - 0.05:
            k = eob((t - trr + 0.05) / 0.35)
            px, py = ufxy("RR", MCX, MCY, MS)
            d.line([(px, py), (px + 230, py - 60)], fill=WHITE, width=5)
            pill(d, px + 330, py - 60, "RORAIMA: 15", F(AN, max(10, int(58 * k))), RED, WHITE, padx=26, pady=16)
        if t >= tdf - 0.05:
            k = eob((t - tdf + 0.05) / 0.35)
            px, py = ufxy("DF", MCX, MCY, MS)
            r = 26 + 6 * math.sin((t - tdf) * 8)
            d.ellipse([px - r, py - r, px + r, py + r], outline=YEL, width=6)
            d.line([(px + r, py + r * 0.6), (px + 120, py + 200)], fill=WHITE, width=5)
            pill(d, px + 120, py + 250, "DISTRITO FEDERAL: 1", F(AN, max(10, int(56 * k))), RED, WHITE, padx=26, pady=16)
        tu = WT(9, first_of(9, ("um.", "um")))
        if t >= tu - 0.05:
            d.text((W / 2, 1400), "só Brasília", font=F(PB, 44), fill=SKY, anchor="mm")
    else:
        b = 1 + 0.06 * math.sin(lt * 8)
        lit = int(clamp(lt / 2.0) * 27 + 0.999)
        put_map(im, MCX, 1020, 470, {u: (YEL if i % 2 == 0 else SKY) for i, u in enumerate(ORDER[:lit])})
        txt(d, (W / 2, 480), "E O SEU ESTADO?", F(AN, 130), WHITE)
        txt(d, (W / 2, 620), "QUANTAS CIDADES TEM?", F(AN, 84), SKY, stroke=7)
        tc = WT(10, first_of(10, ("comenta",)))
        if t >= tc - 0.05:
            pill(d, W / 2, 1360, "COMENTA AÍ", F(AN, int(100 * b)), YEL, NAVY, padx=60, pady=30)
            ay = 1480 + 18 * math.sin(lt * 9)
            d.polygon([(W / 2 - 50, ay), (W / 2 + 50, ay), (W / 2, ay + 60)], fill=YEL)
    if zoom > 1.002:
        zw, zh = int(W * zoom), int(H * zoom)
        im = im.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    if shake != (0, 0):
        im2 = Image.new("RGB", (W, H), NAVY); im2.paste(im, shake); im = im2
    return im

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]): random.seed(int(tt * 30)); frame(tt).save(f"/home/claude/v4/build/still_{tt:05.2f}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/home/claude/v4/build/silent.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            random.seed(i); p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
