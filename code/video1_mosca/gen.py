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
    c.rect(360, 235, 720, 345, fill=(14, 14, 20), ol=(255, 255, 255), w=6, r=22)
    col = (255, 70, 70) if int(lt * 2) % 2 == 0 else (255, 120, 90)
    c.text(txt, 540, 292, 92, fill=col)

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
            if tot > 1000: size = 122 * 1000 / tot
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

# ---------------- scenes ----------------
def s1(c, lt, d):
    rays(c, 540, 700, lt * 0.35, (255, 210, 63), (255, 190, 28))
    pop1 = pop(lt, 0.12); pop2 = pop(lt, 0.76); pop3 = pop(lt, 1.68)
    c.text('UMA MOSCA', 540, 430, 205, fill=(255, 255, 255), stroke=16, sc=pop1)
    c.text('DECIDIU TE SEGUIR', 540, 610, 118, fill=(255, 255, 255), stroke=12, sc=pop2)
    c.text('O DIA INTEIRO', 540, 770, 158, fill=(230, 40, 50), stroke=14, sc=pop3, rot_=-3)
    c.rect(0, 1440, W, 1560, fill=(90, 90, 100)); c.rect(0, 1432, W, 1450, fill=(130, 130, 140))
    px = 540 + math.sin(lt * 2) * 30
    fxp = 540 + math.cos(lt * 4.2) * 280; fyp = 1020 + math.sin(lt * 5.5) * 130
    zoom = clamp(1 - lt / 0.7)
    fs = 2.2 + 5 * zoom ** 2
    fxx = fxp * (1 - zoom) + 540 * zoom; fyy = fyp * (1 - zoom) + 950 * zoom
    person(c, px, 1130, k=0.55, shirt=(70, 110, 200), mouth='smile', look=tgt_look(px, 1130, fxp, fyp), t=lt)
    fly(c, fxx, fyy, fs, lt, dirn=1 if math.sin(lt * 4.2) < 0 else -1, flap=70)

def s2(c, lt, d):
    c.d.rectangle([0, 0, W * S, H * S], fill=(255, 232, 214)); c.rect(0, 1230, W, H, fill=(205, 160, 120))
    c.rect(90, 420, 370, 760, fill=(150, 205, 250), ol=(120, 80, 50), w=14, r=10)
    c.ell(230, 540, 60, fill=(255, 235, 120)); c.line([(230, 420), (230, 760)], (120, 80, 50), 10); c.line([(90, 590), (370, 590)], (120, 80, 50), 10)
    c.poly([(70, 400), (150, 400), (130, 780), (70, 780)], fill=(230, 120, 120))
    clock(c, '06:00', lt)
    ign = lt >= 2.66
    fcx, fcy = 740, 860
    fa = lt * 4.6; fxp = fcx + math.cos(fa) * 150; fyp = fcy + math.sin(fa * 1.3) * 90
    land = clamp((lt - 2.9) / 0.35)
    fxx = fxp * (1 - land) + 790 * land; fyy = fyp * (1 - land) + 925 * land
    px, py = 450, 840
    bl = 0.0
    if ign: bl = 0.5 if int(lt * 9) % 5 == 0 else 0.0
    person(c, px, py, k=1, shirt=(90, 170, 120), mouth='forced' if ign else 'flat', look=tgt_look(px, py, fxx, fyy), brow=0.8 if ign else 0, closed=ign and lt > 3.1, vein=(0.6 + 0.4 * math.sin(lt * 14)) if ign else 0, sweat=((lt * 1.3) % 1) if ign else -1, blink=bl, t=lt,
           hands=[(px - 230, py + 430), (px + 250, py + 300)])
    c.rect(100, 1090, 980, 1190, fill=(150, 95, 60), ol=BLK, w=7, r=14)
    c.rect(150, 1190, 200, 1500, fill=(120, 75, 45)); c.rect(880, 1190, 930, 1500, fill=(120, 75, 45))
    c.rect(680, 940, 800, 1090, fill=(250, 250, 250), ol=BLK, w=8, r=18)
    c.arc(815, 1010, 40, 45, 270, 90, BLK, 12)
    c.ell(740, 950, 54, 14, fill=(95, 55, 35))
    for i in range(3):
        sx = 710 + i * 30
        pts = [(sx + math.sin(lt * 4 + i + j * 0.9) * 14, 920 - j * 22) for j in range(5)]
        c.line(pts, (200, 200, 210), 7)
    fly(c, fxx, fyy, 1.0, lt, dirn=-1 if math.cos(fa) > 0 else 1, flap=70 if land < 0.99 else 0, rub=land > 0.99)

