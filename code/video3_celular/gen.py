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
            if tot > 930: size = 122 * 930 / tot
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


# ---------------- video 3: e se você fosse o seu celular? ----------------
PBODY = (34, 34, 44)

def wt(name, i):
    return caption_words(name)[i][1]

def phone(c, x, y, k=1.0, t=0, mouth='smile', talk=False, look=(0, 0), brow=0, closed=False, sweat=-1,
          screen=(110, 195, 255), batt=None, ring=0, stars=0, sy=1.0, arms=None, legs=True, blush=False,
          halfeye=0, angry=False, tear=False):
    K = lambda v: v * k
    if ring:
        x += math.sin(t * 75) * K(9) * ring
    hw, hh = K(150), K(270) * sy
    # legs
    if legs:
        for sg in (-1, 1):
            lx = x + sg * K(62)
            c.line([(lx, y + hh - K(10)), (lx + sg * K(6), y + hh + K(80))], BLK, K(16))
            c.ell(lx + sg * K(22), y + hh + K(86), K(40), K(20), fill=(230, 60, 70), ol=BLK, w=K(5))
    # arms
    arm = arms or [(x - K(250), y + K(130)), (x + K(250), y + K(130))]
    for sg, hnd in ((-1, arm[0]), (1, arm[1])):
        if hnd is None: continue
        sh = (x + sg * (hw - K(4)), y + K(30))
        c.line([sh, hnd], BLK, K(16))
        c.ell(hnd[0], hnd[1], K(30), fill=(255, 255, 255), ol=BLK, w=K(5))
    # body
    c.rect(x - hw - K(10), y - hh - K(10), x + hw + K(10), y + hh + K(10), fill=BLK, r=K(62))
    c.rect(x - hw, y - hh, x + hw, y + hh, fill=PBODY, r=K(55))
    c.rect(x + hw + K(4), y - K(120) * sy, x + hw + K(16), y - K(40) * sy, fill=BLK, r=K(5))
    c.rect(x - hw + K(20), y - hh + K(26), x + hw - K(20), y + hh - K(26), fill=screen, r=K(36))
    c.rect(x - K(42), y - hh + K(20), x + K(42), y - hh + K(46), fill=PBODY, r=K(12))
    # status bar
    c.text('9:41', x - K(80), y - hh + K(68), K(30), fill=(30, 30, 40))
    if batt is not None:
        bx, by = x + K(72), y - hh + K(68)
        col = (225, 35, 45) if batt <= 0.1 else (40, 180, 80)
        c.rect(bx - K(34), by - K(15), bx + K(30), by + K(15), ol=(30, 30, 40), w=K(4), r=K(5))
        c.rect(bx + K(31), by - K(6), bx + K(38), by + K(6), fill=(30, 30, 40))
        c.rect(bx - K(30), by - K(11), bx - K(30) + max(K(3), K(56) * batt), by + K(11), fill=col, r=K(3))
    # face
    fy = y - K(40) * sy
    for sg in (-1, 1):
        ex, ey = x + sg * K(58), fy - K(30)
        if closed:
            c.arc(ex, ey - K(4), K(32), K(22), 20, 160, BLK, K(8))
        else:
            c.ell(ex, ey, K(38), K(46), fill=(255, 255, 255), ol=BLK, w=K(5))
            lx = clamp(look[0], -1, 1) * K(16); ly = clamp(look[1], -1, 1) * K(20)
            c.ell(ex + lx, ey + ly, K(17), fill=BLK)
            c.ell(ex + lx + K(5), ey + ly - K(6), K(5), fill=(255, 255, 255))
            if halfeye > 0:
                c.rect(ex - K(40), ey - K(48), ex + K(40), ey - K(48) + K(92) * halfeye, fill=screen)
                c.line([(ex - K(38), ey - K(48) + K(92) * halfeye), (ex + K(38), ey - K(48) + K(92) * halfeye)], BLK, K(6))
        by = ey - K(62)
        b = 1.0 if angry else brow
        inner = (ex - sg * K(30), by + b * K(16)); outer = (ex + sg * K(34), by - b * K(10))
        c.line([inner, outer], BLK, K(11))
    if blush:
        for sg in (-1, 1): c.ell(x + sg * K(92), fy + K(30), K(24), K(14), fill=(255, 140, 160))
    my = fy + K(70)
    if talk:
        ry = K(14) + K(26) * abs(math.sin(t * 17))
        c.ell(x, my, K(46), ry, fill=BLK)
        c.ell(x, my + ry * 0.5, K(26), ry * 0.38, fill=(225, 75, 95))
    elif mouth == 'smile': c.arc(x, my - K(26), K(50), K(36), 15, 165, BLK, K(9))
    elif mouth == 'grin':
        c.d.chord([(x - K(56)) * S, (my - K(40)) * S, (x + K(56)) * S, (my + K(40)) * S], 0, 180, fill=BLK)
        c.ell(x, my + K(22), K(26), K(12), fill=(225, 75, 95))
    elif mouth == 'flat': c.line([(x - K(36), my), (x + K(36), my)], BLK, K(9))
    elif mouth == 'frown': c.arc(x, my + K(28), K(44), K(30), 200, 340, BLK, K(9))
    elif mouth == 'o': c.ell(x, my, K(24), K(30), fill=BLK)
    elif mouth == 'scream':
        c.ell(x, my + K(10), K(52), K(64), fill=BLK)
        c.ell(x, my + K(46), K(32), K(18), fill=(225, 75, 95))
    elif mouth == 'grit':
        c.rect(x - K(54), my - K(18), x + K(54), my + K(20), fill=(255, 255, 255), ol=BLK, w=K(6), r=K(8))
        for i in range(-2, 3): c.line([(x + i * K(21), my - K(18)), (x + i * K(21), my + K(20))], BLK, K(3))
        c.line([(x - K(52), my + K(1)), (x + K(52), my + K(1))], BLK, K(3))
    elif mouth == 'wob':
        pts = [(x - K(44) + i * K(11), my + math.sin(t * 22 + i) * K(6)) for i in range(9)]
        c.line(pts, BLK, K(8))
    elif mouth == 'smug':
        c.arc(x + K(14), my - K(20), K(40), K(26), 10, 120, BLK, K(9))
    if sweat >= 0:
        sx = x + hw - K(10); sy_ = y - hh + K(80) + sweat * K(160)
        c.poly([(sx, sy_ - K(34)), (sx + K(18), sy_), (sx - K(18), sy_)], fill=(110, 190, 255), ol=BLK, w=K(3))
        c.ell(sx, sy_ + K(2), K(18), fill=(110, 190, 255), ol=BLK, w=K(3))
    if tear:
        for sg in (-1, 1):
            ty = fy + K(10) + ((t * 1.6) % 1) * K(70)
            c.ell(x + sg * K(58), ty, K(11), K(16), fill=(120, 200, 255), ol=BLK, w=K(2))
    if ring:
        for i in range(3):
            u = (t * 3 + i / 3) % 1
            r = K(300) + u * K(120)
            for a0, a1 in ((200, 240), (300, 340), (20, 60), (120, 160)):
                c.arc(x, y, r, r * 1.2, a0, a1, (255, 210, 0), K(9) * (1 - u) + 2)
    for i in range(stars):
        a = t * 5 + i * 2 * math.pi / max(1, stars)
        sx = x + math.cos(a) * K(170); sy2 = y - hh - K(50) + math.sin(a) * K(34)
        c.poly([(sx + math.cos(j * math.pi / 5 - math.pi / 2) * (K(28) if j % 2 == 0 else K(12)), sy2 + math.sin(j * math.pi / 5 - math.pi / 2) * (K(28) if j % 2 == 0 else K(12))) for j in range(10)], fill=(255, 225, 40), ol=BLK, w=K(3))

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

