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
           vein=0, hands=None, pj=False, blink=0, bags=False, body=True, tilt=0, hair=(60, 38, 28), stars=0, t=0, longhair=None, apron=False, lashes=False, talk=False):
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
        if apron:
            c.rect(cx - K(120), cy + K(250), cx + K(120), cy + K(640), fill=(255, 255, 255), ol=BLK, w=K(5), r=K(30))
            c.rect(cx - K(70), cy + K(400), cx + K(70), cy + K(490), fill=(255, 120, 140), ol=BLK, w=K(4), r=K(12))
            c.line([(cx - K(120), cy + K(250)), (cx - K(60), cy + K(170))], (255, 255, 255), K(14))
            c.line([(cx + K(120), cy + K(250)), (cx + K(60), cy + K(170))], (255, 255, 255), K(14))
    if longhair:
        c.ell(cx, cy - K(10), K(162), K(150), fill=longhair, ol=BLK, w=K(7))
        for sg in (-1, 1):
            c.rect(min(cx + sg * K(58), cx + sg * K(172)), cy - K(40), max(cx + sg * K(58), cx + sg * K(172)), cy + K(235), fill=longhair, ol=BLK, w=K(7), r=K(45))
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
            if lashes:
                for j in range(3):
                    a = math.radians(200 + j * 25) if sgn < 0 else math.radians(340 - j * 25)
                    c.line([(ex + math.cos(a) * K(33), ey + math.sin(a) * K(38)), (ex + math.cos(a) * K(50), ey + math.sin(a) * K(54))], BLK, K(6))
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
    if talk:
        ry = K(10) + K(24) * abs(math.sin(t * 16))
        c.ell(cx, my + K(4), K(36), ry, fill=(70, 20, 30), ol=BLK, w=K(5))
        c.ell(cx, my + K(4) + ry * 0.45, K(20), ry * 0.4, fill=(235, 100, 120))
    elif mouth == 'flat': c.line([(cx - K(34), my), (cx + K(34), my)], BLK, K(8))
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
    elif mouth == 'smirk':
        c.arc(cx + K(14), my - K(16), K(36), K(22), 20, 150, BLK, K(8))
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
        if len(cur) >= 3 or sum(len(x[0]) for x in cur) >= 14 or w[0].rstrip().endswith(('.', '!', '?', ',', '...')):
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
def bubble_icon(c, x, y, txt, sc, col=(255, 255, 255), tcol=(40, 40, 60), w=300, h=110, size=58):
    if sc <= 0: return
    c.rect(x - w / 2 * sc, y - h / 2 * sc, x + w / 2 * sc, y + h / 2 * sc, fill=col, ol=BLK, w=6, r=30 * sc)
    c.poly([(x - 30 * sc, y + h / 2 * sc - 4), (x + 10 * sc, y + h / 2 * sc - 4), (x - 40 * sc, y + h / 2 * sc + 40 * sc)], fill=col, ol=BLK, w=5)
    c.poly([(x - 26 * sc, y + h / 2 * sc - 8), (x + 6 * sc, y + h / 2 * sc - 8), (x - 34 * sc, y + h / 2 * sc + 30 * sc)], fill=col)
    c.text(txt, x, y, size, fill=tcol, sc=sc)
def circle_mark(c, x, y, rx, ry, u):
    if u <= 0: return
    c.arc(x, y, rx, ry, -90, -90 + 360 * clamp(u), (235, 30, 40), 12)

def qmarks(c, lt, xs, ys, size=110, col=(255, 255, 255)):
    for i in range(len(xs)):
        u = (lt * 0.8 + i / len(xs)) % 1
        c.text('?', xs[i], ys[i] - u * 220, size, fill=col, stroke=8, sc=clamp(u * 5) * (1 - u * 0.4), rot_=-15 + i * 15)


# ---------------- video 7: você é a geladeira às 3 da manhã ----------------
FW = (238, 243, 250); FS = (190, 202, 220); FD = (140, 152, 175)
PJ = (130, 96, 205)
FLOOR_Y = 1100

def wt(name, i):
    return caption_words(name)[i][1]

