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


# ---------------- video 8: o despertador e a soneca ----------------
RED = (232, 58, 70); CREAM = (255, 250, 235); GOLD = (255, 208, 60)
PJ = (130, 96, 205); HAIR = (74, 42, 36)

def wt(name, i):
    return caption_words(name)[i][1]

def wend(name, i):
    return caption_words(name)[i][2]

def alarmclock(c, cx, cy, k=1.0, t=0, ring=0.0, eyes='open', mouth='smile', talk=False, look=(0, 0), brow=0.0, lid=0.0,
               arms=None, sweat=-1, tear=False, vein=False, bags=False, blush=False, body_col=RED, stars=False):
    K = lambda v: v * k
    R = 170 * k
    cx += math.sin(t * 70) * 7 * ring * k; cy += math.cos(t * 61) * 4 * ring * k
    if ring > 0:
        for i in range(3):
            u = (t * 4 + i / 3) % 1
            r = (190 + u * 95) * k
            c.arc(cx, cy, r, r, 200, 250, (255, 214, 0), max(2, 10 * (1 - u) * k + 2))
            c.arc(cx, cy, r, r, 290, 340, (255, 214, 0), max(2, 10 * (1 - u) * k + 2))
    # pernas
    for sg in (-1, 1):
        c.line([(cx + sg * K(75), cy + K(150)), (cx + sg * K(95), cy + K(212))], BLK, K(13))
        c.ell(cx + sg * K(108), cy + K(222), K(36), K(15), fill=BLK)
    # braços
    if arms is None: arms = [(-215, 70), (160, 70)] if k < 1.0 and cx > 700 else [(-215, 70), (215, 70)]
    for sg, hnd in ((-1, arms[0]), (1, arms[1])):
        sh = (cx + sg * K(150), cy + K(20)); hp = (cx + K(hnd[0]), cy + K(hnd[1]))
        c.line([sh, hp], BLK, K(15))
        c.ell(hp[0], hp[1], K(31), fill=(255, 255, 255), ol=BLK, w=K(5))
    # sinos + martelo
    for sg in (-1, 1):
        wob = math.sin(t * 46 + sg) * ring * K(14)
        bx = cx + sg * K(112) + wob; by = cy - K(150)
        c.line([(cx + sg * K(92), cy - K(128)), (bx, by + K(12))], BLK, K(9))
        c.ell(bx, by, K(60), K(42), fill=GOLD, ol=BLK, w=K(6))
        c.ell(bx - K(14), by - K(12), K(18), K(10), fill=(255, 240, 160))
    hx = cx + math.sin(t * 55) * K(28) * ring
    c.line([(cx, cy - R), (hx, cy - K(208))], BLK, K(9)); c.ell(hx, cy - K(214), K(15), fill=BLK)
    # corpo + mostrador
    c.ell(cx, cy, R, fill=body_col, ol=BLK, w=K(9))
    c.arc(cx, cy, R - K(12), R - K(12), 200, 260, (255, 150, 150), K(9))
    c.ell(cx, cy, K(140), fill=CREAM, ol=BLK, w=K(5))
    for i in range(12):
        a = i * math.pi / 6; r0 = K(112) if i % 3 else K(104)
        c.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * K(128), cy + math.sin(a) * K(128))], (165, 150, 135), K(5))
    # rosto
    for sg in (-1, 1):
        ex = cx + sg * K(52); ey = cy - K(26)
        if eyes == 'closed':
            c.arc(ex, ey - K(4), K(26), K(18), 20, 160, BLK, K(8))
        else:
            rx = K(30); ry = K(42) if eyes == 'wide' else K(36)
            c.ell(ex, ey, rx, ry, fill=(255, 255, 255), ol=BLK, w=K(5))
            lx = clamp(look[0], -1, 1) * K(11); ly = clamp(look[1], -1, 1) * K(12)
            c.ell(ex + lx, ey + ly, K(15), fill=BLK); c.ell(ex + lx + K(5), ey + ly - K(5), K(5), fill=(255, 255, 255))
            ll = lid + (0.3 if eyes == 'angry' else 0)
            if ll > 0:
                yy = ey - ry + 2 * ry * clamp(ll)
                c.rect(ex - rx - K(3), ey - ry - K(3), ex + rx + K(3), yy, fill=CREAM)
                c.line([(ex - rx, yy), (ex + rx, yy)], BLK, K(6))
        if bags: c.arc(ex, ey + K(42), K(28), K(10), 10, 170, (170, 110, 140), K(6))
        by_ = ey - K(56)
        inner = (ex - sg * K(22), by_ + brow * K(16)); outer = (ex + sg * K(30), by_ - brow * K(9))
        c.line([inner, outer], BLK, K(9))
    if blush:
        for sg in (-1, 1): c.ell(cx + sg * K(96), cy + K(22), K(20), K(11), fill=(255, 150, 160))
    my = cy + K(54)
    if talk:
        ry = K(8) + K(24) * abs(math.sin(t * 16))
        c.ell(cx, my + K(4), K(32), ry, fill=(70, 20, 30), ol=BLK, w=K(4))
        c.ell(cx, my + K(4) + ry * 0.45, K(18), ry * 0.4, fill=(235, 100, 120))
    elif mouth == 'flat': c.line([(cx - K(30), my), (cx + K(30), my)], BLK, K(8))
    elif mouth == 'smile': c.arc(cx, my - K(20), K(38), K(28), 15, 165, BLK, K(8))
    elif mouth == 'frown': c.arc(cx, my + K(22), K(34), K(24), 200, 340, BLK, K(8))
    elif mouth == 'o': c.ell(cx, my + K(6), K(18), K(24), fill=BLK)
    elif mouth == 'smirk': c.arc(cx + K(14), my - K(14), K(34), K(20), 20, 150, BLK, K(8))
    elif mouth == 'grit':
        c.rect(cx - K(44), my - K(12), cx + K(44), my + K(22), fill=(255, 255, 255), ol=BLK, w=K(5), r=K(8))
        for i in range(-2, 3): c.line([(cx + i * K(18), my - K(12)), (cx + i * K(18), my + K(22))], BLK, K(3))
    elif mouth == 'wob':
        c.line([(cx - K(34) + i * K(8.5), my + math.sin(t * 20 + i) * K(5)) for i in range(9)], BLK, K(8))
    elif mouth == 'scream':
        c.ell(cx, my + K(10), K(44), K(56), fill=BLK, ol=BLK, w=K(4))
        c.ell(cx, my + K(40), K(28), K(18), fill=(220, 70, 90))
    if sweat >= 0:
        sx = cx + K(120); sy = cy - K(80) + sweat * K(140)
        c.poly([(sx, sy - K(32)), (sx + K(17), sy), (sx - K(17), sy)], fill=(110, 190, 255), ol=BLK, w=K(3))
        c.ell(sx, sy + K(2), K(17), fill=(110, 190, 255), ol=BLK, w=K(3))
    if tear:
        u = (t * 1.3) % 1
        c.ell(cx - K(78), cy + K(6) + u * K(90), K(9), K(13), fill=(110, 190, 255), ol=BLK, w=K(2))
        u2 = (t * 1.3 + 0.5) % 1
        c.ell(cx + K(78), cy + K(6) + u2 * K(90), K(9), K(13), fill=(110, 190, 255), ol=BLK, w=K(2))
    if vein:
        vx = cx - K(104); vy = cy - K(108); v = K(22)
        for (a, b, c2, d2) in ((-v, -v * .35, v, -v * .35), (-v, v * .35, v, v * .35), (-v * .35, -v, -v * .35, v), (v * .35, -v, v * .35, v)):
            c.line([(vx + a, vy + b), (vx + c2, vy + d2)], (225, 30, 40), K(6))
    if stars:
        for i in range(3):
            a = t * 6 + i * 2 * math.pi / 3
            sparkle(c, cx + math.cos(a) * K(120), cy - K(215) + math.sin(a) * K(18), 0.9 * k)