def c1(c, lt, d):
    rays(c, 540, 820, lt * 0.5, (70, 40, 160), (95, 60, 200))
    s = pop(lt, 0.05, 0.35)
    if s > 0:
        surprised = lt < 1.25
        phone(c, 540, 830, k=1.05 * s, t=lt, mouth='o' if surprised else 'grin', look=(0, -0.3) if surprised else (0.3, 0),
              brow=-0.6 if surprised else -0.2, arms=[(540 - 270 * s, 700 - (0 if surprised else 140) * s), (540 + 270 * s, 700 - (0 if surprised else 140) * s)], batt=0.8)
    for i in range(3):
        u = (lt * 0.8 + i / 3) % 1
        c.text('?', (170, 910, 220)[i], (760, 700, 1000)[i] - u * 280, 120, fill=(255, 214, 0), stroke=8, sc=clamp(u * 5) * (1 - u * 0.4), rot_=-15 + i * 15)
    a = pop(lt, 0.6, 0.25)
    if a > 0:
        c.text('VOCÊ', 540, 330, 96, fill=(255, 255, 255), stroke=9, sc=a)
        c.poly([(510, 392), (570, 392), (540, 440)], fill=(255, 214, 0), ol=BLK, w=5)
    c._shake = 6 * clamp(1 - lt / 0.3)

