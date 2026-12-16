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
    d.text((W / 2, 352), "Fonte: UFRGS e IBGE", font=F(PB, 30), fill=SKY, anchor="mm")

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



import json as _j
RS=_j.load(open('/home/claude/v3/data/rs.json'))
CG=(-54.7195,-27.9337)
def proj(lon,lat,box=(140,520,940,1300)):
    x0,y0,x1,y1=box; lo0,lo1,la0,la1=-57.7,-49.6,-33.8,-27.0
    sx=(x1-x0)/(lo1-lo0); sy=(y1-y0)/(la1-la0); s=min(sx,sy)
    cx=(x0+x1)/2; cy=(y0+y1)/2; mlo=(lo0+lo1)/2; mla=(la0+la1)/2
    return cx+(lon-mlo)*s, cy-(lat-mla)*s
RSP=[proj(a,b) for a,b in RS]
def word_idx(n, key):
    for i, w in enumerate(LINES[n]["words"]):
        if key.lower() == w[0].lower().strip(",.?"): return i
    for i, w in enumerate(LINES[n]["words"]):
        if key.lower() in w[0].lower(): return i
    return 0
def TW(n,key): return WT(n, word_idx(n,key))
def scene_of(t):
    k = 0
    for i, L in enumerate(LINES):
        if t >= L["start"] - 0.02: k = i
    return k
random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-600, 0), random.uniform(-3, 3), random.uniform(5, 11), random.choice([YEL, WHITE, SKY, RED]), random.uniform(0, 6.28)) for _ in range(120)]

def baby(d, cx, cy, s, col, bob=0.0):
    cy = cy + bob
    d.ellipse([cx - s*0.42, cy - s*0.95, cx + s*0.42, cy - s*0.11], fill=col)            # cabeça
    d.rounded_rectangle([cx - s*0.5, cy - s*0.05, cx + s*0.5, cy + s*0.85], radius=int(s*0.3), fill=col)  # corpinho
    d.ellipse([cx - s*0.2, cy - s*0.62, cx - s*0.08, cy - s*0.5], fill=NAVY)
    d.ellipse([cx + s*0.08, cy - s*0.62, cx + s*0.2, cy - s*0.5], fill=NAVY)
    d.arc([cx - s*0.18, cy - s*0.52, cx + s*0.18, cy - s*0.3], 20, 160, fill=NAVY, width=max(2, int(s*0.05)))