def room(c, lt, dawn=0.6):
    night_bg(c, lt, window=True, dawn=dawn)
    fl = lerp((60, 45, 50), (196, 146, 104), dawn)
    c.rect(0, 1330, W, H, fill=fl)
    for j in range(5): c.line([(0, 1390 + j * 100), (W, 1390 + j * 100)], lerp(fl, (0, 0, 0), 0.2), 5)
    c.rect(0, 1312, W, 1338, fill=(240, 235, 225), ol=BLK, w=4)
    # quadro na parede
    c.rect(620, 430, 960, 660, fill=(120, 80, 50), ol=BLK, w=8, r=6)
    c.rect(640, 450, 940, 640, fill=lerp((120, 160, 220), (255, 214, 170), dawn))
    c.poly([(640, 640), (740, 520), (820, 600), (870, 540), (940, 640)], fill=(70, 150, 100), ol=BLK, w=4)

def nightstand(c):
    c.rect(800, 1230, 1060, 1500, fill=(150, 100, 64), ol=BLK, w=8, r=14)
    c.rect(822, 1290, 1038, 1400, fill=(175, 125, 84), ol=BLK, w=5, r=8); c.ell(930, 1345, 12, fill=GOLD, ol=BLK, w=3)
    c.rect(780, 1200, 1080, 1240, fill=(170, 118, 76), ol=BLK, w=8, r=10)

