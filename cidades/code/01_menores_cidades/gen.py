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

RANKS = [  # n, pos, city, uf, pop, name_word_idx, num_word_idx
    (2, 5, "NOVA CASTILHO", "SÃO PAULO", 1062),
    (3, 4, "ARAGUAINHA", "MATO GROSSO", 1010),
    (4, 3, "ANHANGUERA", "GOIÁS", 924),
    (5, 2, "BORÁ", "SÃO PAULO", 907),
]
def word_idx(n, key):
    for i, w in enumerate(LINES[n]["words"]):
        if key.lower() in w[0].lower(): return i
    return 0

random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(-3, 3), random.uniform(5, 11), random.choice([YEL, WHITE, SKY, RED]), random.uniform(0, 6.28)) for _ in range(120)]

def scene_of(t):
    k = 0
    for i, L in enumerate(LINES):
        if t >= L["start"] - 0.02: k = i
    return k

def board(d, upto):  # small accumulated ranking list
    done = [r for r in RANKS if r[1] > upto]
    if not done: return
    y = 1210
    for r in sorted(done, key=lambda r: r[1]):
        s = f"{r[1]}º  {r[2].title()} ({r[3].title()})  ·  {fmt(r[4])}"
        d.text((W / 2, y), s, font=F(PB, 34), fill=(170, 200, 235), anchor="mm"); y += 50

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    n = scene_of(t); lt = t - S(n); shake = (0, 0); zoom = 1.0 + 0.05 * math.exp(-lt * 6)
    header(d)
    if n == 0:
        txt(d, (W / 2, 560), "A MENOR CIDADE", F(AN, 150), WHITE)
        txt(d, (W / 2, 720), "DO BRASIL TEM SÓ", F(AN, 110), WHITE)
        t833 = WT(0, word_idx(0, "833"))
        if t >= t833:
            k = eob((t - t833) / 0.35); f = F(AN, max(10, int(330 * k)))
            txt(d, (W / 2, 950), "833", f, YEL, stroke=12)
            if t - t833 < 0.4: shake = (random.randint(-14, 14), random.randint(-14, 14))
            if t >= WT(0, len(LINES[0]["words"]) - 1) - 0.05:
                txt(d, (W / 2, 1150), "MORADORES", F(AN, 110), WHITE)
        else:
            q = 1 + 0.08 * math.sin(t * 14)
            txt(d, (W / 2, 950), "???", F(AN, int(260 * q)), SKY, stroke=12)
        caption(d, t, 0)
    elif n == 1:
        r = 1 + 0.1 * math.sin(lt * 10)
        txt(d, (W / 2, 640), "VOCÊ SABE", F(AN, 150), WHITE)
        txt(d, (W / 2, 800), "QUAL É?", F(AN, 170), YEL)
        tb = WT(1, word_idx(1, "Bora"))
        if t >= tb:
            k = eob((t - tb) / 0.3); f = F(AN, max(10, int(200 * k)))
            ww = d.textlength("TOP 5", font=f)
            d.rounded_rectangle([W / 2 - ww / 2 - 50, 1080 - 130 * k, W / 2 + ww / 2 + 50, 1080 + 130 * k], radius=40, fill=RED)
            d.text((W / 2, 1080), "TOP 5", font=f, fill=WHITE, anchor="mm")
        caption(d, t, 1)
    elif 2 <= n <= 5:
        _, pos, city, uf, pop = RANKS[n - 2]
        sl = eo(lt / 0.35); dx = int((1 - sl) * W)
        # rank badge
        k = eob(lt / 0.4); f = F(AN, max(10, int(240 * k)))
        d.ellipse([W / 2 - 150 + dx, 430, W / 2 + 150 + dx, 730], fill=YEL)
        d.text((W / 2 + dx, 585), f"{pos}º", font=f, fill=NAVY, anchor="mm")
        tn = WT(n, word_idx(n, city.split()[0].title()[:4]))
        if t >= tn - 0.05:
            kk = eob((t - tn + 0.05) / 0.3)
            fc = fit(d, city, AN, int(150 * kk) if kk > 0.05 else 10, 980)
            txt(d, (W / 2 + dx, 830), city, fc, WHITE, stroke=10)
            pill(d, W / 2 + dx, 960, uf, F(AN, 58), BLUE, WHITE)
        idxn = [i for i, w in enumerate(LINES[n]["words"]) if any(c.isdigit() for c in w[0]) or w[0].lower() in ("mil",)]
        tnum = WT(n, idxn[0]) if idxn else tn + 1.2
        if t >= tnum:
            c = pop * eo((t - tnum) / 0.6)
            txt(d, (W / 2, 1090), fmt(c) + " moradores", F(AN, 84), YEL, stroke=8)
        board(d, pos)
    elif n == 6:
        txt(d, (W / 2, 520), "E A MENOR CIDADE", F(AN, 120), WHITE)
        txt(d, (W / 2, 650), "DO BRASIL É...", F(AN, 120), YEL)
        a = clamp(lt / 2.6) * 18
        sx, sy = random.uniform(-a, a), random.uniform(-a, a)
        d.rounded_rectangle([190 + sx, 780 + sy, 890 + sx, 1130 + sy], radius=40, fill=BLUE, outline=YEL, width=10)
        txt(d, (W / 2 + sx, 955 + sy), "?", F(AN, 280), WHITE, stroke=0)
        board(d, 1)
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
            txt(d, (W / 2, 830), "SERRA DA", F(AN, int(150 * kk)), WHITE, stroke=10)
            txt(d, (W / 2, 990), "SAUDADE", F(AN, int(170 * kk)), YEL, stroke=10)
        tm = WT(7, word_idx(7, "Minas"))
        if t >= tm - 0.05: pill(d, W / 2, 1140, "MINAS GERAIS", F(AN, 62), BLUE, WHITE)
        idxn = [i for i, w in enumerate(LINES[7]["words"]) if any(c.isdigit() for c in w[0])]
        tnum = WT(7, idxn[0])
        if t >= tnum:
            txt(d, (W / 2, 1290), fmt(833 * eo((t - tnum) / 0.6)) + " moradores", F(AN, 96), YEL, stroke=9)
        if lt < 0.45: shake = (random.randint(-16, 16), random.randint(-16, 16))
    elif n == 8:
        RR = 430; R = RR * eo(lt / 0.6); cx, cy = W / 2, 870
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=BLUE, outline=SKY, width=6)
        if lt > 0.4:
            txt(d, (cx, cy - 140), "SÃO PAULO (SP)", F(AN, 76), WHITE)
            txt(d, (cx, cy - 40), "11.451.999", F(AN, 104), WHITE)
        r = max(3, RR / math.sqrt(11451999 / 833))  # mesma escala de área
        if lt > 0.7:
            dy = cy + 110
            d.ellipse([cx - r, dy - r, cx + r, dy + r], fill=YEL)
            d.line([(cx, dy + 12), (cx, dy + 90)], fill=YEL, width=5)
            d.text((cx, dy + 130), "Serra da Saudade: 833", font=F(PB, 36), fill=YEL, anchor="mm")
        t13 = WT(8, word_idx(8, "13"))
        if t >= t13 - 0.05:
            k = eob((t - t13 + 0.05) / 0.35)
            txt(d, (W / 2, 1400), "+13 MIL VEZES MAIS GENTE", fit(d, "+13 MIL VEZES MAIS GENTE", AN, max(10, int(110 * k)), 1000), YEL, stroke=10)
            if t - t13 < 0.35: shake = (random.randint(-10, 10), random.randint(-10, 10))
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