def c2(c, lt, d):
    night_bg(c, lt, window=True, dawn=0.7)
    clk(c, '06:00', lt)
    tk = talking('c2', lt)
    bed(c, lt, shirt=(60, 90, 180), mouth='smile' if lt < 1.4 else 'frown', closed=True, brow=0 if lt < 1.4 else 0.8, bags=True, vein=0 if lt < 2.0 else 0.6 + 0.3 * math.sin(lt * 12))
    if lt < 1.4: zzz(c, lt, 620, 980)
    phone(c, 820, 650, k=0.52, t=lt, talk=tk, mouth='grin', look=(-0.8, 0.6), brow=-0.4, ring=1,
          arms=[(820 - 150, 520 + math.sin(lt * 20) * 20), (820 + 150, 520 - math.sin(lt * 20) * 20)], batt=1.0)
    c._shake = 3

def c3(c, lt, d):
    c.bands(0, H, (255, 205, 150), (255, 160, 120))
    for i in range(6): c.line([(0, 300 + i * 220), (W, 300 + i * 220)], (255, 190, 140), 30)
    ti = wt('c3', 8)
    hit = lt >= ti
    tk = talking('c3', lt)
    sy = 1.0
    if hit: sy = 0.72 + 0.28 * clamp((lt - ti - 0.25) / 0.5)
    if not hit:
        phone(c, 540, 820, k=0.95, t=lt, talk=tk, mouth='grin', look=(0, -0.4), brow=-0.5, blush=True,
              arms=[(270, 640 + math.sin(lt * 6) * 20), (810, 640 - math.sin(lt * 6) * 20)], batt=1.0)
        for i in range(4):
            u = (lt * 0.7 + i / 4) % 1
            hx = 250 + i * 190; hy = 620 - u * 250
            hs = clamp(u * 5) * (1 - u) * 1.3
            if hs > 0:
                c.ell(hx - 18 * hs, hy, 22 * hs, fill=(240, 60, 90)); c.ell(hx + 18 * hs, hy, 22 * hs, fill=(240, 60, 90))
                c.poly([(hx - 40 * hs, hy + 6 * hs), (hx + 40 * hs, hy + 6 * hs), (hx, hy + 48 * hs)], fill=(240, 60, 90))
    else:
        phone(c, 540, 820 + 270 * (1 - sy) * 0.95, k=0.95, t=lt, mouth='wob', closed=lt - ti < 0.5, look=(0, 0), brow=0.6, sy=sy,
              stars=4 if lt - ti > 0.3 else 0, arms=[(300, 900), (780, 900)], batt=1.0, tear=lt - ti > 0.5)
    # the hand
    if ti - 0.35 < lt < ti + 0.55:
        if lt < ti: hy = -260 + (500 - (-260)) * clamp((lt - (ti - 0.35)) / 0.35) ** 2
        elif lt < ti + 0.3: hy = 500
        else: hy = 500 - 900 * clamp((lt - ti - 0.3) / 0.25)
        c.line([(560, hy - 600), (560, hy - 120)], BLK, 150); c.line([(560, hy - 600), (560, hy - 125)], (60, 90, 180), 132)
        bighand(c, 560, hy, math.pi, 1.15)
    if hit:
        burst(c, 790, 420, 'PÁ!', pop(lt, ti, 0.18), size=120)
        c._shake = 16 * clamp(1 - (lt - ti) / 0.45)
    else:
        c._shake = 0