def kitchen_night(c, lit=1.0):
    wall0 = lerp((20, 24, 60), (255, 244, 208), lit); wall1 = lerp((30, 34, 78), (250, 226, 180), lit)
    c.bands(0, FLOOR_Y, wall0, wall1)
    for i in range(0, W, 120): c.line([(i, 420), (i, FLOOR_Y)], lerp(wall1, (0, 0, 0), 0.12), 4)
    for j in range(420, FLOOR_Y, 120): c.line([(0, j), (W, j)], lerp(wall1, (0, 0, 0), 0.12), 4)
    # janela com lua
    c.rect(50, 440, 330, 760, fill=lerp((25, 35, 95), (170, 215, 255), lit), ol=(110, 80, 55), w=14, r=10)
    if lit < 0.6:
        c.ell(190, 560, 64, fill=(255, 248, 200)); c.ell(214, 545, 56, fill=(25, 35, 95))
        for (sx, sy) in ((100, 500), (280, 520), (250, 700), (120, 690)): c.ell(sx, sy, 4, fill=(255, 255, 225))
    c.line([(190, 440), (190, 760)], (110, 80, 55), 8)
    c.line([(50, 600), (330, 600)], (110, 80, 55), 8)
    fl = lerp((40, 40, 70), (190, 140, 100), lit)
    c.rect(0, FLOOR_Y, W, H, fill=fl)
    for j in range(8): c.line([(0, FLOOR_Y + 40 + j * 80), (W, FLOOR_Y + 40 + j * 80)], lerp(fl, (0, 0, 0), 0.2), 5)
    c.rect(0, FLOOR_Y - 20, W, FLOOR_Y + 6, fill=lerp((110, 115, 150), (255, 255, 255), lit), ol=BLK, w=4)

def lightcone(c, fx, fy0, fy1, amt=0.30):
    c.poly([(fx, fy0), (-120, fy0 - 380), (-120, fy1 + 520), (fx, fy1)], fill=(255, 251, 196))