def s3(c, lt, d):
    c.d.rectangle([0, 0, W * S, H * S], fill=(92, 128, 188)); c.rect(0, 1240, W, H, fill=(55, 62, 86))
    c.rect(0, 230, W, 300, fill=(240, 240, 225))
    for wx in (50, 400, 750):
        c.rect(wx, 420, wx + 280, 760, fill=(170, 215, 255), ol=(40, 50, 70), w=12, r=14)
    rng = random.Random(5)
    for i in range(14):
        bx = (i * 190 - lt * 420) % 2300 - 250; bh = 120 + rng.randint(0, 180)
        col = [(140, 120, 160), (110, 140, 170), (170, 130, 130)][i % 3]
        for wx in (50, 400, 750):
            x0 = max(bx, wx + 6); x1 = min(bx + 150, wx + 274)
            if x1 > x0: c.rect(x0, 754 - bh, x1, 754, fill=col)
    for wx in (50, 400, 750):
        c.rect(wx, 420, wx + 280, 760, ol=(40, 50, 70), w=12, r=14)
    for i, hx in enumerate((150, 520, 880)):
        c.ell(hx, 800, 60, fill=(120, 90, 90), ol=BLK, w=5); c.line([(hx - 20, 790), (hx - 6, 790)], BLK, 5); c.line([(hx + 6, 790), (hx + 20, 790)], BLK, 5)
        c.line([(hx - 20, 830), (hx + 20, 830)], BLK, 5)
    c.clock = None
    clock(c, '08:12', lt)
    c.rect(850, 300, 886, 1500, fill=(200, 205, 215), ol=BLK, w=5)
    sway = math.sin(lt * 2.3) * 26
    px, py = 470 + sway, 930
    c.line([(250, 300), (250 + sway * 0.7, 560)], BLK, 8); c.ell(250 + sway * 0.7, 590, 34, 44, ol=BLK, w=10)
    ign = lt >= 2.4
    fxp, fyp = px + 150, py + 200 + math.sin(lt * 6) * 6
    person(c, px, py, k=1, shirt=(230, 150, 50), mouth='forced' if ign else 'flat', look=(0.7, 0.8) if not ign else (0, 0), closed=ign and lt > 2.9, brow=0.6 if ign else 0, vein=(0.5 + 0.5 * math.sin(lt * 14)) if ign else 0, bags=True, t=lt,
           hands=[(px - 240, py + 430), (860, 760)], sweat=((lt * 1.1) % 1) if ign else -1)
    fly(c, fxp, fyp, 0.8, lt, dirn=-1, flap=0, rub=True)
    c.rect(0, 1240, W, H, fill=(55, 62, 86))
    c.rect(0, 1240, W, 1262, fill=(255, 210, 60))

