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
    d.text((W / 2, 352), "Fonte: IBGE · Censo 2022", font=F(PB, 30), fill=SKY, anchor="mm")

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


RANKS = [  # n, pos, city, uf, pop
    (2, 5, "DUQUE DE CAXIAS", "RIO DE JANEIRO", 808161),
    (3, 4, "SÃO BERNARDO DO CAMPO", "SÃO PAULO", 810729),
    (4, 3, "SÃO GONÇALO", "RIO DE JANEIRO", 896744),
    (5, 2, "CAMPINAS", "SÃO PAULO", 1139047),
]
GUA = 1291771
CAPS15 = [("São Luís",1037775),("Maceió",957916),("Campo Grande",898100),("Teresina",866300),("João Pessoa",833932),
          ("Natal",751300),("Cuiabá",650877),("Aracaju",602757),("Florianópolis",537211)]
def word_idx(n, key):
    for i, w in enumerate(LINES[n]["words"]):
        if key.lower() in w[0].lower(): return i
    return 0
def first_of(n, keys):
    for i, w in enumerate(LINES[n]["words"]):
        if w[0].lower().strip(",.") in keys: return i
    return 0

random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(-3, 3), random.uniform(5, 11), random.choice([YEL, WHITE, SKY, RED]), random.uniform(0, 6.28)) for _ in range(120)]

def scene_of(t):
    k = 0
    for i, L in enumerate(LINES):
        if t >= L["start"] - 0.02: k = i
    return k