def c4(c, lt, d):
    c.bands(0, H, (20, 24, 50), (40, 30, 70))
    # beams from phone to eyes
    for sg in (-1, 1):
        c.poly([(540 + sg * 52, 600), (540 + sg * 30, 640), (540 + sg * 120, 980), (540 + sg * 20, 980)], fill=(80, 120, 190))
    person(c, 540, 560, k=1.25, body=False, mouth='o', look=(0, 1), brow=-0.3, bags=True, blink=0, t=lt, hair=(60, 38, 28))
    tk = talking('c4', lt)
    phone(c, 540, 1100, k=0.5, t=lt, talk=tk, mouth='grit', look=(0, -1), brow=0.8, sweat=(lt * 1.3) % 1,
          arms=[(540 - 150, 1000), (540 + 150, 1000)], batt=0.6, screen=(150, 210, 255))
    tn = wt('c4', 8)
    h = 9 if lt >= tn else int(clamp((lt - 0.3) / (tn - 0.35)) * 8.99)
    c.rect(40, 880, 300, 1180, fill=(255, 255, 255), ol=BLK, w=7, r=28)
    c.text('TELA', 170, 930, 56, fill=(40, 40, 60))
    c.text(f'{h}H', 170, 1060, 150 if h < 9 else 150 * (1 + 0.25 * clamp(1 - (lt - tn) / 0.2)), fill=(225, 40, 50) if h >= 9 else (40, 40, 60))
    if lt >= tn:
        burst(c, 850, 780, 'NOVE!', pop(lt, tn, 0.2), size=80, r0=140, rot_=8)
        c._shake = 10 * clamp(1 - (lt - tn) / 0.4)
    else:
        c._shake = 0

def c5(c, lt, d):
    c.bands(0, H, (250, 235, 210), (235, 215, 190))
    c.rect(0, 1150, W, H, fill=(190, 150, 110))
    # mom portrait
    c.rect(110, 470, 470, 920, fill=(150, 100, 60), ol=BLK, w=8, r=12)
    c.rect(140, 500, 440, 890, fill=(255, 245, 230))
    person(c, 290, 690, k=0.62, body=False, mouth='frown' if lt > 0.6 else 'flat', look=(1, 0), brow=-0.6, hair=(205, 205, 215), t=lt)
    if lt > 0.6:
        ty = 715 + ((lt * 1.4) % 1) * 70
        c.ell(258, ty, 8, 12, fill=(120, 200, 255), ol=BLK, w=2)
    c.rect(200, 930, 380, 1000, fill=(255, 255, 255), ol=BLK, w=5, r=10)
    c.text('MÃE', 290, 965, 52, fill=(40, 40, 60))
    tk = talking('c5', lt)
    phone(c, 780, 780, k=0.6, t=lt, talk=tk, mouth='smug', look=(-0.9, 0), brow=0.3, halfeye=0.35,
          arms=[(700, 820), (860, 820)], batt=0.6)
    c._shake = 0

def toilet(c, x, y):
    c.rect(x - 150, y - 260, x + 150, y - 70, fill=(250, 250, 255), ol=BLK, w=8, r=20)
    c.rect(x - 40, y - 240, x + 40, y - 215, fill=(200, 200, 210), r=8)
    c.ell(x, y, 210, 90, fill=(250, 250, 255), ol=BLK, w=8)
    c.ell(x, y - 8, 160, 60, fill=(150, 210, 240), ol=BLK, w=5)
    c.poly([(x - 120, y + 50), (x + 120, y + 50), (x + 90, y + 260), (x - 90, y + 260)], fill=(250, 250, 255), ol=BLK, w=8)