def twins(d, cx, cy, s, col, t=0, ph=0):
    baby(d, cx - s*0.55, cy, s, col, 6*math.sin(t*5+ph)); baby(d, cx + s*0.55, cy, s, col, 6*math.sin(t*5+ph+1.5))

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    n = scene_of(t); lt = t - S(n); shake = (0, 0); zoom = 1.0 + 0.04 * math.exp(-lt * 6)
    header(d)
    if n == 0:
        txt(d, (W/2, 520), "UMA CIDADE ONDE", F(AN, 120), WHITE)
        tg = TW(0, "nascem")
        if t >= tg - 0.05:
            k = eob((t - tg + 0.05)/0.35)
            txt(d, (W/2, 660), "NASCEM GÊMEOS", F(AN, max(10, int(130*k))), YEL, stroke=10)
        tt0 = TW(0, "tempo")
        if t >= tt0 - 0.05:
            txt(d, (W/2, 790), "O TEMPO TODO?", F(AN, 110), WHITE)
        if True:
            k = eob(t/0.4)
            twins(d, W/2 - 230, 1080, 95*k, SKY, t); twins(d, W/2 + 230, 1080, 95*k, YEL, t, 2)
        caption(d, t, 0)
    elif n == 1:
        txt(d, (W/2, 470), "NO BRASIL", F(AN, 120), WHITE)
        tm = TW(1, "um")
        for i in range(100):
            r, c = divmod(i, 10); x = 255 + c*63; y = 580 + r*63
            k = clamp((lt - i*0.008)/0.2)
            col = YEL if (i == 55 and t >= tm - 0.05) else (40, 72, 128)
            rr = 22*eo(k)
            if rr > 1: d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=col)
        if t >= tm - 0.05:
            k = eob((t - tm + 0.05)/0.35)
            pill(d, W/2, 1290, "MENOS DE 1 EM CADA 100", F(AN, max(10, int(70*k))), BLUE, WHITE)
    elif n == 2:
        txt(d, (W/2, 470), "NESSA CIDADE", F(AN, 120), WHITE)
        tm = TW(2, "um"); 
        for i in range(10):
            x = 140 + (i % 5)*200; y = 760 + (i // 5)*300
            k = eob(clamp((lt - i*0.06)/0.35))
            hl = (i == 2 and t >= tm - 0.05)
            if hl: twins(d, x, y, 60*k, YEL, t)
            else: baby(d, x, y, 80*k, (70, 110, 170))
        if t >= tm - 0.05:
            k = eob((t - tm + 0.05)/0.35)
            pill(d, W/2, 1330, "1 EM CADA 10", F(AN, max(10, int(90*k))), RED, WHITE, padx=50, pady=26)
    elif n == 3:
        k = eob(lt/0.4)
        v = 10*eo(clamp(lt/0.7))
        txt(d, (W/2, 800), f"{max(1,round(v))}x", F(AN, max(10, int(380*k))), YEL, stroke=14)
        tm = TW(3, "mais")
        if t >= tm - 0.05:
            txt(d, (W/2, 1080), "MAIS QUE A MÉDIA", F(AN, 100), WHITE)
            txt(d, (W/2, 1190), "DO PAÍS", F(AN, 100), WHITE)
        if lt < 0.35: shake = (random.randint(-10, 10), random.randint(-10, 10))
    elif n == 4:
        prog = eo(clamp(lt/1.2)); npts = max(2, int(len(RSP)*prog))
        if prog >= 1: d.polygon(RSP, fill=(28, 70, 135))
        d.line(RSP[:npts], fill=SKY, width=6, joint="curve")
        txt(d, (W/2, 460), "RIO GRANDE DO SUL", F(AN, 90), WHITE)
        tn = TW(4, "noroeste"); px, py = proj(*CG)
        if t >= tn - 0.05:
            k = eob((t - tn + 0.05)/0.35)
            r = 26*k + 6*math.sin(t*8)*k
            d.ellipse([px-r-16, py-r-16, px+r+16, py+r+16], outline=YEL, width=5)
            pin(d, px, py - 60*k, 34*k, YEL)
        ta = TW(4, "Argentina")
        if t >= ta - 0.05:
            k = eob((t - ta + 0.05)/0.35)
            pill(d, 230, 600, "ARGENTINA", F(AN, max(10, int(56*k))), RED, WHITE)
            d.line([(230, 640), (px-20, py-30)], fill=RED, width=5)
        txt(d, (W/2, 1400), "NOROESTE DO RS", F(AN, 70), SKY, stroke=6)
    elif n == 5:
        ws5 = LINES[5]["words"]; te = S(5) + ws5[-1][1]
        T6 = S(6); prog = clamp((t - S(5)) / (T6 - S(5)))
        txt(d, (W/2, 500), "E O NOME", F(AN, 130), WHITE)
        txt(d, (W/2, 640), "DESSA CIDADE", F(AN, 120), YEL)
        if t >= te - 0.05:
            kk = eob((t - te + 0.05)/0.3)
            txt(d, (W/2, 1220), "É...", F(AN, max(10, int(130*kk))), WHITE, stroke=10)
        a = (prog**2)*30; sx, sy = random.uniform(-a, a), random.uniform(-a, a)
        sc = 1 + 0.18*prog**2; bw, bh = 350*sc, 175*sc; cy = 935
        d.rounded_rectangle([W/2-bw+sx, cy-bh+sy, W/2+bw+sx, cy+bh+sy], radius=40, fill=BLUE, outline=YEL, width=10)
        q = 1 + (0.05 + 0.15*prog)*math.sin(t*(10 + 30*prog))
        txt(d, (W/2+sx, cy+sy), "?", F(AN, int(280*sc*q)), WHITE, stroke=0)
    elif n == 6:
        if lt < 0.25:
            im.paste((255, 255, 255), [0, 0, W, H]); d = ImageDraw.Draw(im); header(d)
        for (cx, cy, vx, sz, col, ph) in CONF:
            y = cy + lt*520; x = cx + vx*lt*60 + 30*math.sin(lt*4 + ph)
            if 380 < y < 1500: d.rectangle([x, y, x+sz, y+sz*1.6], fill=col)
        kk = eob((lt - 0.05)/0.4)
        if kk > 0.05:
            txt(d, (W/2, 620), "CÂNDIDO", F(AN, int(190*kk)), YEL, stroke=12)
            txt(d, (W/2, 800), "GODÓI", F(AN, int(210*kk)), YEL, stroke=12)
            pill(d, W/2, 950, "RIO GRANDE DO SUL", F(AN, 56), BLUE, WHITE)
        tt_ = TW(6, "Terra")
        if t >= tt_ - 0.05:
            k = eob((t - tt_ + 0.05)/0.35)
            pill(d, W/2, 1110, "TERRA DOS GÊMEOS", F(AN, max(10, int(84*k))), RED, WHITE, padx=50, pady=26)
            twins(d, W/2, 1330, 70*k, SKY, t)
        if lt < 0.45: shake = (random.randint(-16, 16), random.randint(-16, 16))
    elif n == 7:
        txt(d, (W/2, 480), "CÂNDIDO GODÓI (RS)", F(AN, 90), YEL)
        ts = TW(7, "seis")
        if t >= ts - 0.05:
            v = 6294*eo(clamp((t - ts + 0.05)/0.8))
            txt(d, (W/2, 640), fmt(v), F(AN, 170), WHITE, stroke=12)
            txt(d, (W/2, 770), "moradores (Censo 2022)", F(PB, 44), SKY, stroke=0)
        tf = TW(7, "festa")
        if t >= tf - 0.05:
            k = eob((t - tf + 0.05)/0.35)
            pill(d, W/2, 950, "FESTA DOS GÊMEOS", F(AN, max(10, int(84*k))), RED, WHITE, padx=50, pady=26)
            for j, cx in enumerate((260, 540, 820)):
                twins(d, cx, 1200, 55*k, (SKY, YEL, WHITE)[j], t, j)
            for (cx, cy, vx, sz, col, ph) in CONF[:60]:
                y = 1000 + ((cy + (t - tf)*300) % 500); x = cx
                d.rectangle([x, y, x+sz, y+sz*1.6], fill=col)
    elif n == 8:
        tu = TW(8, "UFRGS"); tg = TW(8, "genética"); tp = TW(8, "Poucas"); tger = TW(8, "geração")
        if t < tp - 0.05:
            txt(d, (W/2, 520), "SEGUNDO PESQUISADORES", fit(d, "SEGUNDO PESQUISADORES", AN, 100, 1000), WHITE)
            if t >= tu - 0.05:
                k = eob((t - tu + 0.05)/0.35)
                pill(d, W/2, 680, "DA UFRGS", F(AN, max(10, int(90*k))), BLUE, WHITE, padx=50, pady=26)
            if t >= tg - 0.05:
                k = eob((t - tg + 0.05)/0.35)
                txt(d, (W/2, 930), "A EXPLICAÇÃO É", F(AN, 90), SKY)
                txt(d, (W/2, 1080), "GENÉTICA", F(AN, max(10, int(190*k))), YEL, stroke=12)
                # dupla hélice simples
                for i in range(18):
                    y = 1230 + i*0; x0 = 200 + i*40
                    a1 = 40*math.sin(i*0.7 + t*4); a2 = -a1
                    d.ellipse([x0-8, 1270+a1-8, x0+8, 1270+a1+8], fill=SKY); d.ellipse([x0-8, 1270+a2-8, x0+8, 1270+a2+8], fill=YEL)
                    d.line([(x0, 1270+a1), (x0, 1270+a2)], fill=(90, 120, 170), width=3)
        else:
            txt(d, (W/2, 470), "POUCAS FAMÍLIAS", F(AN, 110), WHITE)
            txt(d, (W/2, 590), "DE IMIGRANTES ALEMÃES", fit(d, "DE IMIGRANTES ALEMÃES", AN, 80, 1000), YEL)
            # arvore: 3 fundadores -> 6 -> 12 (gêmeos aparecendo)
            lvl = [(3, 720), (6, 930), (12, 1150)]
            show = clamp((t - tp)/1.2)
            pts = []
            for li, (cnt, y) in enumerate(lvl):
                xs = [W/2 + (j - (cnt-1)/2)*(900/cnt) for j in range(cnt)]
                pts.append([(x, y) for x in xs])
            tl_ = [tp, TW(8, "fundaram"), TW(8, "tendência")]
            for li in range(3):
                if t < tl_[li] - 0.05: continue
                k = eob((t - tl_[li] + 0.05)/0.35)
                for j, (x, y) in enumerate(pts[li]):
                    if li > 0:
                        px_, py_ = pts[li-1][j // 2]
                        d.line([(px_, py_+40), (x, y-40)], fill=(90, 130, 190), width=4)
                    if li == 2 and t >= tger - 0.05 and j % 3 == 0:
                        twins(d, x, y, 34*k, YEL, t, j)
                    else:
                        baby(d, x, y, 44*k if li < 2 else 34*k, SKY if li == 0 else (120, 160, 210))
            if t >= tger - 0.05:
                k = eob((t - tger + 0.05)/0.35)
                pill(d, W/2, 1370, "GERAÇÃO APÓS GERAÇÃO", F(AN, max(10, int(64*k))), RED, WHITE)
    else:
        b = 1 + 0.06*math.sin(lt*8)
        pin(d, W/2, 520 - 20*abs(math.sin(lt*5)), 70, YEL)
        txt(d, (W/2, 760), "E A SUA CIDADE?", F(AN, 130), WHITE)
        txt(d, (W/2, 900), "TEM ALGUMA CURIOSIDADE ASSIM?", fit(d, "TEM ALGUMA CURIOSIDADE ASSIM?", AN, 76, 1000), SKY, stroke=6)
        tc = TW(9, "Comenta")
        if t >= tc - 0.05:
            pill(d, W/2, 1090, "COMENTA AÍ", F(AN, int(100*b)), YEL, NAVY, padx=60, pady=30)
            ay = 1230 + 18*math.sin(lt*9)
            d.polygon([(W/2-50, ay), (W/2+50, ay), (W/2, ay+60)], fill=YEL)
    if zoom > 1.002:
        zw, zh = int(W*zoom), int(H*zoom)
        im = im.resize((zw, zh), Image.BILINEAR).crop(((zw-W)//2, (zh-H)//2, (zw-W)//2 + W, (zh-H)//2 + H))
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