def egg_carton(c, x, y, s=1.0):
    for i in range(6):
        ex = x + (i % 3 - 1) * 62 * s; ey = y - 78 * s - (i // 3) * 46 * s
        c.ell(ex, ey, 27 * s, 34 * s, fill=(255, 250, 235), ol=BLK, w=3 * s)
    c.rect(x - 105 * s, y - 62 * s, x + 105 * s, y, fill=(196, 170, 125), ol=BLK, w=5 * s, r=10 * s)
    c.rect(x - 105 * s, y - 62 * s, x + 105 * s, y - 48 * s, fill=(172, 146, 104), r=6 * s)

def ketchup(c, x, y, s=1.0):
    c.rect(x - 42 * s, y - 150 * s, x + 42 * s, y, fill=(222, 38, 40), ol=BLK, w=5 * s, r=22 * s)
    c.rect(x - 16 * s, y - 188 * s, x + 16 * s, y - 148 * s, fill=(250, 250, 250), ol=BLK, w=4 * s, r=6 * s)
    c.rect(x - 28 * s, y - 112 * s, x + 28 * s, y - 52 * s, fill=(255, 250, 235), ol=BLK, w=3 * s, r=8 * s)
    c.ell(x, y - 82 * s, 15 * s, fill=(222, 38, 40))

def milk(c, x, y, s=1.0):
    c.rect(x - 46 * s, y - 150 * s, x + 46 * s, y, fill=(250, 250, 255), ol=BLK, w=5 * s, r=8 * s)
    c.poly([(x - 46 * s, y - 150 * s), (x - 24 * s, y - 188 * s), (x + 24 * s, y - 188 * s), (x + 46 * s, y - 150 * s)], fill=(70, 130, 230), ol=BLK, w=5 * s)
    c.rect(x - 46 * s, y - 112 * s, x + 46 * s, y - 62 * s, fill=(70, 130, 230))

def carrot(c, x, y, s=1.0, t=0, tear=False, sad=True):
    for i, a in enumerate((-0.45, 0.0, 0.45)):
        pts = rot([(0, 0), (-14 * s, -70 * s), (0, -110 * s), (14 * s, -70 * s)], a, x, y - 190 * s)
        c.poly(pts, fill=(60, 170, 80), ol=BLK, w=3 * s)
    c.poly(rell(x, y - 100 * s, 52 * s, 100 * s, 0, n=24), fill=(255, 140, 30), ol=BLK, w=5 * s)
    c.poly([(x - 50 * s, y - 70 * s), (x + 50 * s, y - 70 * s), (x, y + 12 * s)], fill=(255, 140, 30))
    c.line([(x - 50 * s, y - 70 * s), (x, y + 12 * s), (x + 50 * s, y - 70 * s)], BLK, 5 * s)
    for sg in (-1, 1):
        ex = x + sg * 20 * s; ey = y - 128 * s
        c.ell(ex, ey, 13 * s, 15 * s, fill=(255, 255, 255), ol=BLK, w=3 * s)
        c.ell(ex, ey + 4 * s, 6 * s, fill=BLK)
        c.line([(ex - sg * 14 * s, ey - 26 * s + 0 * s), (ex + sg * 12 * s, ey - 16 * s)] if False else [(ex + sg * 14 * s, ey - 28 * s), (ex - sg * 12 * s, ey - 18 * s)], BLK, 4 * s)
    c.arc(x, y - 78 * s, 20 * s, 14 * s, 200, 340, BLK, 5 * s)
    if tear:
        u = (t * 1.4) % 1
        c.ell(x + 26 * s, y - 112 * s + u * 60 * s, 8 * s, 12 * s, fill=(110, 190, 255), ol=BLK, w=2 * s)

def fridge(c, cx, cy, k=1.0, t=0, eyes='open', mouth='flat', look=(0, 0), brow=0.0, talk=False, op=0.0,
           arms=None, sweat=-1, bags=False, blush=False, vein=False, lid=0.0, items=True, tag=None):
    """cy = centro do corpo; corpo 360 x 800 (k=1)."""
    K = lambda v: v * k
    y0 = cy - K(400); y1 = cy + K(400)
    # sombra e pés
    c.ell(cx, y1 + K(22), K(215), K(26), fill=(0, 0, 0) if False else (22, 22, 40))
    for sg in (-1, 1): c.rect(cx + sg * K(120) - K(30), y1, cx + sg * K(120) + K(30), y1 + K(18), fill=FD, ol=BLK, w=K(4), r=K(6))
    # braços (atrás do corpo, saem dos lados)
    if arms is None: arms = [(-225, 150), (225, 150)]
    def draw_arms():
        for sg, hnd in ((-1, arms[0]), (1, arms[1])):
            sh = (cx + sg * K(176), cy - K(70)); hp = (cx + K(hnd[0]), cy + K(hnd[1]))
            c.line([sh, hp], BLK, K(46)); c.line([sh, hp], FW, K(32))
            c.ell(hp[0], hp[1], K(36), fill=(255, 255, 255), ol=BLK, w=K(5))
    # corpo
    c.rect(cx - K(180), y0, cx + K(180), y1, fill=FW, ol=BLK, w=K(8), r=K(46))
    c.rect(cx - K(170), y0 + K(10), cx - K(150), y1 - K(10), fill=(255, 255, 255), r=K(8))
    c.line([(cx - K(178), y0 + K(292)), (cx + K(178), y0 + K(292))], BLK, K(9))
    # porta de baixo aberta -> interior
    if op > 0.02:
        ix0, iy0, ix1, iy1 = cx - K(166), y0 + K(304), cx + K(166), y1 - K(14)
        c.rect(ix0, iy0, ix1, iy1, fill=(255, 250, 215), ol=BLK, w=K(5), r=K(14))
        for fr in (0.36, 0.68):
            yy = iy0 + (iy1 - iy0) * fr
            c.rect(ix0 + K(6), yy, ix1 - K(6), yy + K(12), fill=(170, 220, 245), ol=BLK, w=K(3))
        if items:
            sy = [iy0 + (iy1 - iy0) * 0.36, iy0 + (iy1 - iy0) * 0.68, iy1 - K(8)]
            egg_carton(c, cx - K(70), sy[0], K(0.55)); milk(c, cx + K(95), sy[0], K(0.5))
            ketchup(c, cx - K(80), sy[1], K(0.5)); carrot(c, cx + K(60), sy[2] - K(6), K(0.5), t, tear=True)
        # porta aberta (trapézio à esquerda)
        w_ = K(120) * op
        c.poly([(cx - K(180), y0 + K(300)), (cx - K(180) - w_, y0 + K(272)), (cx - K(180) - w_, y1 + K(8)), (cx - K(180), y1 - K(6))], fill=FS, ol=BLK, w=K(6))
        c.line([(cx - K(196) - w_ * 0.6, y0 + K(420)), (cx - K(196) - w_ * 0.6, y0 + K(560))], FD, K(14))
    else:
        c.rect(cx + K(118), y0 + K(120), cx + K(142), y0 + K(236), fill=FD, ol=BLK, w=K(4), r=K(10))
        c.rect(cx + K(118), y0 + K(320), cx + K(142), y0 + K(470), fill=FD, ol=BLK, w=K(4), r=K(10))
        c.line([(cx - K(150), y0 + K(380)), (cx - K(40), y0 + K(380))], (225, 232, 245), K(10))
    draw_arms()
    # rosto na porta do freezer
    fy = y0 + K(142)
    for sg in (-1, 1):
        ex = cx + sg * K(64); ey = fy - K(14)
        if eyes == 'closed':
            c.arc(ex, ey - K(4), K(34), K(24), 20, 160, BLK, K(9))
        else:
            rx, ry = K(40), K(46) if eyes != 'wide' else K(54)
            c.ell(ex, ey, rx, ry, fill=(255, 255, 255), ol=BLK, w=K(6))
            lx = clamp(look[0], -1, 1) * K(16); ly = clamp(look[1], -1, 1) * K(18)
            c.ell(ex + lx, ey + ly, K(19), fill=BLK); c.ell(ex + lx + K(5), ey + ly - K(6), K(6), fill=(255, 255, 255))
            ll = lid + (0.3 if eyes == 'angry' else 0)
            if ll > 0:
                c.rect(ex - rx - K(3), ey - ry - K(3), ex + rx + K(3), ey - ry + 2 * ry * clamp(ll), fill=FW)
                c.line([(ex - rx, ey - ry + 2 * ry * clamp(ll)), (ex + rx, ey - ry + 2 * ry * clamp(ll))], BLK, K(6))
        if bags: c.arc(ex, ey + K(52), K(38), K(14), 10, 170, (150, 100, 150), K(8))
        by_ = ey - K(70)
        inner = (ex - sg * K(30), by_ + brow * K(20)); outer = (ex + sg * K(36), by_ - brow * K(12))
        c.line([inner, outer], BLK, K(10))
    if blush:
        for sg in (-1, 1): c.ell(cx + sg * K(110), fy + K(50), K(24), K(14), fill=(255, 150, 160))
    my = fy + K(78)
    if talk:
        ry = K(10) + K(26) * abs(math.sin(t * 16))
        c.ell(cx, my + K(6), K(40), ry, fill=(70, 20, 30), ol=BLK, w=K(5))
        c.ell(cx, my + K(6) + ry * 0.45, K(22), ry * 0.4, fill=(235, 100, 120))
    elif mouth in ('flat', None): c.line([(cx - K(36), my), (cx + K(36), my)], BLK, K(9))
    elif mouth == 'smile': c.arc(cx, my - K(24), K(44), K(32), 15, 165, BLK, K(9))
    elif mouth == 'frown': c.arc(cx, my + K(28), K(42), K(28), 200, 340, BLK, K(9))
    elif mouth == 'o': c.ell(cx, my + K(6), K(20), K(26), fill=BLK)
    elif mouth == 'grit':
        c.rect(cx - K(52), my - K(14), cx + K(52), my + K(24), fill=(255, 255, 255), ol=BLK, w=K(6), r=K(8))
        for i in range(-2, 3): c.line([(cx + i * K(21), my - K(14)), (cx + i * K(21), my + K(24))], BLK, K(3))
    elif mouth == 'wob':
        pts = [(cx - K(40) + i * K(10), my + math.sin(t * 20 + i) * K(5)) for i in range(9)]
        c.line(pts, BLK, K(9))
    elif mouth == 'smirk': c.arc(cx + K(16), my - K(16), K(38), K(22), 20, 150, BLK, K(9))
    if sweat >= 0:
        sx = cx + K(120); sy = y0 + K(30) + sweat * K(150)
        c.poly([(sx, sy - K(34)), (sx + K(18), sy), (sx - K(18), sy)], fill=(110, 190, 255), ol=BLK, w=K(3))
        c.ell(sx, sy + K(2), K(18), fill=(110, 190, 255), ol=BLK, w=K(3))
    if vein:
        vx = cx - K(120); vy = fy - K(80); v = K(24)
        for (a, b, c2, d2) in ((-v, -v * .35, v, -v * .35), (-v, v * .35, v, v * .35), (-v * .35, -v, -v * .35, v), (v * .35, -v, v * .35, v)):
            c.line([(vx + a, vy + b), (vx + c2, vy + d2)], (225, 30, 40), K(7))
    return y0

def pjperson(c, x, k, lt, floor=FLOOR_Y, **kw):
    cy = floor - 650 * k
    kw.setdefault('shirt', PJ)
    person(c, x, cy, k=k, pj=True, bags=True, t=lt, **kw)
    return cy

# ---- cenas
def c1(c, lt, d):
    rays(c, 540, 760, lt * 0.6, (60, 70, 190), (90, 100, 225))
    s = pop(lt, 0.05, 0.35)
    ts = wt('c1', 5)
    if s > 0:
        k = 1.0 * s
        lid = 0 if lt < ts else clamp((lt - ts) / 0.9) * 0.55
        fridge(c, 540, 870, k, lt, eyes='open', mouth='smile' if lt < ts else 'flat', lid=lid,
               look=(math.sin(lt * 3) * 0.6, 0.2), bags=lt > ts + 0.4, blush=lt < ts,
               arms=[(-225 - 20 * math.sin(lt * 9), 120 + 20 * math.sin(lt * 9)), (225 + 20 * math.sin(lt * 9), 120 - 20 * math.sin(lt * 9))] if lt < ts else None)
        if lt < ts:
            for i in range(4): sparkle(c, 540 + (-300, 310, 330, -260)[i], 760 + (-120, -60, 180, 140)[i], pop(lt, 0.3 + i * 0.07, 0.2) * (0.9 + 0.3 * math.sin(lt * 12 + i)))
    c.text('VOCÊ É A GELADEIRA', 540, 330, 88, fill=(255, 214, 0), stroke=10, sc=pop(lt, 0.25, 0.25))
    if lt > ts + 0.7: zzz(c, lt, x0=770, y0=760)
    sh = 6 * clamp(1 - lt / 0.3)
    if lt >= ts: sh = max(sh, 8 * clamp(1 - (lt - ts) / 0.3))
    c._shake = sh

def c2(c, lt, d):
    tw = 0.45
    lit = 0 if lt < tw else clamp((lt - tw) / 0.12)
    kitchen_night(c, lit)
    clk2(c, '03:00', lt)
    awake = lt >= tw
    fk = 0.85; fx = 770; fcy = FLOOR_Y - 12 * fk - 400 * fk
    fridge(c, fx, fcy, fk, lt, eyes='open' if awake else 'closed', mouth=None if awake else 'o', talk=talking('c2', lt), brow=0.9 if awake else 0,
           lid=0.25 if awake else 0, bags=True, vein=awake and lt > 1.3, look=(-0.6, 0.2),
           sweat=-1)
    if not awake: zzz(c, lt, x0=760, y0=470)
    px = -140 + 390 * clamp(lt / 0.55) ** 0.8
    pjperson(c, px, 0.62, lt, mouth='smirk', brow=-0.3, look=(1, 0.1), closed=False)
    if awake:
        c.text('CLIC!', 330, 560, 80, fill=(255, 230, 60), stroke=9, sc=pop(lt, tw, 0.2) * (1 if lt < tw + 0.7 else 0), rot_=-10)
    c._shake = 10 * clamp(1 - (lt - tw) / 0.3) if awake else 0

def c3(c, lt, d):
    kitchen_night(c, 1.0)
    clk2(c, '03:01', lt)
    fk = 0.85; fx = 770; fcy = FLOOR_Y - 12 * fk - 400 * fk
    td = 1.95
    op = clamp((lt - td) / 0.35)
    if op > 0: lightcone(c, fx - 150 * fk, fcy - 100, fcy + 380 * fk, 0.35 * op)
    fridge(c, fx, fcy, fk, lt, eyes='open', mouth='flat', lid=0.5, look=(-1, 0.3), bags=True, op=op,
           sweat=(lt * 1.2) % 1 if lt > 0.6 else -1, arms=[(-240, 70), (225, 150)])
    k = 0.62; px = 250 + 40 * clamp(lt / d)
    cy = FLOOR_Y - 650 * k
    reach = clamp((lt - 1.4) / 0.5)
    hand = (px + 230 * k + (500 - px - 230 * k) * reach, cy + 480 * k + (880 - cy - 480 * k) * reach)
    pjperson(c, px, k, lt, talk=talking('c3', lt), mouth='smirk', brow=-0.5, look=(1, 0.3), hands=[(px - 230 * k, cy + 480 * k), hand])
    c._shake = 8 * clamp(1 - (lt - td) / 0.25) if lt >= td else 0

def tally(c, n, x0=60, y0=430, x1=440, y1=600):
    c.rect(x0, y0, x1, y1, fill=(255, 255, 255), ol=BLK, w=6, r=14)
    c.text('VISITAS', (x0 + x1) / 2, y0 + 30, 40, fill=(30, 60, 150))
    for g in range(4):
        gx = x0 + 44 + g * 84
        for j in range(5):
            if g * 5 + j >= n: break
            if j < 4: c.line([(gx + j * 14, y0 + 62), (gx + j * 14, y1 - 26)], BLK, 6)
            else: c.line([(gx - 8, y1 - 34), (gx + 66, y0 + 70)], (225, 40, 50), 6)

def c4(c, lt, d):
    kitchen_night(c, 1.0)
    clk2(c, '03:10', lt)
    fk = 0.85; fx = 770; fcy = FLOOR_Y - 12 * fk - 400 * fk
    lightcone(c, fx - 150 * fk, fcy - 100, fcy + 380 * fk, 0.32)
    tm = wt('c4', 1)
    fridge(c, fx, fcy, fk, lt, eyes='angry', mouth='grit' if not talking('c4', lt) else None, talk=talking('c4', lt), brow=1.0, bags=True,
           vein=True, op=1.0, look=(-0.8, 0.2), arms=[(-250, 290), (250, 290)])
    tally(c, 17 if lt > wt('c4', 3) else 12 + int(clamp(lt / 1.2) * 5))
    k = 0.62; px = 290; cy = FLOOR_Y - 650 * k
    pjperson(c, px, k, lt, mouth='o', brow=-0.8, look=(1, 0.4), sweat=(lt * 1.6) % 1,
             hands=[(px - 230 * k, cy + 480 * k), (px + 150 * k, cy + 420 * k)])
    if lt >= tm: burst(c, 330, 880, 'NADA MUDOU!', pop(lt, tm, 0.18), size=52, r0=180, rot_=-8)
    sh = 0
    for tt_ in (0.0, tm): sh = max(sh, 9 * clamp(1 - (lt - tt_) / 0.3) if lt >= tt_ else 0)
    c._shake = sh

def pizza(c, x, y, r, ang=0.0):
    c.ell(x, y, r, fill=(236, 180, 84), ol=BLK, w=6)
    c.ell(x, y, r * 0.84, fill=(255, 212, 96))
    for i, (dx, dy) in enumerate(((0.35, -0.25), (-0.4, -0.1), (0.1, 0.4), (-0.15, -0.5), (0.5, 0.25), (-0.5, 0.35))):
        px, py = rot([(dx * r, dy * r)], ang, x, y)[0]
        c.ell(px, py, r * 0.15, fill=(205, 52, 52), ol=BLK, w=2)
    c.line(rot([(0, -r * 0.84), (0, r * 0.84)], ang, x, y), (230, 160, 60), 4)

def c5(c, lt, d):
    rays(c, 540, 700, lt * 0.8, (255, 170, 50), (255, 205, 90))
    tp = wt('c5', 4)
    k = 0.85; px = 360; cy = 780 - 0
    person(c, px, cy, k=k, pj=True, bags=True, shirt=PJ, t=lt, talk=talking('c5', lt), mouth='smile', brow=-0.9, look=(0.7, -0.8),
           hands=[(px - 230 * k, cy + 480 * k), (px + 230 * k, cy + 480 * k)])
    for i, (bx, by, r) in enumerate(((520, 720, 16), (565, 680, 22), (615, 640, 30))): c.ell(bx, by, r, fill=(255, 255, 255), ol=BLK, w=4)
    sc = pop(lt, 0.9, 0.3)
    if sc > 0:
        c.ell(810, 520, 215 * sc, 165 * sc, fill=(255, 255, 255), ol=BLK, w=7)
        pizza(c, 810, 520, 130 * sc, lt * 0.8)
    if lt >= tp:
        for i in range(5): sparkle(c, 810 + (-210, 190, 230, -120, 30)[i], 520 + (-60, -90, 90, 140, -190)[i], pop(lt, tp + i * 0.06, 0.2) * (0.9 + 0.3 * math.sin(lt * 12 + i)))
    fridge(c, 935, 1060, 0.52, lt, eyes='open', mouth='flat', lid=0.55, look=(-1, 0.1), bags=True, arms=[(-215, 160), (215, 160)])
    c._shake = 0
    c._zoom = 0.03 * clamp(lt / d)

def wand(c, x0, y0, x1, y1):
    c.line([(x0, y0), (x1, y1)], BLK, 20); c.line([(x0, y0), (x1, y1)], (60, 40, 80), 12)
    c.line([(x1 - 30, y1 + 30), (x1, y1)], (255, 255, 255), 14)
    sparkle(c, x1 + 15, y1 - 15, 1.1)

def c6(c, lt, d):
    rays(c, 540, 760, lt * 0.7, (205, 55, 70), (230, 90, 100))
    s = pop(lt, 0.0, 0.3)
    tg = wt('c6', 2); tm = wt('c6', 5)
    k = 1.0 * s
    arms = [(-225, 120), (225, 120)]
    if lt >= tg: arms = [(-225, 120), (70, -10 + 5 * math.sin(lt * 14))]
    if lt >= tm: arms = [(-300, -50 + 14 * math.sin(lt * 14)), (300, -50 - 14 * math.sin(lt * 14))]
    fridge(c, 480, 880, k, lt, eyes='angry', talk=talking('c6', lt), mouth='grit', brow=1.0, bags=True, arms=arms, look=(0.6, 0))
    if lt >= tm:
        sc = pop(lt, tm, 0.2)
        wand(c, 790 + (1 - sc) * 60, 520, 930, 380)
        a = 0.0
        c.line([(790, 360), (940, 540)], (235, 30, 40), 24 * sc); c.line([(940, 360), (790, 540)], (235, 30, 40), 24 * sc)
    c.text('SOU GELADEIRA!', 540, 310, 84, fill=(255, 255, 255), stroke=10, sc=pop(lt, 0.15, 0.25)) if lt >= 0.15 else None
    sh = 0
    for tt_ in (0.0, tg, tm):
        if lt >= tt_: sh = max(sh, 9 * clamp(1 - (lt - tt_) / 0.3))
    c._shake = sh

def c7(c, lt, d):
    c.rect(0, 0, W, H, fill=(16, 20, 50))
    c.rect(70, 360, 1010, 1300, fill=(255, 250, 215), ol=BLK, w=10, r=36)
    c.rect(70, 360, 1010, 400, fill=(255, 255, 255), r=0)
    for yy in (700, 1000): c.rect(90, yy, 990, yy + 22, fill=(170, 220, 245), ol=BLK, w=5)
    c.text('DENTRO DA GELADEIRA', 540, 305, 70, fill=(255, 214, 0), stroke=9, sc=pop(lt, 0.0, 0.25))
    c.ell(540, 400, 120, 30, fill=(255, 255, 240))
    t1 = wt('c7', 1); t2 = wt('c7', 2); t3 = wt('c7', 5); t4 = wt('c7', 6)
    s1 = pop(lt, t1, 0.22)
    if s1 > 0: egg_carton(c, 300, 700, 1.7 * s1)
    s2 = pop(lt, t2, 0.22)
    if s2 > 0: ketchup(c, 760, 1000, 1.7 * s2)
    s3 = pop(lt, t3, 0.25)
    if s3 > 0:
        carrot(c, 540, 1300 - 5, 1.9 * s3, lt, tear=lt >= t4)
        if lt >= t4:
            for i in range(3):
                u = (lt * 1.1 + i / 3) % 1
                c.text('.', 700 + i * 20, 1160 - u * 80, 60, fill=(110, 190, 255), sc=1 - u)
    # lâmpada solitária e teia
    c.ell(130, 440, 12, fill=(255, 240, 150))
    sh = 0
    for tt_ in (t1, t2, t3):
        if lt >= tt_: sh = max(sh, 8 * clamp(1 - (lt - tt_) / 0.25))
    c._shake = sh

def c8(c, lt, d):
    kitchen_night(c, 1.0)
    clk2(c, '03:11' if lt < 1.9 else '03:12', lt)
    fk = 0.85; fx = 770; fcy = FLOOR_Y - 12 * fk - 400 * fk
    tl = wt('c8', 9); to = tl + 0.45
    op = clamp((lt - to) / 0.3)
    if op > 0: lightcone(c, fx - 150 * fk, fcy - 100, fcy + 380 * fk, 0.35 * op)
    fridge(c, fx, fcy, fk, lt, eyes='open', mouth='flat', lid=0.5, look=(-1, 0.4 * math.sin(lt * 4)), bags=True, op=op,
           vein=lt > tl, sweat=-1, arms=[(-225, 330), (225, 330)] if lt < tl else [(-250, 290), (225, 290)])
    k = 0.62; px = 250 + 60 * clamp(lt / d); cy = FLOOR_Y - 650 * k
    pjperson(c, px, k, lt, talk=talking('c8', lt), mouth='smirk', brow=-0.2, look=(math.sin(lt * 5) * 0.8, -0.2),
             hands=[(px - 100 * k, cy + 330 * k), (px + 100 * k, cy + 330 * k)])
    if lt >= tl: burst(c, 330, 800, 'MENTIRA!', pop(lt, tl, 0.18), size=62, r0=170, rot_=-8)
    c._shake = 10 * clamp(1 - (lt - tl) / 0.3) if lt >= tl else 0

def counter(c, n, lt):
    c.rect(280, 265, 800, 390, fill=(14, 14, 20), ol=(255, 255, 255), w=6, r=22)
    c.text(f'ABRIU {n}X', 540, 330, 84, fill=(255, 70, 70) if int(lt * 3) % 2 == 0 else (255, 150, 90))

def c9(c, lt, d):
    flick = int(lt * 7) % 2
    kitchen_night(c, 0.35 if flick else 0.9)
    n = 17 + int(clamp(lt / 2.6) * 17)
    counter(c, n, lt)
    op = 0.5 + 0.5 * math.sin(lt * 17)
    tp = wt('c9', 0)
    fridge(c, 540, 810, 1.0, lt, eyes='angry', lid=0.3, talk=talking('c9', lt), mouth='grit', brow=1.0, bags=True,
           sweat=(lt * 1.5) % 1, vein=True, op=clamp(op, 0, 1), items=True,
           arms=[(-330, -190 + 12 * math.sin(lt * 14)), (330, -190 - 12 * math.sin(lt * 14))], look=(0.4, 0.2))
    if lt >= tp: burst(c, 200, 600, 'PARA!', pop(lt, tp, 0.18), size=70, r0=150, rot_=-8)
    c._shake = 5 + 8 * clamp(1 - lt / 0.3)

def c10(c, lt, d):
    rays(c, 540, 700, lt * 0.6, (230, 50, 90), (250, 90, 120))
    s = pop(lt, 0.0, 0.3)
    if s > 0:
        k = 0.55 * s
        fridge(c, 290, 800, k * 1.25, lt, eyes='closed', mouth='smile', blush=True, bags=False, arms=[(-225, 150), (225, 150)])
        pk = 0.62 * s; pxx = 800; cy = 700
        person(c, pxx, cy, k=pk, pj=True, bags=True, shirt=PJ, t=lt, mouth='forced', brow=-0.7, look=(-0.6, 0.2),
               hands=[(pxx - 230 * pk, cy + 480 * pk), (pxx + 230 * pk, cy + 480 * pk)])
    c.text('MARCA ELE!', 540, 330, 96, fill=(255, 214, 0), stroke=10, sc=pop(lt, 0.2, 0.25))
    c.text('@papodemundo_', 540, 1120, 92, fill=(255, 255, 255), stroke=9, sc=pop(lt, 0.5, 0.25))
    if lt > 1.5: c.text('SEGUE PRA MAIS', 540, 1250, 90, fill=(255, 214, 0), stroke=9, sc=pop(lt, 1.5, 0.25))
    c._shake = 0

SCENES = {'c1': c1, 'c2': c2, 'c3': c3, 'c4': c4, 'c5': c5, 'c6': c6, 'c7': c7, 'c8': c8, 'c9': c9, 'c10': c10}
CAPTIONED = set(SCENES)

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
            render(float(ts)).save(f'/home/claude/work/v7/still_{ts}.png')
    else:
        fps = 30; n = int(TOTAL * fps)
        import multiprocessing as mp
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/work/v7/silent.mp4'], stdin=subprocess.PIPE)
        chunks = [(i, min(i + 20, n), fps) for i in range(0, n, 20)]
        with mp.Pool(4) as p:
            for res in p.imap(work, chunks):
                for i, b in res: ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
        print('done', n)