def s4(c, lt, d):
    c.d.rectangle([0, 0, W * S, H * S], fill=(205, 215, 225))
    c.rect(110, 320, 970, 720, fill=(255, 255, 255), ol=(110, 120, 135), w=14, r=18)
    grow = clamp(lt / 3.5)
    for i, hgt in enumerate((120, 190, 150, 260, 220)):
        hh = hgt * grow
        c.rect(180 + i * 150, 680 - hh, 270 + i * 150, 680, fill=[(90, 140, 220), (70, 180, 120), (230, 160, 60)][i % 3], ol=BLK, w=4)
    c.line([(170, 680), (920, 680)], BLK, 6)
    clock(c, '10:30', lt)
    ign = lt >= 4.3
    sh = (math.sin(lt * 53) * lt * 1.2, math.cos(lt * 47) * lt * 1.2)
    for cxx, mp in ((170, 'o'), (910, 'o')):
        person(c, cxx, 1030, k=0.34, shirt=(120, 120, 140), mouth=mp, look=(0.6 if cxx < 540 else -0.6, 0), t=lt, hair=(40, 40, 50))
    px, py = 540, 980
    fy = py - 110 + math.sin(lt * 7) * 3
    bl = 0.6 if int(lt * 7) % 4 == 0 else 0
    person(c, px, py, k=1, shirt=(250, 250, 250), tie=True, mouth='forced' if ign else 'grit', look=(0, -0.8), brow=1.0, closed=False, vein=0.6 + 0.4 * math.sin(lt * 12), sweat=((lt * 1.4) % 1), blink=bl, t=lt,
           hands=[(px - 250, py + 460), (px + 250, py + 460)])
    fly(c, px + 22, fy, 0.55, lt, dirn=1, flap=0, rub=True)
    c.rect(0, 1250, W, H, fill=(150, 95, 60), ol=BLK, w=8)
    c.rect(0, 1250, W, 1275, fill=(185, 125, 85))
    c._shake = lt * 1.6

def s5(c, lt, d):
    c.bands(0, H, (14, 18, 52), (26, 24, 70))
    rng = random.Random(3)
    for i in range(30): c.ell(rng.randint(20, 1060), rng.randint(300, 900), 3, fill=(255, 255, 220))
    c.rect(110, 380, 440, 760, fill=(30, 40, 90), ol=(110, 80, 55), w=16, r=10)
    c.ell(270, 500, 78, fill=(255, 248, 200)); c.ell(300, 480, 70, fill=(30, 40, 90))
    c.line([(275, 380), (275, 760)], (110, 80, 55), 10)
    clock(c, '23:00', lt)
    c.rect(40, 880, 1040, 1750, fill=(120, 80, 50), ol=BLK, w=8, r=30)
    c.rect(180, 980, 900, 1290, fill=(250, 250, 255), ol=BLK, w=8, r=60)
    slap_t = 4.25
    px, py = 500, 1060
    pre = lt < slap_t
    fxp, fyp = 790, 1090
    hp = None
    if lt >= 3.65 and lt < slap_t:
        u = clamp((lt - 3.65) / 0.4)
        hp = (940 + 60 * u, 700 - 330 * u, -0.25 * u)
        if lt > 4.05:
            v = clamp((lt - 4.05) / 0.2); v = v * v
            hp = (1000 * (1 - v) + 800 * v, 370 * (1 - v) + 1010 * v, -0.25 * (1 - v) - 0.1 * v)
    elif lt >= slap_t and lt < slap_t + 0.35:
        hp = (800, 1010, -0.1)
    elif lt >= slap_t + 0.35 and lt < slap_t + 0.8:
        v = clamp((lt - slap_t - 0.35) / 0.45); hp = (800 + 250 * v, 1010 - 500 * v, -0.1 + 0.3 * v)
    ign = lt >= 2.9
    mouth = 'grit' if lt > 3.4 and pre else 'frown'
    if not pre: mouth = 'o' if lt < slap_t + 0.8 else 'smile'
    shift = 0
    person(c, px, py, k=1, body=False, shirt=(60, 90, 180), mouth=mouth, look=(1, 0.25) if pre else (0.9, 0.3), brow=0.9 if pre else -0.3, bags=True, vein=(0.7 + 0.3 * math.sin(lt * 15)) if (pre and lt > 3.3) else 0, blink=(0.6 if int(lt * 8) % 5 == 0 else 0) if pre else 0, t=lt, hair=(60, 38, 28))
    c.rect(60, 1230, 1020, 1740, fill=(70, 100, 190), ol=BLK, w=8, r=40)
    for i in range(5): c.line([(110, 1280 + i * 95), (970, 1280 + i * 95)], (110, 140, 220), 18)
    if pre:
        fly(c, fxp, fyp, 1.0, lt, dirn=-1, flap=0, rub=True)
    else:
        v = clamp((lt - slap_t - 0.35) / 0.2)
        if lt > slap_t + 0.2:
            fly(c, fxp, fyp + 12, 1.0, lt, dirn=-1, flap=0, dead=True, bandage=False)
            for i in range(3):
                a = lt * 6 + i * 2.1; c.ell(fxp - 40 + math.cos(a) * 40, fyp - 70 + math.sin(a) * 10, 9, fill=(255, 225, 40), ol=BLK, w=2)
    if hp: bighand(c, hp[0], hp[1], hp[2], 1.3)
    if lt >= slap_t:
        u = lt - slap_t
        if u < 0.08:
            c.d.rectangle([0, 0, W * S, H * S], fill=(255, 255, 255))
        sc = pop(u, 0.0, 0.2)
        pts = []
        for i in range(24):
            r = (330 if i % 2 == 0 else 190) * sc
            pts.append((540 + r * math.cos(i * math.pi / 12), 520 + r * math.sin(i * math.pi / 12)))
        c.poly(pts, fill=(255, 220, 40), ol=BLK, w=8)
        c.text('PÁ!', 540, 520, 270, fill=(230, 40, 50), stroke=18, sc=sc, rot_=-8)
    c._shake = 18 * clamp(1 - (lt - slap_t) / 0.4) if lt >= slap_t else 0.0

