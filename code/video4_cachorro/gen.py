import math, random, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from timeline import *

W, H, S = 1080, 1920, 1.5
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
_fc = {}
def font(sz):
    sz = max(4, int(sz))
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]

SKIN = (242, 185, 138); BLK = (20, 16, 24)
def clamp(x, a=0, b=1): return max(a, min(b, x))
def pop(lt, t0, dur=0.28):
    if lt < t0: return 0.0
    u = clamp((lt - t0) / dur)
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def rell(cx, cy, rx, ry, ang=0, n=22):
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        out.append((cx + rx * math.cos(t) * ca - ry * math.sin(t) * sa, cy + rx * math.cos(t) * sa + ry * math.sin(t) * ca))
    return out
def rot(pts, ang, ox, oy):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(ox + x * ca - y * sa, oy + x * sa + y * ca) for x, y in pts]

class C:
    def __init__(s, bg):
        s.im = Image.new('RGB', (int(W * S), int(H * S)), bg); s.d = ImageDraw.Draw(s.im)
    def ell(s, x, y, rx, ry=None, fill=None, ol=None, w=0):
        ry = rx if ry is None else ry
        s.d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=fill, outline=ol if w else None, width=max(1, int(w * S)) if w else 0)
    def rect(s, x0, y0, x1, y1, fill=None, ol=None, w=0, r=0):
        s.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill, outline=ol if w else None, width=max(1, int(w * S)) if w else 0)
    def poly(s, pts, fill=None, ol=None, w=0):
        pp = [(x * S, y * S) for x, y in pts]
        s.d.polygon(pp, fill=fill)
        if ol and w: s.d.line(pp + [pp[0]], fill=ol, width=max(1, int(w * S)), joint='curve')
    def line(s, pts, fill, w):
        pp = [(x * S, y * S) for x, y in pts]
        s.d.line(pp, fill=fill, width=max(1, int(w * S)), joint='curve')
        r = w * S / 2
        for x, y in (pp[0], pp[-1]): s.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    def arc(s, x, y, rx, ry, a0, a1, fill, w):
        s.d.arc([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], a0, a1, fill=fill, width=max(1, int(w * S)))
    def bands(s, y0, y1, c0, c1, n=40):
        for i in range(n):
            f = i / (n - 1)
            col = tuple(int(c0[k] + (c1[k] - c0[k]) * f) for k in range(3))
            s.d.rectangle([0, (y0 + (y1 - y0) * i / n) * S, W * S, (y0 + (y1 - y0) * (i + 1) / n) * S + 1], fill=col)
    def text(s, txt, x, y, size, fill=(255, 255, 255), stroke=0, sf=BLK, sc=1.0, rot_=0, sp=1.0):
        if sc <= 0.01: return
        f = font(size * S * sc); sw = int(stroke * S * sc)
        lines = txt.split('\n'); lh = size * S * sc * 1.12 * sp
        wmax = max(s.d.textlength(l, font=f) for l in lines) + 2 * sw + 30
        hh = lh * len(lines) + 2 * sw + 40
        lay = Image.new('RGBA', (int(wmax), int(hh)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for i, l in enumerate(lines):
            col = fill[i] if isinstance(fill, list) else fill
            ld.text((wmax / 2, 20 + sw + lh * (i + 0.5)), l, font=f, fill=col, stroke_width=sw, stroke_fill=sf, anchor='mm')
        if rot_: lay = lay.rotate(rot_, expand=True, resample=Image.BICUBIC)
        s.im.paste(lay, (int(x * S - lay.width / 2), int(y * S - lay.height / 2)), lay)

# ---------------- characters ----------------
def fly(c, x, y, s=1, t=0, dirn=1, vest=False, flap=70, dead=False, glasses=False, angry=False, bandage=False, rub=False):
    fl = math.sin(t * flap) if flap else -0.2
    for ph, off in ((0, 0), (1.7, 8)):
        f2 = math.sin(t * flap + ph) if flap else -0.2 + 0.1 * ph
        c.poly(rell(x - dirn * (4 + off * 0.2) * s, y - 30 * s, 46 * s, 16 * s, dirn * (-1.0 + 0.7 * f2)), fill=(215, 235, 255), ol=(110, 140, 175), w=2)
    legy = y + 20 * s
    for i, lx in enumerate((-14, 4, 22)):
        wig = (math.sin(t * 22 + i) * 7 if rub else 0) * s
        c.line([(x + lx * s * dirn, legy), (x + (lx + 8) * s * dirn + wig, legy + 22 * s)], BLK, 4 * s)
    c.ell(x, y, 38 * s, 26 * s, fill=(34, 34, 42), ol=BLK, w=3 * s)
    c.ell(x - dirn * 14 * s, y - 4 * s, 12 * s, 9 * s, fill=(60, 60, 72))
    if vest:
        c.poly([(x - 18 * s, y - 24 * s), (x + 14 * s, y - 25 * s), (x + 16 * s, y + 25 * s), (x - 20 * s, y + 24 * s)], fill=(255, 140, 0), ol=BLK, w=2 * s)
        c.rect(x - 19 * s, y - 9 * s, x + 15 * s, y - 3 * s, fill=(255, 240, 80))
        c.rect(x - 19 * s, y + 6 * s, x + 15 * s, y + 12 * s, fill=(255, 240, 80))
    hx = x + dirn * 42 * s; hy = y - 5 * s
    c.ell(hx, hy, 23 * s, fill=(34, 34, 42), ol=BLK, w=3 * s)
    ex = hx + dirn * 6 * s; ey = hy - 6 * s
    if dead:
        c.ell(ex, ey, 14 * s, fill=(255, 255, 255), ol=BLK, w=2 * s)
        c.line([(ex - 8 * s, ey - 8 * s), (ex + 8 * s, ey + 8 * s)], BLK, 3 * s); c.line([(ex + 8 * s, ey - 8 * s), (ex - 8 * s, ey + 8 * s)], BLK, 3 * s)
    else:
        c.ell(ex, ey, 15 * s, fill=(210, 35, 45), ol=BLK, w=2 * s)
        c.ell(ex + dirn * 3 * s, ey - 4 * s, 5 * s, fill=(255, 255, 255))
    if glasses:
        c.rect(ex - 17 * s, ey - 11 * s, ex + 17 * s, ey + 8 * s, fill=BLK, r=4 * s)
    if angry:
        c.line([(ex - dirn * 6 * s - 14 * s, ey - 20 * s - dirn * 8 * s * 0), (ex + 16 * s, ey - 12 * s)] if dirn > 0 else [(ex + 14 * s, ey - 20 * s), (ex - 16 * s, ey - 12 * s)], BLK, 4 * s)
    if bandage:
        c.rect(hx - 20 * s, hy - 27 * s, hx + 20 * s, hy - 15 * s, fill=(255, 255, 255), ol=BLK, w=2 * s, r=3 * s)
        c.line([(hx - 6 * s, hy - 27 * s), (hx - 6 * s, hy - 15 * s)], (230, 50, 60), 3 * s)

def person(c, cx, cy, k=1, shirt=(70, 110, 200), mouth='flat', look=(0, 0), brow=0, closed=False, tie=False, sweat=-1,
           vein=0, hands=None, pj=False, blink=0, bags=False, body=True, tilt=0, hair=(60, 38, 28), stars=0, t=0):
    K = lambda v: v * k
    if body:
        c.rect(cx - K(40), cy + K(100), cx + K(40), cy + K(190), fill=SKIN, ol=BLK, w=K(6))
        c.rect(cx - K(190), cy + K(150), cx + K(190), cy + K(650), fill=shirt, ol=BLK, w=K(7), r=K(80))
        if pj:
            for i in range(6):
                yy = cy + K(200 + i * 70)
                c.line([(cx - K(170), yy), (cx + K(170), yy)], (255, 255, 255), K(14))
        if tie:
            c.poly([(cx - K(40), cy + K(150)), (cx + K(40), cy + K(150)), (cx, cy + K(215))], fill=(255, 255, 255), ol=BLK, w=K(4))
            c.poly([(cx - K(22), cy + K(190)), (cx + K(22), cy + K(190)), (cx + K(34), cy + K(330)), (cx, cy + K(380)), (cx - K(34), cy + K(330))], fill=(210, 40, 50), ol=BLK, w=K(5))
        hs = hands or [(cx - 230 * k, cy + 480 * k), (cx + 230 * k, cy + 480 * k)]
        for sgn, hnd in ((-1, hs[0]), (1, hs[1])):
            sh = (cx + sgn * K(170), cy + K(210))
            c.line([sh, hnd], BLK, K(78)); c.line([sh, hnd], shirt, K(62))
            c.ell(hnd[0], hnd[1], K(42), fill=SKIN, ol=BLK, w=K(6))
    for sgn in (-1, 1):
        c.ell(cx + sgn * K(135), cy + K(10), K(28), fill=SKIN, ol=BLK, w=K(6))
    c.ell(cx, cy, K(135), fill=SKIN, ol=BLK, w=K(8))
    c.d.chord([(cx - K(146)) * S, (cy - K(146)) * S, (cx + K(146)) * S, (cy + K(146)) * S], 196, 344, fill=hair)
    c.arc(cx, cy, K(146), K(146), 196, 344, BLK, K(7))
    for sgn in (-1, 1):
        ex = cx + sgn * K(52); ey = cy + K(8)
        if closed:
            c.arc(ex, ey - K(6), K(30), K(22), 20, 160, BLK, K(8))
        else:
            c.ell(ex, ey, K(33), K(38), fill=(255, 255, 255), ol=BLK, w=K(5))
            lx = clamp(look[0], -1, 1) * K(15); ly = clamp(look[1], -1, 1) * K(18)
            c.ell(ex + lx, ey + ly, K(14), fill=BLK)
            c.ell(ex + lx + K(4), ey + ly - K(5), K(4), fill=(255, 255, 255))
            bl = blink if sgn == 1 else 0
            if bl > 0:
                c.rect(ex - K(34), ey - K(40), ex + K(34), ey - K(40) + K(80) * bl, fill=SKIN)
                c.line([(ex - K(33), ey - K(40) + K(80) * bl), (ex + K(33), ey - K(40) + K(80) * bl)], BLK, K(5))
        if bags:
            c.arc(ex, ey + K(40), K(34), K(14), 10, 170, (150, 90, 130), K(7))
        by = cy - K(52)
        inner = (cx + sgn * K(52) - sgn * K(30), by + brow * K(16)); outer = (cx + sgn * K(52) + sgn * K(38), by - brow * K(10))
        c.line([inner, outer], hair, K(13))
    c.ell(cx, cy + K(48), K(15), K(11), fill=(222, 156, 112))
    my = cy + K(92)
    if mouth == 'flat': c.line([(cx - K(34), my), (cx + K(34), my)], BLK, K(8))
    elif mouth == 'smile': c.arc(cx, my - K(22), K(40), K(30), 15, 165, BLK, K(8))
    elif mouth == 'forced':
        c.rect(cx - K(48), my - K(10), cx + K(48), my + K(22), fill=(255, 255, 255), ol=BLK, w=K(5), r=K(8))
        for i in range(-2, 3): c.line([(cx + i * K(19), my - K(10)), (cx + i * K(19), my + K(22))], BLK, K(3))
    elif mouth == 'grit':
        c.rect(cx - K(50), my - K(16), cx + K(50), my + K(20), fill=(255, 255, 255), ol=BLK, w=K(6), r=K(8))
        for i in range(-2, 3): c.line([(cx + i * K(20), my - K(16)), (cx + i * K(20), my + K(20))], BLK, K(3))
        c.line([(cx - K(48), my + K(2)), (cx + K(48), my + K(2))], BLK, K(3))
    elif mouth == 'o': c.ell(cx, my + K(4), K(22), K(28), fill=BLK)
    elif mouth == 'scream':
        c.ell(cx, my + K(14), K(52), K(66), fill=BLK, ol=BLK, w=K(5))
        c.ell(cx, my + K(52), K(34), K(22), fill=(220, 70, 90))
    elif mouth == 'frown': c.arc(cx, my + K(26), K(40), K(28), 200, 340, BLK, K(8))
    elif mouth == 'wob':
        pts = [(cx - K(40) + i * K(10), my + math.sin(t * 20 + i) * K(5)) for i in range(9)]
        c.line(pts, BLK, K(8))
    if sweat >= 0:
        sx = cx + K(118); sy = cy - K(70) + sweat * K(150)
        c.poly([(sx, sy - K(34)), (sx + K(18), sy), (sx - K(18), sy)], fill=(110, 190, 255), ol=BLK, w=K(3))
        c.ell(sx, sy + K(2), K(18), fill=(110, 190, 255), ol=BLK, w=K(3))
    if vein > 0:
        vx = cx - K(85); vy = cy - K(95); v = K(26) * vein
        for a in (0, math.pi / 2):
            for sg in (-1, 1):
                p0 = (vx + sg * v * 0.35 * math.cos(a) + v * 0.35 * math.sin(a) * 0, vy)
        c.line([(vx - v, vy - v * 0.35), (vx + v, vy - v * 0.35)], (225, 30, 40), K(7)); c.line([(vx - v, vy + v * 0.35), (vx + v, vy + v * 0.35)], (225, 30, 40), K(7))
        c.line([(vx - v * 0.35, vy - v), (vx - v * 0.35, vy + v)], (225, 30, 40), K(7)); c.line([(vx + v * 0.35, vy - v), (vx + v * 0.35, vy + v)], (225, 30, 40), K(7))
    for i in range(stars):
        a = t * 5 + i * 2 * math.pi / max(1, stars)
        sx = cx + math.cos(a) * K(150); sy = cy - K(150) + math.sin(a) * K(30)
        c.poly([(sx + math.cos(j * math.pi / 5 - math.pi / 2) * (K(26) if j % 2 == 0 else K(11)), sy + math.sin(j * math.pi / 5 - math.pi / 2) * (K(26) if j % 2 == 0 else K(11))) for j in range(10)], fill=(255, 225, 40), ol=BLK, w=K(3))

def bighand(c, x, y, ang, sc=1.0):
    loc = []
    palm = [(px * sc, py * sc) for px, py in rell(0, 0, 105, 125, 0)]
    c.poly(rot(palm, ang, x, y), fill=SKIN, ol=BLK, w=7)
    for i, fx in enumerate((-78, -26, 26, 78)):
        fy = -150 - (10 if i in (1, 2) else 0)
        f = [(px * sc, py * sc) for px, py in rell(fx, fy, 27, 72, 0)]
        c.poly(rot(f, ang, x, y), fill=SKIN, ol=BLK, w=7)
    th = [(px * sc, py * sc) for px, py in rell(-125, 0, 26, 62, -0.9)]
    c.poly(rot(th, ang, x, y), fill=SKIN, ol=BLK, w=7)
    c.poly(rot(palm, ang, x, y), fill=SKIN)

def clock(c, txt, lt):
    c.rect(360, 200, 720, 310, fill=(14, 14, 20), ol=(255, 255, 255), w=6, r=22)
    col = (255, 70, 70) if int(lt * 2) % 2 == 0 else (255, 120, 90)
    c.text(txt, 540, 257, 92, fill=col)

def caption(c, name, lt, y=1390):
    ws = caption_words(name)
    if not ws: return
    chunks = []; cur = []
    for w in ws:
        cur.append(w)
        if len(cur) >= 3 or w[0].rstrip().endswith(('.', '!', '?', ',', '...')):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for i, ch in enumerate(chunks):
        t0 = ch[0][1] - 0.03
        t1 = chunks[i + 1][0][1] - 0.03 if i + 1 < len(chunks) else ch[-1][2] + 0.35
        if t0 <= lt < t1:
            size = 122
            words = [w[0].upper().rstrip('.,').replace('...', '') for w in ch]
            f = font(size * S)
            widths = [c.d.textlength(w, font=f) / S for w in words]
            gap = 26
            tot = sum(widths) + gap * (len(words) - 1)
            if tot > 800: size = 122 * 800 / tot; widths = [w_ * 800 / tot for w_ in widths]; gap = gap * 800 / tot; tot = 800
            x = 540 - tot / 2
            for j, w in enumerate(words):
                active = ch[j][1] - 0.02 <= lt < ch[j][2] + 0.02 or (j == len(words) - 1 and lt >= ch[j][1])
                if j + 1 < len(words) and lt >= ch[j + 1][1] - 0.02: active = False
                sc = 1.0 + (0.16 * clamp(1 - (lt - ch[j][1]) / 0.15) if lt >= ch[j][1] else 0)
                col = (255, 214, 0) if active else (255, 255, 255)
                c.text(w, x + widths[j] / 2, y, size, fill=col, stroke=11, sc=sc if active else 1.0)
                x += widths[j] + gap

def speech(c, txt, x, y, w, h, tail, size=96, lt=0, t0=0):
    sc = pop(lt, t0, 0.22)
    if sc <= 0: return
    x0, y0, x1, y1 = x - w / 2 * sc, y - h / 2 * sc, x + w / 2 * sc, y + h / 2 * sc
    c.poly([(x0 + (x1 - x0) * 0.2, y1 - 8), (x0 + (x1 - x0) * 0.42, y1 - 8), tail], fill=(255, 255, 255), ol=BLK, w=8)
    c.rect(x0, y0, x1, y1, fill=(255, 255, 255), ol=BLK, w=8, r=60 * sc)
    c.poly([(x0 + (x1 - x0) * 0.2 + 6, y1 - 12), (x0 + (x1 - x0) * 0.42 - 6, y1 - 12), (tail[0], tail[1] - 6)], fill=(255, 255, 255))
    c.text(txt, x, y, size, fill=BLK, sc=sc)

def rays(c, cx, cy, ang, c1, c2, n=18, R=2600):
    c.d.rectangle([0, 0, W * S, H * S], fill=c1)
    for i in range(n):
        a0 = ang + i * 2 * math.pi / n; a1 = a0 + math.pi / n
        c.poly([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2)

def tgt_look(px, py, fx, fy):
    dx, dy = fx - px, fy - py; n = math.hypot(dx, dy) + 1e-6
    return (dx / n * min(1, n / 200), dy / n * min(1, n / 200))

# ---------------- scenes (video 2: cérebro às 3 da manhã) ----------------
def lerp(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))

def night_bg(c, lt, window=False, dawn=0.0):
    c.bands(0, H, lerp((14, 18, 52), (255, 150, 110), dawn), lerp((26, 24, 70), (255, 215, 170), dawn))
    if dawn < 0.5:
        rng = random.Random(3)
        for i in range(30): c.ell(rng.randint(20, 1060), rng.randint(300, 880), 3, fill=(255, 255, 220))
    if window:
        c.rect(110, 380, 440, 760, fill=lerp((30, 40, 90), (255, 190, 130), dawn), ol=(110, 80, 55), w=16, r=10)
        if dawn < 0.5:
            c.ell(270, 500, 78, fill=(255, 248, 200)); c.ell(300, 480, 70, fill=(30, 40, 90))
        else:
            c.ell(270, 640, 80, fill=(255, 240, 150))
        c.line([(275, 380), (275, 760)], (110, 80, 55), 10)

def bed(c, lt, hands_face=0, **kw):
    c.rect(40, 880, 1040, 1750, fill=(120, 80, 50), ol=BLK, w=8, r=30)
    c.rect(180, 980, 900, 1290, fill=(250, 250, 255), ol=BLK, w=8, r=60)
    px, py = 500, 1060
    person(c, px, py, k=1, body=False, t=lt, **kw)
    if hands_face:
        sh = math.sin(lt * 40) * 4
        for sg in (-1, 1):
            hx = px + sg * 52 + sh
            c.ell(hx, py + 8, 60, 74, fill=SKIN, ol=BLK, w=7)
            for i in range(3): c.line([(hx - 18 + i * 18, py - 50), (hx - 18 + i * 18, py - 6)], BLK, 4)
    c.rect(60, 1230, 1020, 1740, fill=(70, 100, 190), ol=BLK, w=8, r=40)
    for i in range(5): c.line([(110, 1280 + i * 95), (970, 1280 + i * 95)], (110, 140, 220), 18)

def clk(c, txt, lt): clock(c, txt, lt)

def zzz(c, lt, x0=640, y0=980):
    for i in range(3):
        u = ((lt * 0.7 + i / 3) % 1)
        c.text('Z', x0 + i * 20 + u * 60, y0 - u * 260, 60 + 40 * u, fill=(220, 230, 255), stroke=5, sc=clamp(u * 6) * (1 - u * 0.5))

def alarm(c, x, y, lt, ring):
    sh = math.sin(lt * 70) * 7 * ring
    x += sh
    for sg in (-1, 1):
        c.ell(x + sg * 62, y - 92, 28, 22, fill=(190, 190, 200), ol=BLK, w=5)
        c.line([(x + sg * 50, y + 82), (x + sg * 72, y + 124)], BLK, 10)
    c.ell(x, y, 90, fill=(230, 50, 55), ol=BLK, w=8)
    c.ell(x, y, 66, fill=(255, 255, 255), ol=BLK, w=5)
    c.line([(x, y), (x, y - 46)], BLK, 6)
    c.line([(x, y), (x + 30, y + 14)], BLK, 6)
    if ring:
        for i in range(3):
            u = (lt * 4 + i / 3) % 1
            c.arc(x, y, 100 + u * 70, 100 + u * 70, 200, 250, (255, 210, 0), 8 * (1 - u) + 2)
            c.arc(x, y, 100 + u * 70, 100 + u * 70, 290, 340, (255, 210, 0), 8 * (1 - u) + 2)



def burst(c, x, y, txt, sc, size=110, col=(255, 220, 40), tcol=(225, 40, 50), rot_=-8, r0=170):
    if sc <= 0: return
    pts = []
    for i in range(22):
        r = (r0 if i % 2 == 0 else r0 * 0.62) * sc
        pts.append((x + r * math.cos(i * math.pi / 11), y + r * 0.8 * math.sin(i * math.pi / 11)))
    c.poly(pts, fill=col, ol=BLK, w=6)
    c.text(txt, x, y, size, fill=tcol, stroke=8, sc=sc, rot_=rot_)

def label(c, txt, lt, y=300, col=(255, 214, 0)):
    c.text(txt, 540, y, 84, fill=col, stroke=9, sc=pop(lt, 0.05, 0.25))

def toilet(c, x, y):
    c.rect(x - 150, y - 260, x + 150, y - 70, fill=(250, 250, 255), ol=BLK, w=8, r=20)
    c.rect(x - 40, y - 240, x + 40, y - 215, fill=(200, 200, 210), r=8)
    c.ell(x, y, 210, 90, fill=(250, 250, 255), ol=BLK, w=8)
    c.ell(x, y - 8, 160, 60, fill=(150, 210, 240), ol=BLK, w=5)
    c.poly([(x - 120, y + 50), (x + 120, y + 50), (x + 90, y + 260), (x - 90, y + 260)], fill=(250, 250, 255), ol=BLK, w=8)


# ---------------- video 4: e se o seu cachorro pudesse falar? ----------------
CAR = (224, 148, 66); CARD = (172, 98, 40); CREAM = (253, 238, 212); TONG = (240, 105, 125)
OWN = (60, 150, 115)

def wt(name, i):
    return caption_words(name)[i][1]

def heart(c, x, y, s, col=(240, 60, 90), ol=None):
    if s <= 0: return
    c.ell(x - 22 * s, y, 26 * s, fill=col, ol=ol, w=4 if ol else 0)
    c.ell(x + 22 * s, y, 26 * s, fill=col, ol=ol, w=4 if ol else 0)
    c.poly([(x - 46 * s, y + 8 * s), (x + 46 * s, y + 8 * s), (x, y + 58 * s)], fill=col, ol=ol, w=4 if ol else 0)
    c.ell(x - 22 * s, y, 24 * s, fill=col); c.ell(x + 22 * s, y, 24 * s, fill=col)
    c.ell(x - 26 * s, y - 8 * s, 7 * s, fill=(255, 200, 210))

def sparkle(c, x, y, s, col=(255, 240, 120)):
    if s <= 0: return
    pts = []
    for j in range(8):
        r = (40 if j % 2 == 0 else 10) * s
        a = j * math.pi / 4 - math.pi / 2
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    c.poly(pts, fill=col)

def confetti(c, lt, t0, n=46, seed=1, cx=540, cy=700):
    if lt < t0: return
    u = lt - t0
    rng = random.Random(seed)
    cols = [(255, 70, 90), (255, 210, 40), (60, 200, 120), (60, 150, 255), (200, 90, 255), (255, 140, 40)]
    for i in range(n):
        a = rng.uniform(-math.pi, 0); v = rng.uniform(500, 1300)
        x = cx + math.cos(a) * v * u; y = cy + math.sin(a) * v * u + 900 * u * u
        if y > 1340 or y < 260: continue
        w = rng.uniform(12, 22); h = rng.uniform(26, 40); r = u * rng.uniform(4, 12) + i
        pts = rot([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, x, y)
        c.poly(pts, fill=cols[i % len(cols)])

def clk2(c, txt, lt, y=330):
    c.rect(360, y - 55, 720, y + 55, fill=(14, 14, 20), ol=(255, 255, 255), w=6, r=22)
    col = (255, 70, 70) if int(lt * 2) % 2 == 0 else (255, 120, 90)
    c.text(txt, 540, y, 92, fill=col)

def room(c, wall=(250, 226, 190), wall2=(240, 205, 165), floor=(186, 128, 80), fy=1130):
    c.bands(0, fy, wall, wall2)
    for i in range(0, W, 90): c.line([(i, 0), (i, fy)], lerp(wall, wall2, 0.5), 4)
    c.rect(0, fy, W, H, fill=floor)
    for j in range(5): c.line([(0, fy + 40 + j * 90), (W, fy + 40 + j * 90)], lerp(floor, (0, 0, 0), 0.18), 5)
    c.rect(0, fy - 22, W, fy + 6, fill=(255, 255, 255), ol=BLK, w=4)

def door(c, x0, y0, x1, y1, op=0.0, light=(255, 244, 190), col=(150, 95, 55), knob_side=-1, sign=None):
    c.rect(x0 - 24, y0 - 24, x1 + 24, y1, fill=(235, 235, 240), ol=BLK, w=6)
    c.rect(x0, y0, x1, y1, fill=light if op > 0 else col)
    if op > 0:
        for i in range(5):
            c.line([(x0 + 30 + i * 50, y0 + 20), (x0 + 60 + i * 50, y1 - 20)], lerp(light, (255, 255, 255), 0.5), 8)

def door_panel(c, x0, y0, x1, y1, cl=1.0, col=(150, 95, 55), knob_side=-1, sign=None):
    w = (x1 - x0) * clamp(cl, 0.05, 1)
    if knob_side < 0: px0, px1 = x1 - w, x1
    else: px0, px1 = x0, x0 + w
    c.rect(px0, y0, px1, y1, fill=col, ol=BLK, w=6)
    if w > 120:
        c.rect(px0 + 30, y0 + 40, px1 - 30, y0 + (y1 - y0) * 0.45, ol=lerp(col, (0, 0, 0), 0.3), w=6, r=8)
        c.rect(px0 + 30, y0 + (y1 - y0) * 0.52, px1 - 30, y1 - 40, ol=lerp(col, (0, 0, 0), 0.3), w=6, r=8)
        kx = px0 + 40 if knob_side < 0 else px1 - 40
        c.ell(kx, (y0 + y1) / 2, 18, fill=(250, 210, 60), ol=BLK, w=4)
    if sign and w > 200:
        c.rect((px0 + px1) / 2 - 90, y0 + 70, (px0 + px1) / 2 + 90, y0 + 170, fill=(255, 255, 255), ol=BLK, w=5, r=14)
        c.text(sign, (px0 + px1) / 2, y0 + 120, 64, fill=(30, 90, 160))

def dog(c, x, y, k=1.0, t=0, mouth='smile', talk=False, look=(0, 0), brow=0, closed=False, happy=False, tear=False,
        ear=0.0, wag=1.0, pose='sit', puppy=False, blush=False, stars=0, sweat=-1, tongue=False, cry=False, paw=None):
    K = lambda v: v * k
    # ---- tail
    if pose != 'lie':
        bx, by = x + K(110), y + K(360)
        th = (-1.1 + math.sin(t * 18 * wag) * 0.55) if wag else 0.7
        pts = [(bx + K(150) * u * math.cos(th - 0.7 * u), by + K(150) * u * math.sin(th - 0.7 * u)) for u in [i / 8 for i in range(9)]]
        c.line(pts, BLK, K(44)); c.line(pts, CAR, K(30))
        if wag and wag > 1.2:
            for j in (1, 2):
                c.arc(bx + K(60), by - K(80), K(90 + j * 30), K(90 + j * 30), 230, 300, (255, 255, 255), K(6))
    # ---- body
    if pose == 'sit':
        for sg in (-1, 1): c.ell(x + sg * K(105), y + K(380), K(75), K(62), fill=CAR, ol=BLK, w=K(6))
        c.ell(x, y + K(270), K(140), K(165), fill=CAR, ol=BLK, w=K(7))
        c.ell(x, y + K(230), K(72), K(100), fill=CREAM)
        legs = paw or [None, None]
        for i, sg in enumerate((-1, 1)):
            if legs[i] is None:
                c.rect(x + sg * K(55) - K(30), y + K(260), x + sg * K(55) + K(30), y + K(425), fill=CAR, ol=BLK, w=K(6), r=K(20))
                c.ell(x + sg * K(58), y + K(428), K(46), K(26), fill=CREAM, ol=BLK, w=K(5))
            else:
                sh = (x + sg * K(70), y + K(210))
                c.line([sh, legs[i]], BLK, K(66)); c.line([sh, legs[i]], CAR, K(54))
                c.ell(legs[i][0], legs[i][1], K(38), fill=CREAM, ol=BLK, w=K(5))
    elif pose == 'jump':
        for sg in (-1, 1):
            c.line([(x + sg * K(70), y + K(380)), (x + sg * K(95), y + K(520))], BLK, K(62)); c.line([(x + sg * K(70), y + K(380)), (x + sg * K(95), y + K(520))], CAR, K(50))
            c.ell(x + sg * K(100), y + K(530), K(44), K(24), fill=CREAM, ol=BLK, w=K(5))
        c.ell(x, y + K(270), K(130), K(190), fill=CAR, ol=BLK, w=K(7))
        c.ell(x, y + K(230), K(68), K(115), fill=CREAM)
        bob = math.sin(t * 20) * K(25)
        for sg in (-1, 1):
            hp_ = (x + sg * K(190), y + K(60) + sg * bob)
            sh = (x + sg * K(80), y + K(200))
            c.line([sh, hp_], BLK, K(66)); c.line([sh, hp_], CAR, K(54))
            c.ell(hp_[0], hp_[1], K(40), fill=CREAM, ol=BLK, w=K(5))
    elif pose == 'lie':
        c.ell(x + K(250), y + K(150), K(270), K(110), fill=CAR, ol=BLK, w=K(7))
        th = 0.2 + math.sin(t * 6) * 0.25 * wag
        bx, by = x + K(500), y + K(140)
        pts = [(bx + K(130) * u * math.cos(th - 0.6 * u), by + K(130) * u * math.sin(th - 0.6 * u)) for u in [i / 8 for i in range(9)]]
        c.line(pts, BLK, K(40)); c.line(pts, CAR, K(28))
        for sg in (-1, 1):
            px = x + sg * K(70) + K(30)
            c.rect(px - K(32), y + K(150), px + K(32), y + K(235), fill=CAR, ol=BLK, w=K(6), r=K(20))
            c.ell(px, y + K(238), K(48), K(26), fill=CREAM, ol=BLK, w=K(5))
    # collar
    if pose != 'lie':
        c.rect(x - K(95), y + K(115), x + K(95), y + K(150), fill=(220, 40, 55), ol=BLK, w=K(5), r=K(14))
        c.ell(x, y + K(168), K(20), fill=(255, 210, 50), ol=BLK, w=K(4))
    # ---- ears (floppy, behind the head)
    for sg in (-1, 1):
        ang = sg * (0.22 + ear * 0.75) + (math.sin(t * 9) * 0.08 if ear > 0.3 else 0)
        ex, ey = x + sg * (K(138) + ear * K(25)), y + K(28) - ear * K(40)
        c.poly(rell(ex, ey, K(54), K(112), ang), fill=CARD, ol=BLK, w=K(6))
    # ---- head
    c.ell(x, y, K(150), K(136), fill=CAR, ol=BLK, w=K(8))
    c.ell(x, y - K(70), K(20), K(48), fill=CREAM)
    c.ell(x, y + K(62), K(90), K(64), fill=CREAM, ol=BLK, w=K(5))
    # eyes
    for sg in (-1, 1):
        ex, ey = x + sg * K(58), y - K(22)
        if happy:
            c.arc(ex, ey + K(10), K(28), K(22), 200, 340, BLK, K(9))
        elif closed:
            c.arc(ex, ey - K(4), K(28), K(20), 20, 160, BLK, K(9))
        else:
            r = K(36) if puppy else K(30)
            c.ell(ex, ey, r, r * 1.15, fill=(255, 255, 255), ol=BLK, w=K(5))
            lx = clamp(look[0], -1, 1) * K(12); ly = clamp(look[1], -1, 1) * K(14)
            pr = K(26) if puppy else K(16)
            c.ell(ex + lx, ey + ly, pr, pr * 1.08, fill=(40, 24, 16) if puppy else BLK)
            c.ell(ex + lx + K(7), ey + ly - K(8), K(8) if puppy else K(5), fill=(255, 255, 255))
            if puppy: c.ell(ex + lx - K(8), ey + ly + K(9), K(4), fill=(255, 255, 255))
        by_ = ey - K(50)
        inner = (ex - sg * K(24), by_ + brow * K(14)); outer = (ex + sg * K(28), by_ - brow * K(8))
        c.line([inner, outer], CARD, K(11))
    if blush:
        for sg in (-1, 1): c.ell(x + sg * K(108), y + K(42), K(26), K(15), fill=(255, 140, 150))
    # nose
    c.ell(x, y + K(28), K(32), K(22), fill=BLK)
    c.ell(x - K(10), y + K(21), K(9), K(5), fill=(120, 120, 130))
    my = y + K(68)
    c.line([(x, y + K(46)), (x, my - K(8))], BLK, K(6))
    if talk:
        ry = K(12) + K(22) * abs(math.sin(t * 17))
        c.ell(x, my + K(14), K(40), ry, fill=(60, 20, 30))
        c.ell(x, my + K(14) + ry * 0.45, K(24), ry * 0.42, fill=TONG)
    elif mouth == 'smile' or mouth == 'tongue':
        if mouth == 'tongue' or tongue:
            ty = my + K(30) + math.sin(t * 10) * K(4)
            c.ell(x + K(6), ty, K(24), K(34), fill=TONG, ol=BLK, w=K(4))
            c.line([(x + K(6), ty - K(20)), (x + K(6), ty + K(16))], (200, 70, 90), K(4))
        c.arc(x - K(24), my - K(10), K(24), K(20), 10, 170, BLK, K(7))
        c.arc(x + K(24), my - K(10), K(24), K(20), 10, 170, BLK, K(7))
    elif mouth == 'grin':
        c.d.chord([(x - K(58)) * S, (my - K(30)) * S, (x + K(58)) * S, (my + K(46)) * S], 0, 180, fill=(60, 20, 30))
        c.ell(x, my + K(28), K(28), K(12), fill=TONG)
    elif mouth == 'frown': c.arc(x, my + K(26), K(36), K(22), 200, 340, BLK, K(8))
    elif mouth == 'o':
        c.ell(x, my + K(14), K(22), K(28), fill=(60, 20, 30))
    elif mouth == 'howl':
        c.ell(x, my + K(18), K(30), K(40), fill=(60, 20, 30))
        c.ell(x, my + K(36), K(18), K(12), fill=TONG)
    elif mouth == 'wob':
        pts = [(x - K(38) + i * K(9.5), my + K(10) + math.sin(t * 22 + i) * K(5)) for i in range(9)]
        c.line(pts, BLK, K(7))
    if tear:
        for sg in (-1, 1):
            ty = y + K(10) + ((t * 1.6 + (sg + 1) * 0.3) % 1) * K(90)
            c.ell(x + sg * K(62), ty, K(11), K(16), fill=(120, 200, 255), ol=BLK, w=K(2))
    if cry:
        for sg in (-1, 1):
            sx = x + sg * K(66)
            pts = [(sx + sg * (K(8) * i + math.sin(t * 25 + i) * K(6)), y + K(5) + i * K(26)) for i in range(9)]
            c.line(pts, (110, 190, 255), K(18))
            u = (t * 3) % 1
            c.ell(pts[-1][0] + sg * u * K(40), pts[-1][1] + u * K(60), K(12), fill=(110, 190, 255))
    if sweat >= 0:
        sx = x + K(120); sy = y - K(90) + sweat * K(140)
        c.poly([(sx, sy - K(30)), (sx + K(16), sy), (sx - K(16), sy)], fill=(110, 190, 255), ol=BLK, w=K(3))
        c.ell(sx, sy + K(2), K(16), fill=(110, 190, 255), ol=BLK, w=K(3))
    for i in range(stars):
        a = t * 5 + i * 2 * math.pi / max(1, stars)
        sx = x + math.cos(a) * K(160); sy = y - K(160) + math.sin(a) * K(30)
        sparkle(c, sx, sy, k * 0.9)

def slipper(c, x, y, ang=0, s=1.0, chewed=True):
    pts = rell(0, 0, 62 * s, 150 * s, 0, n=28)
    if chewed:
        pts = [(px * (0.82 if (i % 3 == 0 and py < -40 * s) else 1.0), py * (0.86 if (i % 3 == 0 and py < -40 * s) else 1.0)) for i, (px, py) in enumerate(pts)]
    c.poly(rot(pts, ang, x, y), fill=(40, 100, 220), ol=BLK, w=6 * s)
    c.poly(rot(rell(0, 6 * s, 46 * s, 128 * s, 0), ang, x, y), fill=(250, 210, 60))
    strap = [(-50 * s, 10 * s), (0, -80 * s), (50 * s, 10 * s)]
    c.line([(x + p[0] * math.cos(ang) - p[1] * math.sin(ang), y + p[0] * math.sin(ang) + p[1] * math.cos(ang)) for p in strap], (255, 255, 255), 16 * s)

def bubble_icon(c, x, y, txt, sc, col=(255, 255, 255), tcol=(40, 40, 60), w=300, h=110, size=58):
    if sc <= 0: return
    c.rect(x - w / 2 * sc, y - h / 2 * sc, x + w / 2 * sc, y + h / 2 * sc, fill=col, ol=BLK, w=6, r=30 * sc)
    c.poly([(x - 30 * sc, y + h / 2 * sc - 4), (x + 10 * sc, y + h / 2 * sc - 4), (x - 40 * sc, y + h / 2 * sc + 40 * sc)], fill=col, ol=BLK, w=5)
    c.poly([(x - 26 * sc, y + h / 2 * sc - 8), (x + 6 * sc, y + h / 2 * sc - 8), (x - 34 * sc, y + h / 2 * sc + 30 * sc)], fill=col)
    c.text(txt, x, y, size, fill=tcol, sc=sc)

# ---- scenes
def c1(c, lt, d):
    rays(c, 540, 760, lt * 0.5, (255, 165, 40), (255, 195, 80))
    s = pop(lt, 0.05, 0.35)
    tf = wt('c1', 5)
    if s > 0:
        surprised = lt < tf
        dog(c, 540, 700, k=1.0 * s, t=lt, talk=talking('c1', lt) and not surprised, mouth='o' if surprised else 'tongue', look=(0, -0.6) if surprised else (0.2, 0),
            brow=-0.6 if surprised else -0.2, ear=0.9 if surprised else 0.4, wag=1.5 if not surprised else 0.6, puppy=not surprised)
    for i in range(3):
        u = (lt * 0.8 + i / 3) % 1
        c.text('?', (170, 910, 200)[i], (720, 640, 980)[i] - u * 260, 120, fill=(255, 255, 255), stroke=8, sc=clamp(u * 5) * (1 - u * 0.4), rot_=-15 + i * 15)
    a = pop(lt, 0.5, 0.25)
    if a > 0:
        c.text('SEU CACHORRO', 540, 330, 92, fill=(255, 255, 255), stroke=9, sc=a)
        c.poly([(510, 392), (570, 392), (540, 440)], fill=(255, 255, 255), ol=BLK, w=5)
    c._shake = 6 * clamp(1 - lt / 0.3)

def c2(c, lt, d):
    room(c)
    clk2(c, '08:00', lt)
    X0, Y0, X1, Y1 = 660, 560, 960, 1120
    cl = 0.12 if lt < 0.55 else 0.12 + 0.88 * clamp((lt - 0.55) / 0.18) ** 2
    door(c, X0, Y0, X1, Y1, op=1)
    if cl < 0.95:
        hx = 810
        person(c, hx, 700, k=0.40, shirt=OWN, mouth='smile', look=(-0.6, 0.2), t=lt,
               hands=[(hx - 96, 700 + 200), (hx - 140, 620 + math.sin(lt * 18) * 30)])
        c.rect(hx + 50, 860, hx + 130, 930, fill=(90, 60, 40), ol=BLK, w=4, r=8)
    door_panel(c, X0, Y0, X1, Y1, cl=cl)
    tn = wt('c2', 7)
    sad = lt > tn
    dog(c, 320, 760, k=0.8, t=lt, talk=talking('c2', lt), mouth='wob', look=(1, 0), brow=-0.8, ear=0.0 if sad else 0.2,
        wag=0 if lt > 0.7 else 0.6, puppy=True, cry=sad, tear=not sad and lt > 0.9)
    c._shake = 12 * clamp(1 - (lt - 0.73) / 0.35) if lt >= 0.73 else 0

def c3(c, lt, d):
    room(c, wall=(235, 222, 250), wall2=(215, 200, 240), floor=(170, 120, 85))
    clk2(c, '14:00', lt)
    rng = random.Random(5)
    for i in range(9):
        px = rng.randint(120, 960); py = rng.randint(1180, 1330)
        c.poly(rot([(-22, -10), (24, -14), (18, 12), (-16, 14)], rng.uniform(0, 3), px, py), fill=(40, 100, 220), ol=BLK, w=3)
    tf = wt('c3', 6); ts = wt('c3', 9)
    if lt < tf:
        slipper(c, 860, 1180, ang=1.2, s=0.8)
        dog(c, 500, 760, k=0.85, t=lt, talk=talking('c3', lt), mouth='grin', look=(0.8, 0), brow=0.3, ear=0.1, wag=0.3, sweat=(lt * 1.5) % 1)
        # chewed slipper piece in mouth
        c.poly(rot(rell(0, 0, 40, 90, 0), 1.4, 500, 838), fill=(40, 100, 220), ol=BLK, w=5)
        c.line([(470, 822), (540, 844)], (255, 255, 255), 10)
    else:
        slipper(c, 860, 1180, ang=1.2, s=0.8)
        u = lt - tf
        dog(c, 500, 760, k=0.85 * (1 + 0.06 * clamp(1 - u / 0.25)), t=lt, talk=talking('c3', lt), mouth='wob', look=(0, -0.3), brow=-1.0, ear=0.0,
            wag=0.8, puppy=True, blush=True, tear=lt > ts)
        for i in range(4):
            sparkle(c, (260, 800, 230, 820)[i], (560, 520, 860, 900)[i], pop(lt, tf + i * 0.1, 0.2) * (0.8 + 0.3 * math.sin(lt * 9 + i)))
        if lt > ts:
            for i in range(4):
                v = ((lt - ts) * 0.8 + i / 4) % 1
                heart(c, 300 + i * 160, 640 - v * 260, clamp(v * 5) * (1 - v) * 1.1)
    c._shake = 0

def c4(c, lt, d):
    room(c, wall=(255, 236, 200), wall2=(250, 215, 170))
    X0, Y0, X1, Y1 = 300, 430, 780, 1120
    ta = wt('c4', 2) - 0.08; tv = wt('c4', 4)
    door(c, X0, Y0, X1, Y1, op=1 if lt >= ta else 0)
    if lt >= ta:
        u = clamp((lt - ta) / 0.2)
        person(c, 540, 630, k=0.56, shirt=OWN, mouth='smile', look=(0, 0.8), t=lt,
               hands=[(540 - 250, 560 - 60 * u), (540 + 250, 560 - 60 * u)])
        door_panel(c, X0, Y0, X1, Y1, cl=1 - 0.88 * u)
        for i in range(10):
            a = i * math.pi / 5 + lt
            c.line([(540 + math.cos(a) * 280, 780 + math.sin(a) * 340), (540 + math.cos(a) * 330, 780 + math.sin(a) * 400)], (255, 250, 200), 10)
        jy = 880 - abs(math.sin(lt * 9)) * 120
        dog(c, 540, jy, k=0.62, t=lt, pose='jump', talk=talking('c4', lt), mouth='tongue', happy=lt > tv + 0.4 and not talking('c4', lt),
            look=(0, -0.8), brow=-0.4, ear=1.0, wag=2.6, puppy=True)
        confetti(c, lt, tv, n=60, seed=3, cx=540, cy=760)
        if lt >= tv:
            burst(c, 830, 470, 'VOLTOU!', pop(lt, tv, 0.18), size=78, r0=150, rot_=10)
        if lt >= wt('c4', 5):
            heart(c, 230, 520 + math.sin(lt * 6) * 20, pop(lt, wt('c4', 5), 0.25) * 1.3)
    else:
        door_panel(c, X0, Y0, X1, Y1, cl=1)
        dog(c, 540, 860, k=0.62, t=lt, talk=talking('c4', lt), mouth='o', look=(0, -1), brow=-0.6, ear=0.8 + 0.2 * math.sin(lt * 20), wag=1.2)
    sh = 0
    if lt >= ta: sh = 8 * clamp(1 - (lt - ta) / 0.3)
    if lt >= tv: sh = max(sh, 14 * clamp(1 - (lt - tv) / 0.4))
    c._shake = sh

def c5(c, lt, d):
    c.bands(0, 1130, (200, 232, 245), (175, 215, 235))
    for i in range(0, W, 110): c.line([(i, 0), (i, 1130)], (170, 210, 228), 5)
    c.rect(0, 1130, W, H, fill=(150, 160, 175))
    c.rect(0, 1108, W, 1136, fill=(255, 255, 255), ol=BLK, w=4)
    X0, Y0, X1, Y1 = 560, 480, 960, 1120
    door(c, X0, Y0, X1, Y1, op=0, col=(240, 240, 245))
    door_panel(c, X0, Y0, X1, Y1, cl=1, col=(240, 240, 245), knob_side=-1, sign='WC')
    td = wt('c5', 9)
    # tear puddle
    pr = clamp(lt / d) * 230
    c.ell(320, 1190, 80 + pr, 22 + pr * 0.15, fill=(120, 200, 255), ol=BLK, w=4)
    dog(c, 320, 740, k=0.78, t=lt, talk=talking('c5', lt), mouth='howl', look=(1, -0.2), brow=-1.0, ear=0.0, wag=0, puppy=True, cry=True)
    # stopwatch
    secs = 120 if lt >= td else int(clamp(lt / td) * 119)
    c.rect(300, 270, 780, 390, fill=(14, 14, 20), ol=(255, 255, 255), w=6, r=22)
    c.text(f'{secs // 60}:{secs % 60:02d}', 540, 330, 92, fill=(255, 90, 90) if lt >= td else (255, 255, 255))
    if lt >= td:
        burst(c, 790, 560, 'SÓ 2 MIN!', pop(lt, td, 0.18), size=64, r0=150, rot_=8)
    c._shake = 10 * clamp(1 - (lt - td) / 0.35) if lt >= td else 0

def c6(c, lt, d):
    rays(c, 540, 760, lt * 0.7, (40, 170, 230), (80, 200, 250))
    tq = wt('c6', 4); ts1 = wt('c6', 8); ts2 = wt('c6', 10)
    asking = lt < ts1
    person(c, 240, 640, k=0.72, shirt=OWN, mouth='o' if asking and talking('c6', lt) else 'smile', look=(1, 0.3), brow=-0.4, t=lt,
           hands=[(240 - 160, 640 + 380), (240 + 220, 640 + 250)])
    speech(c, 'QUEM É O\nBONZINHO?', 560, 390, 640, 230, (330, 540), size=72, lt=lt, t0=tq - 0.1)
    if asking:
        dog(c, 760, 860, k=0.66, t=lt, talk=False, mouth='o', look=(-0.8, -0.5), ear=0.9, wag=1.6, puppy=True)
    else:
        jy = 820 - abs(math.sin((lt - ts1) * 9)) * 140
        dog(c, 760, jy, k=0.66, t=lt, pose='jump', talk=talking('c6', lt), mouth='tongue', look=(-0.5, -0.5), ear=1.0, wag=3.0, puppy=True, happy=not talking('c6', lt))
        burst(c, 900, 1170, 'EU!', pop(lt, ts1, 0.18), size=90, r0=120, rot_=-10)
        if lt >= ts2: burst(c, 560, 1200, 'EU!!', pop(lt, ts2, 0.18), size=90, r0=120, rot_=10)
    sh = 0
    for tt_ in (ts1, ts2):
        if lt >= tt_: sh = max(sh, 9 * clamp(1 - (lt - tt_) / 0.3))
    c._shake = sh

def couch(c, x, y, w=620):
    c.rect(x - w / 2, y - 260, x + w / 2, y + 40, fill=(110, 90, 140), ol=BLK, w=7, r=50)
    c.rect(x - w / 2 - 40, y - 120, x - w / 2 + 60, y + 120, fill=(95, 75, 125), ol=BLK, w=7, r=40)
    c.rect(x + w / 2 - 60, y - 120, x + w / 2 + 40, y + 120, fill=(95, 75, 125), ol=BLK, w=7, r=40)
    c.rect(x - w / 2 + 40, y - 20, x + w / 2 - 40, y + 120, fill=(125, 105, 155), ol=BLK, w=7, r=30)

def c7(c, lt, d):
    room(c, wall=(150, 165, 190), wall2=(125, 140, 170), floor=(110, 105, 115))
    couch(c, 400, 980)
    ox, oy = 400, 640
    person(c, ox, oy, k=0.6, shirt=OWN, mouth='flat', look=(0.2, 1), brow=0.2, t=lt, hands=[(ox - 50, oy + 330), (ox + 50, oy + 330)])
    c.rect(ox - 45, oy + 250, ox + 45, oy + 330, fill=PBODY, ol=BLK, w=4, r=10)
    c.rect(ox - 36, oy + 258, ox + 36, oy + 322, fill=(150, 210, 255), r=8)
    ta, tb, tm = wt('c7', 2), wt('c7', 3), wt('c7', 5)
    bubble_icon(c, 220, 370, 'AMIGOS', pop(lt, ta - 0.05, 0.22), col=(120, 220, 140))
    bubble_icon(c, 640, 340, 'TRABALHO', pop(lt, tb - 0.05, 0.22), col=(255, 210, 90), w=340)
    if lt >= tm:
        rng = random.Random(9)
        for i in range(7):
            bx = rng.randint(140, 900); by = rng.randint(470, 580)
            sc = pop(lt, tm + i * 0.08, 0.2) * 0.6
            bubble_icon(c, bx, by, ['🔔', '!', '+1', '99+', '!', '+5', '...'][i] if False else ['!', '+1', '99+', '!', '+5', '!', '+3'][i], sc, col=(255, 90, 90), tcol=(255, 255, 255), w=160, h=100, size=56)
    dog(c, 860, 1020, k=0.42, t=lt, talk=talking('c7', lt), mouth='frown', look=(-1, -0.7), brow=-0.8, ear=0.0, wag=0, puppy=True)
    c._shake = 0

def c8(c, lt, d):
    c.bands(0, H, (255, 160, 110), (255, 215, 160))
    c.ell(540, 760, 400, fill=(255, 235, 180))
    th = wt('c8', 7)
    hs = 0 if lt < th else pop(lt, th, 0.5) * (1 + 0.05 * math.sin(lt * 7))
    heart(c, 540, 470, hs * 6.0, col=(255, 110, 130))
    rng = random.Random(4)
    for i in range(14):
        px = rng.randint(60, 1020); sp = rng.uniform(30, 70)
        py = 1300 - ((lt * sp + rng.randint(0, 900)) % 1000)
        c.ell(px, py, rng.uniform(5, 10), fill=(255, 250, 220))
    ox, oy = 360, 600
    person(c, ox, oy, k=0.62, shirt=OWN, mouth='smile', look=(1, 0.6), brow=-0.3, t=lt, closed=lt > th,
           hands=[(ox - 120, oy + 420), (600 + math.sin(lt * 2.5) * 30, 820)])
    c.rect(ox - 160, oy + 380, ox + 420, oy + 520, fill=(60, 70, 120), ol=BLK, w=7, r=60)
    dog(c, 600, 900, k=0.62, t=lt, pose='lie', talk=talking('c8', lt), mouth='smile', look=(-0.6, -0.8), happy=lt > th and not talking('c8', lt),
        brow=-0.5, ear=0.1, wag=0.6, puppy=True, blush=lt > th)
    # owner's hand petting (drawn over the head)
    hx = 600 + math.sin(lt * 2.5) * 30
    c.ell(hx, 790, 52, 40, fill=SKIN, ol=BLK, w=6)
    c._shake = 0
    c._zoom = 0.07 * clamp(lt / d)

def c9(c, lt, d):
    rays(c, 540, 700, lt * 0.6, (230, 50, 90), (250, 90, 120))
    s = pop(lt, 0.0, 0.3)
    dog(c, 540, 640, k=0.8 * s, t=lt, talk=talking('c9', lt), mouth='tongue', look=(0, 0.2), ear=0.6, wag=2.2, puppy=True, blush=True,
        paw=[None, (540 + 200, 560 + math.sin(lt * 10) * 25)] if s > 0.9 else None)
    for i in range(3):
        v = (lt * 0.7 + i / 3) % 1
        heart(c, (220, 860, 300)[i], (700, 640, 520)[i] - v * 240, clamp(v * 5) * (1 - v) * 1.2)
    c.text('@papodemundo_', 540, 1120, 92, fill=(255, 255, 255), stroke=9, sc=pop(lt, 0.4, 0.25))
    if lt > 1.6:
        c.text('SEGUE PRA MAIS', 540, 1250, 90, fill=(255, 214, 0), stroke=9, sc=pop(lt, 1.6, 0.25))
    c._shake = 0

SCENES = {'c1': c1, 'c2': c2, 'c3': c3, 'c4': c4, 'c5': c5, 'c6': c6, 'c7': c7, 'c8': c8, 'c9': c9}
CAPTIONED = set(SCENES)
PBODY = (34, 34, 44)

def render(t):
    name, lt, d = scene_at(t)
    c = C((0, 0, 0)); c._shake = 0
    SCENES[name](c, lt, d)
    if name in CAPTIONED: caption(c, name, lt, y=1420)
    z = 1.04 + 0.10 * clamp(1 - lt / 0.2) ** 2 + getattr(c, '_zoom', 0)
    sh = getattr(c, '_shake', 0)
    ox = math.sin(t * 91) * sh * S; oy = math.cos(t * 83) * sh * S
    cw, ch = W * S / z, H * S / z
    x0 = clamp((W * S - cw) / 2 + ox, 0, W * S - cw); y0 = clamp((H * S - ch) / 2 + oy, 0, H * S - ch)
    return c.im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def work(args):
    i0, i1, fps = args
    return [(i, np.asarray(render(i / fps)).tobytes()) for i in range(i0, i1)]

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        for ts in sys.argv[2:]:
            render(float(ts)).save(f'/home/claude/work/v5/still_{ts}.png')
    else:
        fps = 30; n = int(TOTAL * fps)
        import multiprocessing as mp
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/work/v5/silent.mp4'], stdin=subprocess.PIPE)
        chunks = [(i, min(i + 20, n), fps) for i in range(0, n, 20)]
        with mp.Pool(2) as p:
            for res in p.imap(work, chunks):
                for i, b in res: ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
        print('done', n)