NS_X = 910; NS_K = 0.78; NS_Y = 1200 - 236 * NS_K

def bedhead(c, lt, hk=0.8, pillow=False, sit=0.0, **kw):
    c.rect(10, 1070, 770, 1490, fill=(120, 80, 50), ol=BLK, w=8, r=30)
    c.ell(340, 1045, 200, 88, fill=(250, 250, 255), ol=BLK, w=7)
    if sit > 0:
        person(c, 380, 930 + 0 * sit, k=0.7, body=True, pj=True, shirt=PJ, t=lt, hair=HAIR, longhair=HAIR, lashes=True, bags=True, **kw)
    else:
        person(c, 340, 1010, k=hk, body=False, t=lt, hair=HAIR, longhair=HAIR, lashes=True, bags=True, **kw)
        if pillow:
            c.rect(190, 925, 490, 1058, fill=(255, 255, 255), ol=BLK, w=7, r=40)
            c.line([(230, 985), (450, 985)], (215, 215, 225), 6)
            for hx in (178, 502): c.ell(hx, 1010, 38, 44, fill=SKIN, ol=BLK, w=6)
    c.rect(10, 1128 if sit <= 0 else 1270, 770, 1480, fill=(80, 110, 200), ol=BLK, w=8, r=40)
    for i in range(4): c.line([(60, 1190 + i * 62 if sit <= 0 else 1325 + i * 40), (720, 1190 + i * 62 if sit <= 0 else 1325 + i * 40)], (120, 150, 225), 16)

def girl_close(c, lt, cx=540, cy=930, k=1.45, pillow=False, **kw):
    c.ell(540, 1010, 470, 250, fill=(250, 250, 255), ol=BLK, w=8)
    person(c, cx, cy, k=k, body=False, t=lt, hair=HAIR, longhair=HAIR, lashes=True, bags=True, **kw)
    if pillow:
        c.rect(190, 790, 890, 1025, fill=(255, 255, 255), ol=BLK, w=8, r=60)
        for yy in (880, 930): c.line([(260, yy), (820, yy)], (215, 215, 225), 6)
        for hx in (170, 910): c.ell(hx, 1000, 52, 62, fill=SKIN, ol=BLK, w=7)
    c.rect(-40, 1150, W + 40, 1560, fill=(80, 110, 200), ol=BLK, w=8, r=60)
    for i in range(5): c.line([(40, 1215 + i * 62), (1040, 1215 + i * 62)], (120, 150, 225), 18)

def snz(c, n, lt, y=450, t0=0.0):
    if n <= 0: return
    sc = pop(lt, t0, 0.2)
    c.rect(300, y - 44, 780, y + 44, fill=(14, 14, 20), ol=(255, 255, 255), w=5, r=20)
    c.text(f'SONECAS: {n}', 540, y, 60, fill=(255, 214, 0), sc=max(0.01, min(1.15, sc)))

def slam(c, x, y_hit, lt, t0, sc=0.78):
    ta = t0 - 0.3
    if lt < ta: return
    u = clamp((lt - ta) / 0.3); y = 380 + (y_hit - 380) * u * u
    bighand(c, x, y, math.pi, sc)

