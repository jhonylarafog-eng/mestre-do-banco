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

def brain(c, x, y, k=1.0, t=0, talk=False, look=(0, 0), point=None, closed=False, happy=False, sc=1.0):
    k = k * sc
    if k <= 0.02: return
    y += math.sin(t * 3.2) * 10 * k
    PK = (245, 160, 180); DK = (205, 105, 140)
    for sg in (-1, 1):
        c.line([(x + sg * 45 * k, y + 100 * k), (x + sg * 55 * k, y + 165 * k)], BLK, 12 * k)
        c.ell(x + sg * 64 * k, y + 172 * k, 28 * k, 14 * k, fill=(60, 60, 80), ol=BLK, w=4 * k)
    for sg in (-1, 1):
        sh = (x + sg * 125 * k, y + 20 * k)
        hand = (x + sg * 195 * k, y + 80 * k + math.sin(t * 4 + sg) * 12 * k)
        if point and sg == 1: hand = point
        c.line([sh, hand], BLK, 14 * k)
        c.ell(hand[0], hand[1], 21 * k, fill=PK, ol=BLK, w=4 * k)
    parts = [(x - 65 * k, y - 35 * k, 88 * k, 80 * k), (x + 65 * k, y - 35 * k, 88 * k, 80 * k), (x, y + 20 * k, 135 * k, 100 * k)]
    for (px, py, rx, ry) in parts: c.ell(px, py, rx + 7 * k, ry + 7 * k, fill=BLK)
    for (px, py, rx, ry) in parts: c.ell(px, py, rx, ry, fill=PK)
    c.arc(x - 70 * k, y - 50 * k, 40 * k, 30 * k, 190, 330, DK, 6 * k)
    c.arc(x + 70 * k, y - 50 * k, 40 * k, 30 * k, 210, 350, DK, 6 * k)
    c.arc(x, y - 85 * k, 30 * k, 22 * k, 200, 340, DK, 6 * k)
    c.line([(x, y - 100 * k), (x + 6 * k, y - 40 * k)], DK, 6 * k)
    for sg in (-1, 1):
        ex, ey = x + sg * 44 * k, y + 2 * k
        if closed:
            c.arc(ex, ey - 4 * k, 26 * k, 18 * k, 20, 160, BLK, 7 * k)
        else:
            c.ell(ex, ey, 28 * k, 34 * k, fill=(255, 255, 255), ol=BLK, w=5 * k)
            c.ell(ex + clamp(look[0], -1, 1) * 11 * k, ey + clamp(look[1], -1, 1) * 13 * k, 12 * k, fill=BLK)
            c.line([(ex - sg * 30 * k, ey - 48 * k + (0 if happy else 8 * k)), (ex + sg * 24 * k, ey - 40 * k - (0 if happy else 6 * k) + (0 if happy else 14 * k))], BLK, 9 * k)
    my = y + 62 * k
    if talk:
        ry = (12 + 24 * abs(math.sin(t * 17))) * k
        c.ell(x, my + 6 * k, 44 * k, ry, fill=BLK)
        c.ell(x, my + 6 * k + ry * 0.55, 24 * k, ry * 0.4, fill=(220, 70, 90))
    elif happy:
        c.arc(x, my - 20 * k, 52 * k, 36 * k, 10, 170, BLK, 9 * k)
    else:
        c.arc(x, my - 14 * k, 46 * k, 30 * k, 15, 165, BLK, 8 * k)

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

def card_frame(c, lt, t0, bg):
    sc = pop(lt, t0, 0.3)
    if sc <= 0: return 0
    x0, y0, x1, y1 = 400, 330, 1020, 930
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) / 2 * sc, (y1 - y0) / 2 * sc
    c.rect(cx - w - 12, cy - h - 12, cx + w + 12, cy + h + 12, fill=(250, 250, 250), ol=BLK, w=8, r=44)
    c.rect(cx - w, cy - h, cx + w, cy + h, fill=bg, r=34)
    return sc