def s6(c, lt, d):
    c.d.rectangle([0, 0, W * S, H * S], fill=(8, 8, 16))
    c.poly([(1080, 0), (1080, 700), (300, 1500), (150, 1500)], fill=(22, 26, 48))
    px, py = 520, 900
    look = (math.sin(lt * 4.5), 0.3 * math.sin(lt * 3))
    person(c, px, py, k=1, shirt=(70, 100, 190), pj=True, mouth='wob', look=look, brow=0.9, bags=True, sweat=((lt * 1.2) % 1), t=lt,
           hands=[(px - 250, py + 440), (px + 250, py + 440)])
    ov = Image.new('RGB', c.im.size, (6, 6, 14))
    c.im = Image.blend(c.im, ov, 0.55); c.d = ImageDraw.Draw(c.im)
    rng = random.Random(11)
    n = int(2 + (lt / 3.0) ** 2.2 * 46)
    for i in range(60):
        ex, ey = rng.randint(60, 1020), rng.randint(300, 1450); sz = rng.uniform(0.6, 1.8)
        if i >= n or (abs(ex - px) < 140 and abs(ey - py) < 180): continue
        age = clamp((lt - (i / 60) ** 0.6 * 2.9) * 3)
        if lt < 0.9 or age <= 0: continue
        for sgn in (-1, 1):
            c.ell(ex + sgn * 22 * sz, ey, 15 * sz, 12 * sz, fill=(90, 8, 14))
            c.ell(ex + sgn * 22 * sz, ey, 9 * sz, 7 * sz, fill=(255, 40, 50))
    if lt < 0.35:
        c.d.rectangle([0, 0, W * S, H * S], fill=(0, 0, 0)) if lt < 0.12 else None

def s7(c, lt, d):
    c.d.rectangle([0, 0, W * S, H * S], fill=(70, 4, 12))
    for i in range(8): c.ell(540, 900, 1100 - i * 130, 1300 - i * 150, fill=(70 + i * 9, 4 + i * 2, 12))
    n = 70; rng = random.Random(8)
    fl = []
    for i in range(n):
        r = rng.uniform(150, 640); a0 = rng.uniform(0, 6.28); sp = rng.uniform(1.4, 3.2) * rng.choice((-1, 1)); s_ = rng.uniform(0.55, 1.25); ry = rng.uniform(0.9, 1.5)
        fl.append((r, a0, sp, s_, ry))
    cnt = clamp((lt - 0.05) / 0.9)
    def draw_fl(front):
        for i, (r, a0, sp, s_, ry) in enumerate(fl):
            if i / n > min(1, 0.15 + (lt / 0.5)): continue
            a = a0 + sp * lt; x = 540 + r * math.cos(a); y = 900 + r * ry * 0.75 * math.sin(a)
            fr = math.sin(a) > 0
            if fr != front: continue
            fly(c, x, y, s_, lt + i, dirn=1 if sp * math.sin(a) < 0 else -1, vest=True, flap=60)
    draw_fl(False)
    px, py = 540, 760
    person(c, px, py, k=0.85, shirt=(70, 100, 190), pj=True, mouth='scream', look=(0, 0), brow=-0.5, sweat=((lt * 1.8) % 1), t=lt,
           hands=[(px - 300, py - 80), (px + 300, py - 80)])
    draw_fl(True)
    num = int(50 * cnt)
    c.text(str(num), 540, 340, 250, fill=(255, 214, 0), stroke=16, sc=pop(lt, 0.0, 0.2))
    c.text('MOSCAS', 540, 500, 100, fill=(255, 255, 255), stroke=10, sc=pop(lt, 0.15, 0.2))
    c._shake = 7