# ---- cenas
def c1(c, lt, d):
    rays(c, 540, 860, lt * 0.5, (255, 120, 90), (255, 160, 110))
    ts = wt('c1', 5)
    s = pop(lt, 0.05, 0.35)
    if s > 0:
        k = 1.35 * s
        sw = math.sin(lt * 9)
        alarmclock(c, 540, 900, k, lt, ring=1.0, eyes='open', mouth='smile' if lt < wt('c1', 7) else 'smirk',
                   arms=[(-235 - 25 * sw, -40 + 30 * sw), (235 + 25 * sw, -40 - 30 * sw)], blush=True, look=(math.sin(lt * 3) * 0.5, 0.1))
    for i in range(4): sparkle(c, 540 + (-380, 390, 420, -360)[i], 760 + (-160, -120, 220, 180)[i], pop(lt, 0.3 + i * 0.07, 0.2) * (0.9 + 0.3 * math.sin(lt * 12 + i)))
    c.text('VOCÊ É O DESPERTADOR', 540, 330, 82, fill=(255, 255, 255), stroke=10, sc=pop(lt, 0.25, 0.25))
    if lt >= ts: clk2(c, '06:00', lt, y=1285)
    sh = 6 * clamp(1 - lt / 0.3)
    if lt >= ts: sh = max(sh, 8 * clamp(1 - (lt - ts) / 0.3))
    c._shake = sh

def c2(c, lt, d):
    tslam = wend('c2', 6) + 0.12
    room(c, lt, 0.55)
    clk2(c, '06:00', lt)
    bedhead(c, lt, 0.8, closed=True, mouth='flat', brow=-0.2)
    if lt < 1.2 + 0 * tslam: zzz(c, lt, x0=500, y0=900)
    nightstand(c)
    hit = lt >= tslam
    if not hit:
        sw = math.sin(lt * 9)
        alarmclock(c, NS_X, NS_Y, NS_K, lt, ring=1.0, eyes='open', mouth=None, talk=talking('c2', lt),
                   arms=[(-170, -150 + 40 * sw), (170, -150 - 40 * sw)], look=(-0.8, 0.2))
    else:
        alarmclock(c, NS_X, NS_Y + 14, NS_K, lt, ring=0, eyes='closed', mouth='o', stars=True)
    slam(c, NS_X, 744, lt, tslam)
    if hit: burst(c, 660, 760, 'PAF!', pop(lt, tslam, 0.15), size=70, r0=150, rot_=-8)
    sh = 6 * clamp(1 - lt / 0.3)
    if hit: sh = max(sh, 12 * clamp(1 - (lt - tslam) / 0.3))
    c._shake = sh

def c3(c, lt, d):
    rays(c, 540, 300, lt * 0.12, (255, 205, 150), (255, 224, 178), n=14)
    clk2(c, '06:00', lt)
    girl_close(c, lt, talk=talking('c3', lt), closed=True, mouth='flat', brow=-0.5)
    alarmclock(c, 905, 1015, 0.38, lt, ring=0, eyes='wide', mouth='o', look=(-1, 0.2), sweat=(lt * 1.2) % 1, brow=-0.6)
    tb = wt('c3', 2)
    if lt >= tb: burst(c, 820, 640, '+5 MIN!', pop(lt, tb, 0.18), size=62, r0=150, rot_=-8)
    c._shake = 6 * clamp(1 - (lt - tb) / 0.3) if lt >= tb else 0
    c._zoom = 0.03 * clamp(lt / d)

def c4(c, lt, d):
    tj = wt('c4', 5) + 0.05
    rays(c, 540, 880, lt * 0.4, (255, 190, 120), (255, 214, 150))
    clk2(c, '06:00' if lt < tj else '06:05', lt)
    snz(c, 1 if lt >= tj else 0, lt, t0=tj)
    k = 1.3
    smirk = lt >= tj + 0.1
    alarmclock(c, 540, 900, k, lt, ring=0, eyes='open' if not smirk else 'angry', mouth=None if not smirk else 'smirk',
               talk=talking('c4', lt) and not smirk, blush=not smirk, brow=0.0 if not smirk else 0.8, look=(0, 0.1),
               arms=[(-230, 40 + 10 * math.sin(lt * 5)), (230, 40 - 10 * math.sin(lt * 5))])
    tb = wt('c4', 1)
    if lt >= tb: burst(c, 840, 560, 'SONECA!', pop(lt, tb, 0.18), size=60, r0=150, rot_=-8)
    sh = 0
    for tt_ in (0.0, tb, tj):
        if lt >= tt_: sh = max(sh, 8 * clamp(1 - (lt - tt_) / 0.25))
    c._shake = sh