def card_class(c, lt, t0):
    sc = card_frame(c, lt, t0, (255, 244, 200))
    if sc < 0.95: return
    c.rect(430, 360, 990, 520, fill=(40, 90, 70), ol=(120, 80, 50), w=10, r=10)
    c.text('2014', 710, 440, 90, fill=(240, 240, 240))
    person(c, 880, 720, k=0.3, shirt=(160, 90, 140), mouth='o', look=(-1, 0), hair=(190, 190, 200), sweat=((lt * 1.5) % 1), t=lt)
    person(c, 560, 780, k=0.28, shirt=(90, 170, 120), mouth='o', look=(1, 0), t=lt)
    for hx in (690, 770):
        person(c, hx, 850, k=0.16, body=False, mouth='scream', closed=True, t=lt)
    u = lt - t0 - 0.35
    if u >= 0:
        s = pop(u, 0, 0.2)
        pts = []
        for i in range(20):
            r = (150 if i % 2 == 0 else 95) * s
            pts.append((640 + r * math.cos(i * math.pi / 10), 600 + r * math.sin(i * math.pi / 10)))
        c.poly(pts, fill=(255, 220, 40), ol=BLK, w=5)
        c.text('MÃE?!', 640, 600, 105, fill=(225, 40, 50), stroke=8, sc=s, rot_=-6)

def card_boleto(c, lt, t0):
    sc = card_frame(c, lt, t0, (225, 235, 255))
    if sc < 0.95: return
    oy = math.sin(lt * 6) * 14
    for sg in (-1, 1):
        f = math.sin(lt * 14) * 0.35
        wing = [(710 + sg * 150, 640 + oy), (710 + sg * 300, 520 + oy - 40 * f * 3), (710 + sg * 270, 600 + oy), (710 + sg * 330, 650 + oy + 20 * f * 3), (710 + sg * 240, 680 + oy), (710 + sg * 270, 740 + oy), (710 + sg * 150, 720 + oy)]
        c.poly(wing, fill=(40, 30, 50), ol=BLK, w=4)
    for i, fx in enumerate((620, 710, 800)):
        fh = 70 + 25 * math.sin(lt * 12 + i * 2)
        c.poly([(fx - 40, 900), (fx - 20, 900 - fh * 0.8), (fx, 900 - fh), (fx + 22, 900 - fh * 0.7), (fx + 42, 900)], fill=(255, 140, 30), ol=BLK, w=4)
        c.poly([(fx - 20, 900), (fx, 900 - fh * 0.55), (fx + 20, 900)], fill=(255, 230, 80))
    c.rect(570, 410 + oy, 850, 870 + oy, fill=(255, 255, 255), ol=BLK, w=7, r=12)
    c.text('BOLETO', 710, 470 + oy, 60, fill=(30, 40, 100))
    for i in range(5): c.rect(600, 520 + oy + i * 28, 820 - (i % 2) * 60, 534 + oy + i * 28, fill=(190, 195, 205))
    for i in range(30): c.line([(605 + i * 7, 790 + oy), (605 + i * 7, 850 + oy)], BLK, 2 + (i % 3))
    c.rect(600, 660 + oy, 820, 760 + oy, ol=(220, 35, 45), w=7, r=10)
    c.text('VENCE\nAMANHÃ', 710, 708 + oy, 56, fill=(220, 35, 45), rot_=-8)
    a = pop(lt - t0, 0.4, 0.2)
    if a > 0: c.text('!', 880, 440, 160, fill=(225, 40, 50), stroke=10, sc=a)

def card_sol(c, lt, t0):
    u = clamp((lt - t0 - 0.2) / 2.3)
    sc = card_frame(c, lt, t0, lerp((140, 200, 255), (10, 10, 40), u))
    if sc < 0.95: return
    if u > 0.45:
        rng = random.Random(9)
        for i in range(22): c.ell(rng.randint(440, 980), rng.randint(370, 880), 3, fill=(255, 255, 220))
    sx, sy = 710, 640
    col = lerp((255, 210, 50), (70, 70, 95), u)
    for i in range(12):
        a = i * math.pi / 6 + lt
        r0, r1 = 160, 160 + 80 * (1 - u)
        if r1 - r0 < 6: continue
        c.line([(sx + r0 * math.cos(a), sy + r0 * math.sin(a)), (sx + r1 * math.cos(a), sy + r1 * math.sin(a))], col, 20)
    c.ell(sx, sy, 150, fill=col, ol=BLK, w=8)
    for sg in (-1, 1):
        c.ell(sx + sg * 55, sy - 25, 24, 30, fill=(255, 255, 255), ol=BLK, w=4)
        c.ell(sx + sg * 55, sy - 18 + 8 * u, 10, fill=BLK)
    if u < 0.4: c.arc(sx, sy + 20, 60, 40, 10, 170, BLK, 9)
    elif u < 0.75: c.line([(sx - 45, sy + 70), (sx + 45, sy + 70)], BLK, 9)
    else: c.arc(sx, sy + 90, 55, 35, 200, 340, BLK, 9)
    if u > 0.6:
        c.line([(sx - 20, sy - 150), (sx + 10, sy - 70), (sx - 15, sy - 10), (sx + 30, sy + 60)], BLK, 5)
    if u > 0.2: c.ell(sx + 118, sy - 70 + (lt * 40) % 40, 11, 16, fill=(110, 190, 255), ol=BLK, w=3)