def s8(c, lt, d):
    rays(c, 540, 900, -lt * 0.6, (255, 140, 40), (255, 110, 20))
    rng = random.Random(4)
    for i in range(16):
        a = rng.uniform(0, 6.28) + lt * rng.choice((-1, 1)) * 1.2; r = rng.uniform(250, 620)
        fly(c, 540 + r * math.cos(a), 1000 + r * 0.6 * math.sin(a), 0.8, lt + i, dirn=1, vest=True, flap=60)
    # tia na cama
    c.rect(60, 1290, 470, 1440, fill=(255, 255, 255), ol=BLK, w=7, r=20); c.rect(60, 1380, 470, 1500, fill=(120, 170, 230), ol=BLK, w=7, r=20)
    fly(c, 250, 1290, 1.5, lt, dirn=1, flap=0, dead=True, bandage=True)
    c.ell(300, 1190, 40, 10, ol=(255, 225, 40), w=6)
    c.text('TIA', 250, 1560, 70, fill=(255, 255, 255), stroke=8)
    shake = 1 + 0.05 * math.sin(lt * 30)
    fly(c, 620, 900, 6.0 * shake, lt, dirn=-1, vest=True, flap=60, angry=True, glasses=False)
    px, py = 850, 1180
    person(c, px, py, k=0.42, shirt=(70, 100, 190), pj=True, mouth='scream', brow=-0.6, sweat=((lt * 2) % 1), t=lt, hands=[(px - 190, py + 60), (px + 190, py + 60)])
    speech(c, 'VOCÊ BATEU\nNA NOSSA TIA?!', 540, 480, 900, 300, (430, 740), size=104, lt=lt, t0=0.0)
    c._shake = 6

def city(c, gt):
    c.bands(0, 1500, (255, 140, 85), (255, 215, 150))
    c.ell(780, 520, 150, fill=(255, 242, 175))
    for i, (cx0, cy0, sp) in enumerate(((100, 380, 40), (600, 600, 55), (950, 300, 35), (300, 800, 70))):
        x = (cx0 - gt * sp) % 1500 - 200
        for dx, dy, r in ((0, 0, 70), (70, 10, 55), (-70, 15, 50), (30, -30, 55)):
            c.ell(x + dx, cy0 + dy, r, r * 0.65, fill=(255, 240, 235))
    for layer, (sp, base, col, wd) in enumerate(((60, 1300, (150, 105, 155), 110), (140, 1420, (88, 60, 110), 150))):
        rng = random.Random(20 + layer)
        for i in range(16):
            bh = rng.randint(180, 520) if layer == 0 else rng.randint(140, 360)
            x = (i * wd - gt * sp) % (16 * wd) - wd
            c.rect(x, base - bh, x + wd - 6, 1920, fill=col)
            for wy in range(int(base - bh + 24), base, 56):
                if rng.random() > 0.55: c.rect(x + 20, wy, x + 40, wy + 26, fill=(255, 220, 130))
    c.rect(0, 1500, W, H, fill=(60, 40, 80))