def c6(c, lt, d):
    c.d.rectangle([0, 0, W * S, H * S], fill=(200, 232, 245))
    for i in range(0, W, 120): c.line([(i, 0), (i, H)], (170, 210, 228), 5)
    for j in range(0, H, 120): c.line([(0, j), (W, j)], (170, 210, 228), 5)
    c.rect(330, 270, 750, 380, fill=(255, 255, 255), ol=BLK, w=6, r=14)
    c.text('BANHEIRO', 540, 325, 70, fill=(30, 90, 160))
    toilet(c, 540, 1060)
    tk = talking('c6', lt)
    ts = [wt('c6', 4), wt('c6', 5), wt('c6', 6)]
    pk = max([pop(lt, t0, 0.15) * clamp(1 - (lt - t0) / 0.35) for t0 in ts if lt >= t0] + [0])
    px, py = 470, 640
    phone(c, px, py, k=0.55 * (1 + 0.08 * pk), t=lt, talk=tk, mouth='scream', look=(0.4, 1), brow=-0.7, sweat=(lt * 1.8) % 1,
          arms=[(px - 130, py - 160), (px + 130, py - 160)], legs=True, batt=0.6)
    # owner's hand holding phone from the right
    c.line([(W + 40, 820), (px + 120, py + 60)], BLK, 92); c.line([(W + 40, 820), (px + 125, py + 60)], (60, 90, 180), 76)
    c.ell(px + 125, py + 60, 52, 62, fill=SKIN, ol=BLK, w=7)
    for i in range(3): c.line([(px + 80, py + 25 + i * 26), (px + 64, py + 28 + i * 26)], BLK, 5)
    c._shake = 10 * pk

def c7(c, lt, d):
    night_bg(c, lt, window=False, dawn=0.0)
    clk(c, '00:47', lt)
    tf = wt('c7', 5)  # caio
    tc = wt('c7', 9)  # e a culpa
    fallen = lt >= tf
    bed(c, lt, shirt=(60, 90, 180), mouth='o' if not fallen else 'scream', closed=fallen and lt < tc, look=(0, -1), brow=-0.3 if not fallen else 0.8, bags=True, stars=3 if fallen and lt < tc else 0)
    if not fallen:
        wob = math.sin(lt * 30) * 18 * clamp((lt - wt('c7', 3)) / 0.2) if lt > wt('c7', 3) else 0
        px, py = 500 + wob, 690
        c.line([(380, 1240), (px - 120, py + 70)], BLK, 70); c.line([(380, 1240), (px - 120, py + 70)], (60, 90, 180), 56)
        c.line([(620, 1240), (px + 120, py + 70)], BLK, 70); c.line([(620, 1240), (px + 120, py + 70)], (60, 90, 180), 56)
        phone(c, px, py, k=0.42, t=lt, talk=talking('c7', lt), mouth='o', look=(0, 1), brow=-0.5 if lt < wt('c7', 3) else 0.4,
              sweat=(lt * 2) % 1 if lt > wt('c7', 3) else -1, arms=[(px - 160, py + 40), (px + 160, py + 40)], legs=False, batt=0.6)
        for sg in (-1, 1): c.ell(px + sg * 120, py + 70, 40, fill=SKIN, ol=BLK, w=6)
    elif lt < tc:
        u = clamp((lt - tf) / 0.15)
        phone(c, 500, 690 + (1000 - 690) * u, k=0.42, t=lt, mouth='scream', closed=True, brow=0.5, legs=False, arms=[(330, 900), (670, 900)], batt=0.6)
        if u >= 1:
            burst(c, 800, 700, 'TUM!', pop(lt, tf + 0.15, 0.18), size=100, r0=150)
    else:
        s = pop(lt, tc, 0.25)
        phone(c, 780, 700, k=0.5 * max(0.3, s), t=lt, talk=talking('c7', lt), angry=True, look=(-0.8, 0.3),
              arms=[(780 - 90, 790), (780 + 90, 790)], batt=0.6, screen=(255, 150, 140))
        c.ell(470, 1050, 40, 30, fill=(230, 90, 90))
    c._shake = 14 * clamp(1 - (lt - tf - 0.15) / 0.4) if lt >= tf + 0.15 else 0