def c5(c, lt, d):
    room(c, lt, 0.6)
    clk2(c, '06:05', lt)
    snz(c, 1, lt)
    bedhead(c, lt, 0.8, pillow=True, closed=True, mouth='wob' if lt > 1.0 else 'frown', brow=0.5)
    nightstand(c)
    sw = math.sin(lt * 11)
    alarmclock(c, NS_X, NS_Y, NS_K, lt, ring=1.4, eyes='wide', mouth=None, talk=talking('c5', lt), brow=-0.3,
               arms=[(-190, -170 + 50 * sw), (190, -170 - 50 * sw)], look=(-0.9, 0.2))
    c._shake = 4 + 7 * clamp(1 - lt / 0.3)

def c6(c, lt, d):
    rays(c, 540, 700, lt * 0.15, (255, 214, 160), (255, 232, 190), n=14)
    clk2(c, '06:10', lt)
    snz(c, 2, lt)
    girl_close(c, lt, talk=talking('c6', lt), closed=True, mouth='flat', brow=0.4, pillow=True)
    tsl = wend('c6', 2) + 0.12
    if lt < tsl:
        alarmclock(c, 905, 1025, 0.4, lt, ring=1.0, eyes='angry', mouth='grit', brow=1.0, vein=True)
    else:
        alarmclock(c, 905, 1040, 0.4, lt, ring=0, eyes='closed', mouth='o', stars=True)
    slam(c, 905, 925, lt, tsl, sc=0.5)
    if lt >= tsl: burst(c, 700, 640, 'PAF!', pop(lt, tsl, 0.15), size=64, r0=140, rot_=-8)
    c._shake = 9 * clamp(1 - (lt - tsl) / 0.3) if lt >= tsl else 0
    c._zoom = 0.03 * clamp(lt / d)

def c7(c, lt, d):
    rays(c, 540, 880, lt * 0.3, (70, 80, 170), (92, 102, 200))
    clk2(c, '06:30', lt)
    snz(c, 5, lt)
    tj = wt('c7', 6)
    alarmclock(c, 540, 900, 1.3, lt, ring=0.0, eyes='wide', mouth=None, talk=talking('c7', lt), brow=-0.95, bags=True,
               tear=True, sweat=(lt * 1.1) % 1, look=(0, 0.3),
               arms=[(-70, 120 + 6 * math.sin(lt * 7)), (70, 120 + 6 * math.sin(lt * 7))])
    if lt >= tj:
        for i in range(3): heart(c, 160 + i * 380, 640 + 70 * math.sin(lt * 4 + i), pop(lt, tj + i * 0.1, 0.25) * 0.8, col=(255, 130, 160), ol=BLK)
    sh = 0
    for tt_ in (0.0, wt('c7', 2), wt('c7', 3)):
        if lt >= tt_: sh = max(sh, 6 * clamp(1 - (lt - tt_) / 0.25))
    c._shake = sh

def c8(c, lt, d):
    tl = wend('c8', 3) + 0.15
    room(c, lt, 0.8)
    clk2(c, '07:30', lt)
    snz(c, 8, lt)
    if lt < tl:
        bedhead(c, lt, 0.8, sit=1.0, talk=talking('c8', lt), closed=True, mouth='flat', brow=-0.4,
                hands=[(380 - 180, 930 - 70), (380 + 180, 930 - 70)])
    else:
        bedhead(c, lt, 0.8, closed=True, mouth='smile', brow=-0.3)
        zzz(c, lt - tl, x0=520, y0=960)
    nightstand(c)
    alarmclock(c, NS_X, NS_Y, NS_K, lt, ring=0, eyes='open', mouth='flat', lid=0.35, brow=0.5, look=(-1, 0.1), vein=lt > tl)
    if lt >= tl: burst(c, 640, 760, 'ZZZ...', pop(lt, tl, 0.18), size=60, r0=130, col=(190, 215, 255), tcol=(40, 60, 150), rot_=-8)
    c._shake = 8 * clamp(1 - (lt - tl) / 0.3) if lt >= tl else 0