def s9(c, lt, d, bubble=False):
    gt = lt + (START['s9'] if not bubble else START['s10'])
    city(c, gt)
    for i in range(7):
        x = (-(gt * 1400 + i * 311)) % 1700 - 300; y = 300 + i * 170
        c.line([(x, y), (x + 220, y)], (255, 255, 255), 5)
    bob = math.sin(gt * 4.3) * 24
    px, py = 540, 960 + bob
    hs = [(px - 300, py - 60), (px + 300, py - 60)]
    person(c, px, py, k=0.7, shirt=(150, 190, 250), pj=True, mouth='scream', brow=-0.6, sweat=((gt * 2) % 1), t=gt, hands=hs, look=(math.sin(gt * 3), 0.2))
    for i, (fx, fy) in enumerate((hs[0], hs[1], (px - 160, py + 470), (px + 160, py + 470), (px - 120, py - 220), (px + 130, py - 250), (px, py - 300))):
        fly(c, fx, fy - 50 + math.sin(gt * 6 + i) * 8, 1.15, gt + i * 0.37, dirn=1 if i % 2 else -1, vest=True, flap=64)
    if bubble:
        fly(c, 800, 600, 2.4, gt, dirn=-1, vest=True, flap=60, angry=False, glasses=True)
        fly(c, 230, 640, 1.7, gt, dirn=1, flap=60, bandage=True, vest=True)
        c.rect(180, 690, 260, 770, fill=(255, 255, 255), ol=BLK, w=5, r=14); c.arc(268, 730, 24, 28, 270, 90, BLK, 6)
        speech(c, 'ELA SÓ QUERIA\nUM GOLINHO\nDO TEU CAFÉ!', 540, 380, 940, 330, (770, 520), size=92, lt=lt, t0=0.05)
    c._shake = 3

def s10(c, lt, d): s9(c, lt, d, bubble=True)

def s11(c, lt, d):
    c.bands(0, 1500, (170, 215, 255), (255, 232, 205))
    c.rect(0, 500, W, 1500, fill=(120, 125, 142))
    for yy in (580, 700):
        for xx in range(50, 1050, 160):
            c.rect(xx, yy, xx + 100, yy + 90, fill=(255, 225, 140) if (xx + yy) % 3 else (40, 50, 80), ol=BLK, w=4)
    c.rect(340, 840, 740, 940, fill=(30, 40, 100), ol=BLK, w=6, r=12)
    c.text('EMPRESA', 540, 892, 78, fill=(255, 255, 255))
    c.rect(430, 720, 650, 810, fill=(14, 14, 20), ol=(255, 255, 255), w=5, r=16)
    c.text('07:58', 540, 766, 70, fill=(255, 80, 80))
    c.rect(380, 960, 700, 1500, fill=(190, 225, 245), ol=BLK, w=10, r=8); c.line([(540, 960), (540, 1500)], BLK, 8)
    c.rect(0, 1480, W, H, fill=(165, 165, 172)); c.rect(0, 1480, W, 1510, fill=(205, 205, 210))
    fall = clamp(lt / 0.5)
    py = -300 + (1180 + 300) * (fall ** 2)
    if lt > 0.5:
        u = lt - 0.5; py = 1180 - abs(math.sin(u * 9)) * 120 * math.exp(-u * 3.5)
    px = 540
    ign = lt > 6.0
    mouth = 'scream' if lt < 0.5 else ('o' if lt < 2.2 else ('flat' if lt < 6.0 else 'forced'))
    person(c, px, py, k=0.8, shirt=(150, 190, 250), pj=True, mouth=mouth, look=(math.sin(lt * 2) * 0.5, 0), brow=0.0, bags=True, t=lt, stars=4 if 0.5 < lt < 2.4 else 0,
           hands=[(px - 190, py + 470), (px + 190, py + 470)], closed=False)
    for i in range(10):
        u = lt - 0.2 - i * 0.05
        if u < 0: continue
        fly(c, 540 - u * 600 + math.sin(u * 9 + i) * 40, py - 200 - u * 280 + i * 30, 1.0, lt + i, dirn=-1, vest=True, flap=64)
    if lt >= 6.04 + 0.12:
        u = lt - 6.16
        c.text('CHEGOU CEDO.', 540, 520, 175, fill=(255, 255, 255), stroke=14, sc=pop(u, 0), rot_=-4)
        c.poly([(150, 330), (230, 410), (390, 230), (350, 190), (230, 320), (190, 280)], fill=(60, 200, 100), ol=BLK, w=6) if False else None
        rng = random.Random(2)
        for i in range(60):
            x = rng.randint(0, W); sp = rng.uniform(300, 700); ph = rng.uniform(0, 3)
            y = (u * sp + ph * 400) % 1800 - 100
            col = [(255, 60, 90), (255, 214, 0), (70, 200, 255), (120, 255, 120)][i % 4]
            c.rect(x, y, x + 14, y + 22, fill=col)
    caption(c, 's11', lt) if False else None