def card_audio(c, lt, t0):
    sc = card_frame(c, lt, t0, (220, 230, 240))
    if sc < 0.95: return
    c.rect(570, 350, 850, 910, fill=(30, 30, 40), ol=BLK, w=6, r=40)
    c.rect(585, 385, 835, 880, fill=(236, 226, 214), r=24)
    c.rect(585, 385, 835, 455, fill=(7, 94, 84), r=24)
    c.ell(618, 420, 24, fill=(255, 220, 190), ol=BLK, w=3)
    c.text('MARINA', 720, 420, 34, fill=(255, 255, 255))
    c.rect(600, 490, 825, 610, fill=(210, 245, 190), ol=BLK, w=4, r=22)
    c.poly([(625, 530), (625, 570), (660, 550)], fill=(60, 60, 70))
    rng = random.Random(4)
    for i in range(24):
        hh = 8 + rng.randint(0, 26) + 8 * math.sin(lt * 9 + i)
        c.line([(680 + i * 6, 550 - hh), (680 + i * 6, 550 + hh)], (60, 110, 80), 3)
    c.text('4:32', 790, 592, 26, fill=(70, 80, 70))
    if lt - t0 > 0.9:
        c.line([(770, 625), (782, 637), (800, 612)], (40, 140, 240), 5); c.line([(785, 625), (797, 637), (815, 612)], (40, 140, 240), 5)
    if lt - t0 > 1.2:
        c.text('Marina está digitando...', 710, 690, 30, fill=(90, 90, 100))
        for i in range(3): c.ell(650 + i * 40, 750 + abs(math.sin(lt * 7 + i)) * -12, 10, fill=(130, 130, 140))
    if lt - t0 > 1.9:
        person(c, 618, 790, k=0.14, body=False, mouth='frown', brow=1.0, t=lt)
        s = pop(lt - t0, 1.9, 0.2)
        c.text('...', 740, 800, 90, fill=(225, 40, 50), stroke=6, sc=s)

def clk(c, txt, lt): clock(c, txt, lt)

def zzz(c, lt, x0=640, y0=980):
    for i in range(3):
        u = ((lt * 0.7 + i / 3) % 1)
        c.text('Z', x0 + i * 20 + u * 60, y0 - u * 260, 60 + 40 * u, fill=(220, 230, 255), stroke=5, sc=clamp(u * 6) * (1 - u * 0.5))

def c1(c, lt, d):
    night_bg(c, lt, window=True)
    clk(c, '03:00', lt)
    woke = lt >= 2.85
    bed(c, lt, shirt=(60, 90, 180), mouth='smile' if not woke else 'o', closed=not woke, look=(0.8, -0.6), brow=-0.3 if woke else 0, bags=True)
    if not woke: zzz(c, lt)
    if woke:
        s = pop(lt, 2.85, 0.35)
        brain(c, 215, 700, k=0.9, t=lt, talk=False, sc=s, look=(0.6, 0.8))
        if s > 0:
            for i in range(8):
                a = i * math.pi / 4 + lt
                r = 200 * clamp((lt - 2.85) / 0.4)
                c.poly([(215 + r * math.cos(a), 700 + r * math.sin(a) - 18), (215 + r * math.cos(a) + 10, 700 + r * math.sin(a)), (215 + r * math.cos(a), 700 + r * math.sin(a) + 18), (215 + r * math.cos(a) - 10, 700 + r * math.sin(a))], fill=(255, 235, 90))
        c._shake = 8 * clamp(1 - (lt - 2.85) / 0.3)
    else:
        c._shake = 0

def cscene(c, lt, d, name, clock_txt, card, mouth, **kw):
    night_bg(c, lt)
    clk(c, clock_txt, lt)
    card(c, lt, 0.05)
    tk = talking(name, lt)
    point = (360 + math.sin(lt * 5) * 14, 560)
    brain(c, 215, 720, k=0.9, t=lt, talk=tk, point=point, look=(1, -0.2))
    return tk

def c2(c, lt, d):
    cscene(c, lt, d, 'c2', '03:07', card_class, 'o')
    hf = lt >= 4.62
    bed(c, lt, hands_face=1 if hf else 0, shirt=(60, 90, 180), mouth='o' if not hf else 'frown', look=(1, -0.5), brow=-0.4, bags=True, sweat=((lt * 1.2) % 1))
    if lt >= 4.62:
        c._shake = 10 * clamp(1 - (lt - 4.62) / 0.4)