def c8(c, lt, d):
    tq = wt('c8', 10)  # "aí"
    blink = int(lt * 3) % 2 == 0
    c.bands(0, H, (40, 14, 20), (90, 20, 30))
    c.text('1%', 540, 370, 150, fill=(255, 60, 60) if blink else (150, 30, 35), stroke=10)
    tk = talking('c8', lt)
    ran = lt >= tq
    phone(c, 560, 830, k=0.8, t=lt, talk=tk, mouth='wob', halfeye=0.5 if not ran else 0.0, look=(0, 0) if not ran else (-1, -1),
          brow=0.3 if not ran else 0.9, batt=0.01, screen=(95, 110, 130) if blink else (80, 92, 110),
          arms=[(320, 1020), (800, 1020)] if not ran else [(330, 760), (790, 760)])
    if ran:
        u = clamp((lt - tq) / 0.45)
        px = -250 + (230 + 250) * (1 - (1 - u) ** 2)
        bob = abs(math.sin(lt * 18)) * 20
        hand = (px + 150, 900 - bob)
        person(c, px, 680 - bob, k=0.42, shirt=(60, 90, 180), mouth='scream', look=(1, 0.3), brow=-0.8, bags=True, sweat=(lt * 2.5) % 1,
               hands=[(px - 110, 880 - bob), hand], t=lt)
        plug = (hand[0] + 40, hand[1])
        c.rect(plug[0] - 10, plug[1] - 22, plug[0] + 40, plug[1] + 22, fill=(250, 250, 250), ol=BLK, w=5, r=6)
        c.line([(plug[0] - 10, plug[1]), (plug[0] - 80, plug[1] + 200), (plug[0] - 200, plug[1] + 260)], (250, 250, 250), 12)
        for i in range(3):
            c.line([(px - 210 - i * 40, 640 + i * 70 - bob), (px - 120 - i * 40, 640 + i * 70 - bob)], (255, 255, 255), 8)
        c._shake = 6 * clamp(1 - (lt - tq) / 0.4)
    else:
        c._shake = 0

def c9(c, lt, d):
    rays(c, 540, 760, lt * 0.6, (220, 40, 60), (245, 70, 80))
    tk = talking('c9', lt)
    s = pop(lt, 0.0, 0.3)
    point = (540 + 230, 600 + math.sin(lt * 10) * 25)
    phone(c, 540, 760, k=0.82 * s, t=lt, talk=tk, mouth='grin', angry=lt < 1.8, look=(0, 0.2),
          arms=[(540 - 240 * s, 900), point if s > 0.9 else (540 + 240 * s, 900)], batt=0.6)
    c.text('@papodemundo_', 540, 1150, 92, fill=(255, 255, 255), stroke=9, sc=pop(lt, 0.4, 0.25))
    if lt > 2.55:
        c.text('SEGUE PRA MAIS', 540, 1290, 96, fill=(255, 214, 0), stroke=9, sc=pop(lt, 2.55, 0.25))
    c._shake = 0

SCENES = {'c1': c1, 'c2': c2, 'c3': c3, 'c4': c4, 'c5': c5, 'c6': c6, 'c7': c7, 'c8': c8, 'c9': c9}
CAPTIONED = set(SCENES)

def render(t):
    name, lt, d = scene_at(t)
    c = C((0, 0, 0)); c._shake = 0
    SCENES[name](c, lt, d)
    if name in CAPTIONED and not (name == 'c9' and lt > 3.0): caption(c, name, lt, y=1420)
    z = 1.04 + 0.10 * clamp(1 - lt / 0.2) ** 2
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
            render(float(ts)).save(f'/home/claude/work/v4/still_{ts}.png')
    else:
        fps = 30; n = int(TOTAL * fps)
        import multiprocessing as mp
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/work/v4/silent.mp4'], stdin=subprocess.PIPE)
        chunks = [(i, min(i + 20, n), fps) for i in range(0, n, 20)]
        with mp.Pool(2) as p:
            for res in p.imap(work, chunks):
                for i, b in res: ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
        print('done', n)