def s12(c, lt, d):
    c.d.rectangle([0, 0, W * S, H * S], fill=(16, 8, 10))
    for i in range(6): c.ell(540, 900, 640 - i * 90, 520 - i * 70, fill=(60 + i * 8, 8, 12))
    s_ = 7.0 + 0.4 * math.sin(lt * 3)
    fly(c, 460, 920, s_, lt, dirn=1, vest=False, flap=60, angry=True, glasses=False)
    speech(c, 'AMANHÃ A GENTE\nVOLTA.', 540, 440, 940, 270, (700, 700), size=108, lt=lt, t0=0.0)
    if lt > 1.5:
        a = clamp((lt - 1.5) / 0.3)
        ov = Image.new('RGB', c.im.size, (10, 8, 20)); c.im = Image.blend(c.im, ov, 0.97 * a); c.d = ImageDraw.Draw(c.im)
        sc = pop(lt, 1.55, 0.25)
        c.text('MARCA QUEM\nIGNORA TUDO', 540, 700, 140, fill=[(255, 214, 0), (255, 255, 255)], stroke=12, sc=sc)
        c.text('@papodemundo_', 540, 1060, 96, fill=(255, 255, 255), stroke=9, sc=pop(lt, 1.75, 0.25))
        c.text('SEGUE PRA MAIS', 540, 1190, 84, fill=(255, 214, 0), stroke=8, sc=pop(lt, 1.9, 0.25))

SCENES = {'s1': s1, 's2': s2, 's3': s3, 's4': s4, 's5': s5, 's6': s6, 's7': s7, 's8': s8, 's9': s9, 's10': s10, 's11': s11, 's12': s12}
CAPTIONED = {'s2', 's3', 's4', 's5', 's6', 's7', 's9', 's11'}

def render(t):
    name, lt, d = scene_at(t)
    base = [x for x in SC if x[0] == name][0]
    c = C((0, 0, 0)); c._shake = 0
    SCENES[name](c, lt, d)
    if name in CAPTIONED: caption(c, name, lt, y=1420 if name != 's11' else 1380)
    z = (1.04 + 0.10 * clamp(1 - lt / 0.2) ** 2) if name not in ('s6',) else 1.04
    im = c.im
    sh = getattr(c, '_shake', 0)
    ox = math.sin(t * 91) * sh * S; oy = math.cos(t * 83) * sh * S
    if name == 's6' and lt < 0.3:
        pass
    cw, ch = W * S / z, H * S / z
    x0 = clamp((W * S - cw) / 2 + ox, 0, W * S - cw); y0 = clamp((H * S - ch) / 2 + oy, 0, H * S - ch)
    out = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    if name == 's6' and lt < 0.3:
        out = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), out, clamp(lt / 0.3))
    return out

def work(args):
    i0, i1, fps = args
    return [(i, np.asarray(render(i / fps)).tobytes()) for i in range(i0, i1)]

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        for ts in sys.argv[2:]:
            render(float(ts)).save(f'/home/claude/work/v2/still_{ts}.png')
    else:
        fps = 30; n = int(TOTAL * fps)
        import multiprocessing as mp
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/work/v2/silent.mp4'], stdin=subprocess.PIPE)
        chunks = [(i, min(i + 20, n), fps) for i in range(0, n, 20)]
        with mp.Pool(2) as p:
            for res in p.imap(work, chunks):
                for i, b in res: ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
        print('done', n)