def board(d, upto):
    done = [r for r in RANKS if r[1] > upto]
    if not done: return
    y = 1210
    for r in sorted(done, key=lambda r: r[1]):
        s = f"{r[1]}º  {r[2].title().replace(' Do ',' do ').replace(' De ',' de ')}  ·  {fmt(r[4])}"
        d.text((W / 2, y), s, font=fit(d, s, PB, 34, 1000), fill=(170, 200, 235), anchor="mm"); y += 50

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    n = scene_of(t); lt = t - S(n); shake = (0, 0); zoom = 1.0 + 0.05 * math.exp(-lt * 6)
    header(d)
    if n == 0:
        txt(d, (W / 2, 540), "QUAL É A MAIOR", F(AN, 130), WHITE)
        txt(d, (W / 2, 680), "CIDADE DO BRASIL", F(AN, 120), WHITE)
        tn = WT(0, word_idx(0, "não"))
        if t >= tn - 0.05:
            k = eob((t - tn + 0.05) / 0.35)
            pill(d, W / 2, 830, "QUE NÃO É CAPITAL?", F(AN, max(10, int(92 * k))), RED, WHITE, padx=50, pady=26)
        q = 1 + 0.08 * math.sin(t * 14)
        txt(d, (W / 2, 1100), "???", F(AN, int(240 * q)), YEL, stroke=12)
        caption(d, t, 0)
    elif n == 1:
        txt(d, (W / 2, 700), "VAMOS VER O", F(AN, 150), WHITE)
        tb = WT(1, word_idx(1, "top"))
        if t >= tb - 0.05:
            k = eob((t - tb + 0.05) / 0.3); f = F(AN, max(10, int(200 * k)))
            ww = d.textlength("TOP 5", font=f)
            d.rounded_rectangle([W / 2 - ww / 2 - 50, 950 - 130 * k, W / 2 + ww / 2 + 50, 950 + 130 * k], radius=40, fill=RED)
            d.text((W / 2, 950), "TOP 5", font=f, fill=WHITE, anchor="mm")
        d.text((W / 2, 1180), "maiores cidades que não são capitais", font=F(PB, 40), fill=SKY, anchor="mm")
    elif 2 <= n <= 5:
        _, pos, city, uf, pop = RANKS[n - 2]
        sl = eo(lt / 0.35); dx = int((1 - sl) * W)
        k = eob(lt / 0.4); f = F(AN, max(10, int(240 * k)))
        d.ellipse([W / 2 - 150 + dx, 430, W / 2 + 150 + dx, 730], fill=YEL)
        d.text((W / 2 + dx, 585), f"{pos}º", font=f, fill=NAVY, anchor="mm")
        ci = first_of(n, ("duque", "são", "campinas"))
        tn = WT(n, ci)
        if t >= tn - 0.05:
            kk = eob((t - tn + 0.05) / 0.3)
            fc = fit(d, city, AN, int(140 * kk) if kk > 0.05 else 10, 1000)
            txt(d, (W / 2 + dx, 830), city, fc, WHITE, stroke=10)
            pill(d, W / 2 + dx, 960, uf, F(AN, 58), BLUE, WHITE)
        ni = first_of(n, ("com", "quase", "mais"))
        tnum = WT(n, ni)
        if t >= tnum:
            c = pop * eo((t - tnum) / 0.7)
            txt(d, (W / 2, 1090), fmt(c) + " moradores", F(AN, 84), YEL, stroke=8)
        board(d, pos)
    elif n == 6:
        ws6 = LINES[6]["words"]; te = S(6) + ws6[-1][1]; tnao = WT(6, word_idx(6, "não"))
        T7 = S(7); prog = clamp((t - S(6)) / (T7 - S(6)))
        txt(d, (W / 2, 500), "E A MAIOR CIDADE", F(AN, 120), WHITE)
        if t >= tnao - 0.05:
            txt(d, (W / 2, 630), "QUE NÃO É CAPITAL", fit(d, "QUE NÃO É CAPITAL", AN, 110, 1000), YEL)
        if t >= te - 0.05:
            kk = eob((t - te + 0.05) / 0.3)
            txt(d, (W / 2, 1220), "É...", F(AN, max(10, int(130 * kk))), WHITE, stroke=10)
        a = (prog ** 2) * 30
        sx, sy = random.uniform(-a, a), random.uniform(-a, a)
        sc = 1 + 0.18 * prog ** 2
        bw, bh = 350 * sc, 175 * sc; cy = 935
        d.rounded_rectangle([W / 2 - bw + sx, cy - bh + sy, W / 2 + bw + sx, cy + bh + sy], radius=40, fill=BLUE, outline=YEL, width=10)
        q = 1 + (0.05 + 0.15 * prog) * math.sin(t * (10 + 30 * prog))
        txt(d, (W / 2 + sx, cy + sy), "?", F(AN, int(280 * sc * q)), WHITE, stroke=0)
        if t < te - 0.06: board(d, 1)
    elif n == 7:
        if lt < 0.25:
            im.paste((255, 255, 255), [0, 0, W, H]); d = ImageDraw.Draw(im); header(d)
        for (cx, cy, vx, sz, col, ph) in CONF:
            y = cy + lt * 520; x = cx + vx * lt * 60 + 30 * math.sin(lt * 4 + ph)
            if 380 < y < 1500: d.rectangle([x, y, x + sz, y + sz * 1.6], fill=col)
        k = eob(lt / 0.4)
        d.ellipse([W / 2 - 150, 420, W / 2 + 150, 720], fill=YEL)
        d.text((W / 2, 575), "1º", font=F(AN, max(10, int(240 * k))), fill=NAVY, anchor="mm")
        kk = eob((lt - 0.1) / 0.4)
        if kk > 0.05:
            txt(d, (W / 2, 900), "GUARULHOS", F(AN, int(190 * kk)), YEL, stroke=12)
        tm = WT(7, word_idx(7, "Paulo"))
        if t >= tm - 0.25: pill(d, W / 2, 1070, "SÃO PAULO", F(AN, 62), BLUE, WHITE)
        tnum = WT(7, first_of(7, ("quase",)))
        if t >= tnum:
            txt(d, (W / 2, 1230), fmt(GUA * eo((t - tnum) / 0.8)) + " moradores", F(AN, 92), WHITE, stroke=9)
        if lt < 0.45: shake = (random.randint(-16, 16), random.randint(-16, 16))
    elif n == 8:
        txt(d, (W / 2, 470), "GUARULHOS TEM MAIS GENTE", fit(d, "GUARULHOS TEM MAIS GENTE", AN, 96, 1000), WHITE)
        t15 = WT(8, word_idx(8, "quinze"))
        names = ["São Luís","Maceió","Campo Grande","Teresina","João Pessoa","Natal","Cuiabá","Aracaju","Florianópolis","Porto Velho","Macapá","Rio Branco","Boa Vista","Vitória","Palmas"]
        cnt = int(clamp((t - S(8) - 0.2) / 2.2) * 15 + 0.999) if t > S(8) + 0.2 else 0
        if t >= t15 - 0.05:
            k = eob((t - t15 + 0.05) / 0.35)
            txt(d, (W / 2, 640), "QUE 15 CAPITAIS", F(AN, max(10, int(120 * k))), YEL, stroke=10)
        cols = 3; y0 = 790
        for i, nm in enumerate(names[:cnt]):
            r, c = divmod(i, cols); cx = 200 + c * 340; cy = y0 + r * 120
            f = fit(d, nm, PB, 36, 300)
            tw = d.textlength(nm, font=f)
            d.rounded_rectangle([cx - tw / 2 - 20, cy - 34, cx + tw / 2 + 20, cy + 34], radius=30, fill=(22, 52, 104), outline=SKY, width=3)
            d.text((cx, cy), nm, font=f, fill=WHITE, anchor="mm")
    else:
        b = 1 + 0.06 * math.sin(lt * 8)
        pin(d, W / 2, 520 - 20 * abs(math.sin(lt * 5)), 70, YEL)
        txt(d, (W / 2, 760), "E A SUA CIDADE?", F(AN, 130), WHITE)
        txt(d, (W / 2, 900), "QUANTOS MORADORES TEM?", F(AN, 76), SKY, stroke=6)
        tc = WT(9, word_idx(9, "Comenta"))
        if t >= tc - 0.05:
            pill(d, W / 2, 1090, "COMENTA AÍ", F(AN, int(100 * b)), YEL, NAVY, padx=60, pady=30)
            ay = 1230 + 18 * math.sin(lt * 9)
            d.polygon([(W / 2 - 50, ay), (W / 2 + 50, ay), (W / 2, ay + 60)], fill=YEL)
    if zoom > 1.002:
        zw, zh = int(W * zoom), int(H * zoom)
        im = im.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    if shake != (0, 0):
        im2 = Image.new("RGB", (W, H), NAVY); im2.paste(im, shake); im = im2
    return im

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"still_{tt:05.2f}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "silent.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            random.seed(i); p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