def c3(c, lt, d):
    cscene(c, lt, d, 'c3', '03:41', card_boleto, 'frown')
    bed(c, lt, shirt=(60, 90, 180), mouth='frown', look=(1, -0.5), brow=0.9, bags=True, vein=0.6 + 0.4 * math.sin(lt * 13), blink=0.5 if int(lt * 8) % 4 == 0 else 0)
    c._shake = 3

def c4(c, lt, d):
    cscene(c, lt, d, 'c4', '04:12', card_sol, 'o')
    u = clamp((lt - 0.25) / 2.3)
    bed(c, lt, shirt=(60, 90, 180), mouth='o', look=(0, -1), brow=-0.5, bags=True, sweat=((lt * 0.8) % 1))
    c._shake = 0

def c5(c, lt, d):
    cscene(c, lt, d, 'c5', '04:55', card_audio, 'wob')
    bed(c, lt, shirt=(60, 90, 180), mouth='wob', look=(math.sin(lt * 7), 0.3 * math.sin(lt * 5)), brow=0.6, bags=True, sweat=((lt * 1.6) % 1), blink=0.5 if int(lt * 10) % 7 == 0 else 0)
    c._shake = 3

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

def c6(c, lt, d):
    night_bg(c, lt, window=True, dawn=1.0)
    clk(c, '06:00', lt)
    ring = 1 if lt >= 4.9 else 0
    alarm(c, 880, 800, lt, ring)
    bed(c, lt, shirt=(60, 90, 180), mouth='flat', look=(0, 0), brow=0.3, bags=True, blink=0.6, vein=0.4 * ring * (0.5 + 0.5 * math.sin(lt * 12)))
    s = pop(lt, 0.0, 0.01)
    brain(c, 215, 720, k=0.9, t=lt * 0.4, closed=True)
    zzz(c, lt, 330, 640)
    c._shake = 4 * ring

def c7(c, lt, d):
    night_bg(c, lt, window=True, dawn=1.0)
    clk(c, '06:00', lt)
    alarm(c, 880, 800, lt, 0)
    bed(c, lt, shirt=(60, 90, 180), mouth='flat', look=(0, 0), brow=0.3, bags=True, blink=0.6 if int(lt * 6) % 3 else 0.2, vein=0.7 + 0.3 * math.sin(lt * 12))
    tk = talking('c7', lt)
    brain(c, 215, 720, k=0.95 + 0.04 * math.sin(lt * 9), t=lt * 1.8, talk=tk, happy=True, look=(1, 0.3))
    for i in range(6):
        a = lt * 3 + i * 1.05
        sx, sy = 215 + math.cos(a) * 230, 720 + math.sin(a) * 200
        c.poly([(sx, sy - 22), (sx + 8, sy), (sx, sy + 22), (sx - 8, sy)], fill=(255, 235, 90))
    if lt > 2.1:
        a = clamp((lt - 2.1) / 0.3)
        ov = Image.new('RGB', c.im.size, (12, 8, 24)); c.im = Image.blend(c.im, ov, 0.93 * a); c.d = ImageDraw.Draw(c.im)
        c.text('MARCA QUEM TEM\nESSE CÉREBRO', 540, 700, 130, fill=[(255, 214, 0), (255, 255, 255)], stroke=12, sc=pop(lt, 2.15, 0.25))
        c.text('@papodemundo_', 540, 1060, 96, fill=(255, 255, 255), stroke=9, sc=pop(lt, 2.35, 0.25))
        c.text('SEGUE PRA MAIS', 540, 1190, 84, fill=(255, 214, 0), stroke=8, sc=pop(lt, 2.5, 0.25))
    c._shake = 0

SCENES = {'c1': c1, 'c2': c2, 'c3': c3, 'c4': c4, 'c5': c5, 'c6': c6, 'c7': c7}
CAPTIONED = set(SCENES)

def render(t):
    name, lt, d = scene_at(t)
    c = C((0, 0, 0)); c._shake = 0
    SCENES[name](c, lt, d)
    if name in CAPTIONED and not (name == 'c7' and lt > 2.1): caption(c, name, lt, y=1420)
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
            render(float(ts)).save(f'/home/claude/work/v3/still_{ts}.png')
    else:
        fps = 30; n = int(TOTAL * fps)
        import multiprocessing as mp
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/work/v3/silent.mp4'], stdin=subprocess.PIPE)
        chunks = [(i, min(i + 20, n), fps) for i in range(0, n, 20)]
        with mp.Pool(2) as p:
            for res in p.imap(work, chunks):
                for i, b in res: ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
        print('done', n)