def c9(c, lt, d):
    flick = int(lt * 8) % 2
    rays(c, 540, 860, lt * 1.4, (225, 40, 50) if flick else (250, 70, 60), (255, 140, 60))
    clk2(c, '07:50', lt)
    snz(c, 10, lt)
    sw = math.sin(lt * 16)
    alarmclock(c, 540, 900, 1.35, lt, ring=1.8, eyes='wide', mouth=None, talk=talking('c9', lt), brow=1.0, vein=True,
               sweat=(lt * 1.6) % 1, arms=[(-250 - 10 * sw, -170 + 60 * sw), (250 + 10 * sw, -170 - 60 * sw)], look=(0, 0))
    ta = wt('c9', 6)
    if lt >= ta: burst(c, 200, 600, 'ATRASADA!', pop(lt, ta, 0.18), size=56, r0=170, rot_=-8)
    tq = wt('c9', 1)
    if lt >= tq: burst(c, 880, 560, '07:50!', pop(lt, tq, 0.18), size=62, r0=150, rot_=8)
    c._shake = 9 + 6 * clamp(1 - lt / 0.3)

def c10(c, lt, d):
    tl = wend('c10', 5)
    room(c, lt, 0.95)
    clk2(c, '07:55', lt)
    snz(c, 10, lt)
    bedhead(c, lt, 0.8, sit=1.0, talk=talking('c10', lt), closed=False, mouth='flat', brow=1.0, vein=lt > 0.5,
            hands=[(380 - 120, 930 - 20), (380 + 120, 930 - 20)], look=(1, 0.1), sweat=(lt * 1.5) % 1)
    nightstand(c)
    look = (-1, 0.1) if lt < tl + 0.15 else (0, 0.3)
    alarmclock(c, NS_X, NS_Y, NS_K, lt, ring=0, eyes='open', mouth='flat', lid=0.45, brow=0.3, look=look)
    tb = tl + 0.35
    if lt >= tb:
        speech(c, 'EU TOQUEI\n10 VEZES!', 620, 700, 640, 270, (880, 880), size=88, lt=lt, t0=tb)
    c._shake = 7 * clamp(1 - lt / 0.3) + (9 * clamp(1 - (lt - tb) / 0.25) if lt >= tb else 0)

def c11(c, lt, d):
    rays(c, 540, 700, lt * 0.6, (230, 50, 90), (250, 90, 120))
    s = pop(lt, 0.0, 0.3)
    if s > 0:
        alarmclock(c, 290, 820, 0.95 * s, lt, ring=0, eyes='open', mouth='smile', lid=0.3, bags=True, blush=True,
                   arms=[(-215, 70), (215, 70)])
        person(c, 800, 700, k=0.72 * s, body=True, pj=True, shirt=PJ, t=lt, hair=HAIR, longhair=HAIR, lashes=True, bags=True, closed=True, mouth='smile',
               hands=[(800 - 230 * 0.72 * s, 700 + 480 * 0.72 * s), (800 + 230 * 0.72 * s, 700 + 480 * 0.72 * s)])
        if lt > 0.3: zzz(c, lt, x0=900, y0=620)
    c.text('MARCA QUEM DÁ SONECA!', 540, 330, 80, fill=(255, 214, 0), stroke=10, sc=pop(lt, 0.2, 0.25))
    c.text('@papodemundo_', 540, 1120, 92, fill=(255, 255, 255), stroke=9, sc=pop(lt, 0.5, 0.25))
    if lt > 1.5: c.text('SEGUE PRA MAIS', 540, 1250, 90, fill=(255, 214, 0), stroke=9, sc=pop(lt, 1.5, 0.25))
    c._shake = 0

SCENES = {'c1': c1, 'c2': c2, 'c3': c3, 'c4': c4, 'c5': c5, 'c6': c6, 'c7': c7, 'c8': c8, 'c9': c9, 'c10': c10, 'c11': c11}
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
            render(float(ts)).save(f'/home/claude/work/v8/still_{ts}.png')
    else:
        fps = 30; n = int(TOTAL * fps)
        import multiprocessing as mp
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/work/v8/silent.mp4'], stdin=subprocess.PIPE)
        chunks = [(i, min(i + 20, n), fps) for i in range(0, n, 20)]
        with mp.Pool(4) as p:
            for res in p.imap(work, chunks):
                for i, b in res: ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
        print('done', n)
