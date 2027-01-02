# Biblioteca de desenho do formato novo (cenários + personagens) - Raio X das Cidades
import math, random, json
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
NAVY = (12, 30, 66); BLUE = (28, 92, 170); SKY = (96, 188, 240); YEL = (255, 204, 0)
WHITE = (255, 255, 255); DARK = (8, 20, 46); RED = (235, 64, 64)

def C(c, a=1.0):
    return (c[0] / 255, c[1] / 255, c[2] / 255, a)

def src(ctx, c, a=1.0): ctx.set_source_rgba(*C(c, a))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def eob(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(int(lerp(c1[i], c2[i], k)) for i in range(3))
def fmt(v): return f"{int(v):,}".replace(",", ".")

def rr(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def circle(ctx, x, y, r, c, a=1.0):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); src(ctx, c, a); ctx.fill()

def line(ctx, pts, c, w, a=1.0):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    src(ctx, c, a); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

def poly(ctx, pts, c, a=1.0):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); src(ctx, c, a); ctx.fill()

def vgrad(ctx, x, y, w, h, c1, c2):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *C(c1)); g.add_color_stop_rgba(1, *C(c2))
    ctx.rectangle(x, y, w, h); ctx.set_source(g); ctx.fill()

# ---------------- texto
def text(ctx, s, x, y, size, fill, font="Anton", stroke=None, sw=0, anchor="c", a=1.0, bold=True):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if (bold and font != "Anton") else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    asc, desc = ctx.font_extents()[:2]
    xb, yb, tw, th, xa, ya = ctx.text_extents(s)
    if anchor == "c": x0 = x - xa / 2
    elif anchor == "l": x0 = x
    else: x0 = x - xa
    y0 = y + (asc - desc) / 2 - size * 0.04
    ctx.new_path(); ctx.move_to(x0, y0); ctx.text_path(s)
    if stroke is not None and sw > 0:
        src(ctx, stroke, a); ctx.set_line_width(sw * 2); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    src(ctx, fill, a); ctx.fill()
    return xa

def tw(ctx, s, size, font="Anton"):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL if font == "Anton" else cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size); return ctx.text_extents(s)[4]

def fit(ctx, s, size, maxw, font="Anton"):
    while size > 20 and tw(ctx, s, size, font) > maxw: size -= 4
    return size

def pill(ctx, s, x, y, size, bg, fg, padx=36, pady=18, font="Anton", a=1.0):
    w = tw(ctx, s, size, font); h = size * 1.05
    rr(ctx, x - w / 2 - padx, y - h / 2 - pady, w + 2 * padx, h + 2 * pady, (h + 2 * pady) / 2)
    src(ctx, bg, a); ctx.fill()
    text(ctx, s, x, y, size, fg, font=font, a=a)

def bubble(ctx, s, x, y, size, k=1.0, bg=WHITE, fg=NAVY, tail=(0, 1)):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    w = tw(ctx, s, size) + 56; h = size * 1.05 + 36
    poly(ctx, [(-24 + tail[0] * 30, h / 2 - 4), (24 + tail[0] * 30, h / 2 - 4), (tail[0] * 60, h / 2 + 40)], bg)
    rr(ctx, -w / 2, -h / 2, w, h, 26); src(ctx, bg); ctx.fill()
    text(ctx, s, 0, 0, size, fg)
    ctx.restore()

# ---------------- personagens
SKINS = [(241, 194, 150), (198, 134, 88), (141, 85, 50), (224, 172, 125), (110, 66, 40)]
HAIRS = [(40, 26, 18), (20, 14, 10), (120, 70, 30), (230, 190, 90), (70, 40, 25)]

def person(ctx, x, y, s, skin, shirt, pants, hair, style="short", pose="stand", phase=0.0, facing=1, t=0.0, prop=None, label=None):
    """Personagem chapado. (x, y) = pés. s=1 -> ~265 px de altura."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    walk = pose == "walk"
    bob = -abs(math.sin(phase)) * 6 if walk else math.sin(t * 2.2 + x) * 1.5
    if pose in ("cheer", "jump"): bob = -abs(math.sin(t * 7 + x * 0.01)) * 22
    ctx.translate(0, bob)
    hip = (0, -112); sh = -188
    # pernas
    sw = math.sin(phase) * 0.5 if walk else 0.0
    for i, side in enumerate((-1, 1)):
        a = sw * (1 if i == 0 else -1)
        hx = hip[0] + side * 12
        fx = hx + math.sin(a) * 108; fy = hip[1] + math.cos(a) * 108
        line(ctx, [(hx, hip[1]), (fx, fy)], pants, 24)
        ctx.new_path(); ctx.save(); ctx.translate(fx + 8 * facing, fy + 2); ctx.scale(1.6, 0.8)
        ctx.arc(0, 0, 11, 0, 2 * math.pi); ctx.restore(); src(ctx, (30, 30, 36)); ctx.fill()
    # cabelo comprido atrás
    if style == "long":
        rr(ctx, -36, -262, 72, 92, 28); src(ctx, hair); ctx.fill()
    # braços (ângulos em radianos, 0 = para baixo)
    def arm(side, ang, bend=0.0, hold=None):
        ax, ay = side * 30, sh + 6
        ex, ey = ax + math.sin(ang) * 48 * side, ay + math.cos(ang) * 48
        a2 = ang + bend
        hx, hy = ex + math.sin(a2) * 44 * side, ey + math.cos(a2) * 44
        line(ctx, [(ax, ay), (ex, ey)], shirt, 19)
        line(ctx, [(ex, ey), (hx, hy)], skin, 15)
        circle(ctx, hx, hy, 9, skin)
        return hx, hy
    swing = math.sin(phase) * 0.45 if walk else 0.0
    if pose == "wave":
        L = (0.15, 0.1); R = (2.6 + math.sin(t * 9) * 0.35, 0.3)
    elif pose in ("cheer", "jump"):
        L = (2.7 + math.sin(t * 8) * 0.15, 0.2); R = (2.7 + math.cos(t * 8) * 0.15, 0.2)
    elif pose == "phone":
        L = (0.2, 0.1); R = (0.5, 2.0)
    elif pose == "point":
        L = (0.15, 0.1); R = (1.75, 0.0)
    elif pose == "think":
        L = (0.5, 2.2); R = (0.6, 2.55)
    elif pose == "shrug":
        L = (1.1, -1.9); R = (1.1, -1.9)
    elif pose == "hold":
        L = (0.35, 1.3); R = (0.35, 1.3)
    else:
        L = (0.12 + swing, 0.1); R = (0.12 - swing, 0.1)
    # tronco
    rr(ctx, -32, sh - 8, 64, 100, 20); src(ctx, shirt); ctx.fill()
    if label:
        text(ctx, label, 0, sh + 40, 30, WHITE, font="Anton")
    hl = arm(-1, L[0], L[1]); hr = arm(1, R[0], R[1])
    if pose == "phone" or prop == "phone":
        rr(ctx, hr[0] - 12, hr[1] - 30, 24, 40, 5); src(ctx, (25, 25, 30)); ctx.fill()
        rr(ctx, hr[0] - 9, hr[1] - 27, 18, 32, 3); src(ctx, SKY); ctx.fill()
    if prop == "tablet":
        cx, cy = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
        rr(ctx, cx - 34, cy - 26, 68, 46, 6); src(ctx, (30, 30, 36)); ctx.fill()
        rr(ctx, cx - 28, cy - 21, 56, 36, 4); src(ctx, (200, 235, 255)); ctx.fill()
    if prop == "flag":
        line(ctx, [hr, (hr[0], hr[1] - 120)], (90, 60, 30), 6)
    # pescoço + cabeça
    rr(ctx, -8, sh - 22, 16, 20, 4); src(ctx, skin); ctx.fill()
    hy = -228
    circle(ctx, 0, hy, 34, skin)
    if style in ("short", "long", "bun"):
        ctx.new_path(); ctx.arc(0, hy - 2, 35, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); src(ctx, hair); ctx.fill()
        if style == "bun": circle(ctx, 0, hy - 40, 16, hair)
    elif style == "curly":
        for i in range(9):
            a = math.pi * (1.0 + i / 8)
            circle(ctx, math.cos(a) * 32, hy - 4 + math.sin(a) * 32, 15, hair)
    elif style == "cap":
        ctx.new_path(); ctx.arc(0, hy - 4, 35, math.pi, 2 * math.pi); ctx.close_path(); src(ctx, hair); ctx.fill()
        rr(ctx, 0 if facing > 0 else -58, hy - 12, 58, 12, 6); src(ctx, hair); ctx.fill()
    # rosto
    ex = 9 * facing
    circle(ctx, ex - 11, hy + 2, 4.5, (30, 22, 20)); circle(ctx, ex + 11, hy + 2, 4.5, (30, 22, 20))
    ctx.new_path()
    if pose in ("cheer", "jump", "wave"):
        ctx.arc(ex, hy + 14, 10, 0.1, math.pi - 0.1); ctx.close_path(); src(ctx, (120, 30, 40)); ctx.fill()
    elif pose == "think":
        ctx.arc(ex, hy + 22, 7, math.pi * 1.15, math.pi * 1.85); src(ctx, (90, 40, 40)); ctx.set_line_width(3.5); ctx.stroke()
    else:
        ctx.arc(ex, hy + 12, 9, 0.35, math.pi - 0.35); src(ctx, (90, 40, 40)); ctx.set_line_width(3.5); ctx.stroke()
    ctx.restore()

def crowd(ctx, n, x0, x1, y, s, t, seed=1, pose="stand", look=0):
    rnd = random.Random(seed)
    pts = sorted([(lerp(x0, x1, (i + rnd.random() * 0.6) / n), y + rnd.uniform(-14, 14)) for i in range(n)], key=lambda p: p[1])
    for i, (px, py) in enumerate(pts):
        r = random.Random(seed * 100 + i)
        pp = pose if pose != "mixed" else r.choice(["cheer", "wave", "stand", "cheer"])
        person(ctx, px, py, s * r.uniform(0.88, 1.05), r.choice(SKINS), r.choice(SHIRTS), r.choice(PANTS), r.choice(HAIRS),
               style=r.choice(["short", "long", "curly", "cap", "bun", "short"]), pose=pp, t=t + i * 0.37,
               facing=look if look else r.choice([-1, 1]))

SHIRTS = [(235, 64, 64), (255, 204, 0), (40, 160, 110), (28, 92, 170), (240, 120, 40), (150, 80, 190), (255, 255, 255), (0, 150, 170)]
PANTS = [(40, 50, 80), (60, 60, 70), (30, 70, 140), (90, 60, 40), (20, 30, 50)]

# ---------------- cenário
def sky(ctx, c1, c2, y0=-300, y1=1400):
    vgrad(ctx, -400, y0, W + 800, y1 - y0, c1, c2)

def sun(ctx, x, y, r, t):
    for k, a in ((2.2, 0.08), (1.6, 0.15)): circle(ctx, x, y, r * k, (255, 240, 180), a)
    circle(ctx, x, y, r, (255, 226, 120))

def cloud(ctx, x, y, s, a=0.95):
    for dx, dy, r in ((0, 0, 50), (55, -20, 62), (115, 0, 48), (60, 18, 50)):
        circle(ctx, x + dx * s, y + dy * s, r * s, WHITE, a)

def clouds(ctx, t, y, seed=3, n=4, speed=14):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(-300, W + 300) + t * speed * rnd.uniform(0.6, 1.4)) % (W + 700) - 350
        cloud(ctx, x, y + rnd.uniform(-90, 120), rnd.uniform(0.6, 1.2), 0.9)

def sea(ctx, y0, y1, t, c1=(40, 190, 210), c2=(15, 110, 170)):
    vgrad(ctx, -400, y0, W + 800, y1 - y0, c1, c2)
    for i in range(7):
        yy = y0 + 20 + i * (y1 - y0) / 7
        pts = [(x, yy + math.sin(x / 70 + t * 2 + i) * 5) for x in range(-400, W + 420, 40)]
        line(ctx, pts, WHITE, 3, 0.25)

def sand(ctx, y0, y1, c=(240, 214, 160)):
    ctx.new_path(); ctx.move_to(-400, y0)
    for x in range(-400, W + 440, 40): ctx.line_to(x, y0 + math.sin(x / 160) * 10)
    ctx.line_to(W + 400, y1); ctx.line_to(-400, y1); ctx.close_path(); src(ctx, c); ctx.fill()

def foam(ctx, y, t):
    pts = [(x, y + math.sin(x / 50 + t * 3) * 6) for x in range(-400, W + 440, 30)]
    line(ctx, pts, WHITE, 10, 0.85)

def palm(ctx, x, y, h, t, lean=0.15):
    sway = math.sin(t * 1.6 + x) * 0.06
    tx, ty = x + h * (lean + sway), y - h
    ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x, y - h * 0.5, tx - h * 0.1, ty + h * 0.2, tx, ty)
    src(ctx, (130, 90, 50)); ctx.set_line_width(h * 0.075); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for i in range(7):
        a = -math.pi + i * math.pi / 6 + sway * 2
        L = h * 0.48
        ex, ey = tx + math.cos(a) * L, ty + math.sin(a) * L * 0.55 + L * 0.35
        mx, my = tx + math.cos(a) * L * 0.5, ty - L * 0.25 + math.sin(a) * L * 0.2
        ctx.new_path(); ctx.move_to(tx, ty); ctx.curve_to(mx, my - 18, mx, my - 18, ex, ey)
        ctx.curve_to(mx, my + 14, mx, my + 14, tx, ty); src(ctx, (40, 150, 70) if i % 2 else (30, 125, 60)); ctx.fill()
    for dx in (-10, 10): circle(ctx, tx + dx, ty + 12, h * 0.03, (110, 80, 40))

def jangada(ctx, x, y, s, t):
    y += math.sin(t * 2 + x) * 6 * s
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(math.sin(t * 1.7 + x) * 0.04)
    poly(ctx, [(-70, 0), (70, 0), (55, 18), (-55, 18)], (150, 100, 55))
    line(ctx, [(0, 0), (0, -150)], (90, 60, 30), 5)
    ctx.new_path(); ctx.move_to(4, -148); ctx.curve_to(70, -100, 70, -40, 6, -8); ctx.close_path(); src(ctx, WHITE); ctx.fill()
    ctx.restore()

def building(ctx, x, base, w, h, col, win=(255, 225, 140), lit=0.6, seed=0, night=False):
    rnd = random.Random(seed)
    rr(ctx, x, base - h, w, h + 20, 6); src(ctx, col); ctx.fill()
    rr(ctx, x + w * 0.3, base - h - 18, w * 0.4, 22, 3); src(ctx, col); ctx.fill()
    cols = max(2, int(w // 34)); rows = int((h - 30) // 40)
    gw = (w - 24) / cols
    for r in range(rows):
        for c in range(cols):
            on = rnd.random() < lit
            wc = win if (on and night) else (mix(col, WHITE, 0.45) if not night else mix(col, DARK, 0.4))
            if not night and on: wc = (190, 225, 245)
            rr(ctx, x + 12 + c * gw + 4, base - h + 18 + r * 40, gw - 8, 24, 3); src(ctx, wc); ctx.fill()

def skyline(ctx, x0, x1, base, seed, hmin, hmax, palette, night=False, wmin=90, wmax=160):
    rnd = random.Random(seed); x = x0; i = 0
    while x < x1:
        w = rnd.randint(wmin, wmax); h = rnd.randint(hmin, hmax)
        building(ctx, x, base, w, h, rnd.choice(palette), seed=seed * 50 + i, night=night)
        x += w + rnd.randint(6, 22); i += 1

def house(ctx, x, base, w, h, col, tiles=False, seed=0, door=True, roof=(170, 70, 50)):
    rr(ctx, x, base - h, w, h, 4); src(ctx, col); ctx.fill()
    if tiles:
        ctx.save(); rr(ctx, x, base - h, w, h, 4); ctx.clip()
        for yy in range(int(base - h), int(base), 22):
            for xx in range(int(x), int(x + w), 22):
                poly(ctx, [(xx + 11, yy + 2), (xx + 20, yy + 11), (xx + 11, yy + 20), (xx + 2, yy + 11)], (60, 110, 190), 0.55)
        ctx.restore()
    poly(ctx, [(x - 10, base - h), (x + w + 10, base - h), (x + w - 6, base - h - 26), (x + 6, base - h - 26)], roof)
    rr(ctx, x - 6, base - h, w + 12, 10, 3); src(ctx, WHITE); ctx.fill()
    nwin = 2 if w < 200 else 3
    for f in range(2 if h > 240 else 1):
        wy = base - h + 40 + f * 120
        for i in range(nwin):
            wx = x + (i + 0.5) * w / nwin
            if f == 0 and door and i == nwin // 2 and h <= 240: continue
            rr(ctx, wx - 18, wy, 36, 62, 16); src(ctx, (60, 45, 35)); ctx.fill()
            rr(ctx, wx - 24, wy + 58, 48, 8, 3); src(ctx, WHITE); ctx.fill()
    if door:
        dx = x + w / 2
        rr(ctx, dx - 24, base - 92, 48, 92, 20); src(ctx, (95, 60, 40)); ctx.fill()

def street(ctx, y, t, night=False):
    vgrad(ctx, -400, y, W + 800, 900, (150, 150, 158) if not night else (40, 46, 66), (120, 120, 130) if not night else (25, 30, 48))
    rr(ctx, -400, y - 10, W + 800, 26, 4); src(ctx, (205, 205, 210) if not night else (70, 78, 100)); ctx.fill()
    for i in range(-2, 9):
        rr(ctx, i * 180 - (t * 120) % 180, y + 140, 90, 12, 5); src(ctx, WHITE, 0.7); ctx.fill()

def aerial(ctx, t, night=False, seed=5):
    """Vista de cima de uma cidade litorânea, com carros andando."""
    rnd = random.Random(seed)
    ground = (225, 220, 205) if not night else (22, 30, 52)
    ctx.rectangle(-600, -600, W + 1200, H + 1200); src(ctx, ground); ctx.fill()
    # mar à direita
    ctx.new_path(); ctx.move_to(760, -600)
    for yy in range(-600, H + 640, 60): ctx.line_to(760 + math.sin(yy / 260) * 90, yy)
    ctx.line_to(W + 700, H + 600); ctx.line_to(W + 700, -600); ctx.close_path()
    src(ctx, (40, 170, 210) if not night else (10, 40, 80)); ctx.fill()
    ctx.new_path(); ctx.move_to(760, -600)
    for yy in range(-600, H + 640, 60): ctx.line_to(760 + math.sin(yy / 260) * 90, yy)
    src(ctx, (245, 225, 170) if not night else (60, 70, 90)); ctx.set_line_width(46); ctx.stroke()
    blk, st = 170, 46
    for gy in range(-4, 14):
        for gx in range(-4, 6):
            bx, by = gx * (blk + st), gy * (blk + st)
            if bx + blk > 700 + math.sin(by / 260) * 90: continue
            r = random.Random(gx * 31 + gy * 7 + seed)
            if r.random() < 0.1:
                rr(ctx, bx, by, blk, blk, 14); src(ctx, (90, 170, 90) if not night else (20, 50, 40)); ctx.fill()
                for k in range(5): circle(ctx, bx + r.uniform(20, 150), by + r.uniform(20, 150), r.uniform(14, 24), (50, 140, 70) if not night else (15, 40, 30))
                continue
            rr(ctx, bx, by, blk, blk, 10); src(ctx, (200, 195, 185) if not night else (32, 40, 64)); ctx.fill()
            for k in range(4):
                rx, ry = bx + 10 + (k % 2) * 80, by + 10 + (k // 2) * 80
                rc = r.choice([(200, 90, 60), (230, 230, 235), (120, 130, 150), (210, 120, 70), (90, 100, 120)])
                if night: rc = mix(rc, DARK, 0.75)
                rr(ctx, rx, ry, 70, 70, 6); src(ctx, rc); ctx.fill()
                if night and r.random() < 0.7:
                    circle(ctx, rx + 35, ry + 35, 6, (255, 220, 120))
                    circle(ctx, rx + 35, ry + 35, 18, (255, 210, 120), 0.12)
    # carros
    for i in range(26):
        r = random.Random(i * 13 + seed)
        vertical = r.random() < 0.5
        lane = r.randint(-3, 4)
        sp = r.uniform(60, 140) * r.choice([-1, 1])
        if vertical:
            x = lane * (blk + st) - st / 2; y = (r.uniform(0, 2600) + t * sp) % 2600 - 500
            if x > 650: continue
            cw, ch = 16, 30
        else:
            y = lane * (blk + st) - st / 2 + 300; x = (r.uniform(0, 1700) + t * sp) % 1700 - 500
            if x > 680 + math.sin(y / 260) * 90: continue
            cw, ch = 30, 16
        cc = r.choice([(235, 64, 64), (255, 255, 255), (255, 204, 0), (28, 92, 170), (40, 40, 50)])
        rr(ctx, x - cw / 2, y - ch / 2, cw, ch, 5); src(ctx, cc); ctx.fill()
        if night: circle(ctx, x, y, 22, (255, 230, 160), 0.18)

# ---------------- mapa
GEO = json.load(open("br_uf.json"))
NE_COD = ["21", "22", "23", "24", "25", "26", "27", "28", "29"]
def _bbox(cods):
    pts = [p for c in cods for r in GEO[c] for p in r]
    return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
NEBB = _bbox(NE_COD); BRBB = _bbox(list(GEO))

def mapproj(bb, cx, cy, size):
    lo0, lo1, la0, la1 = bb; cl = math.cos(math.radians((la0 + la1) / 2))
    mw, mh = (lo1 - lo0) * cl, (la1 - la0); k = size / max(mw, mh)
    return lambda lo, la: (cx + ((lo - lo0) * cl - mw / 2) * k, cy - ((la - la0) - mh / 2) * k)

def draw_map(ctx, cods, bb, cx, cy, size, fills, base=(60, 110, 180), edge=NAVY, ew=3, others=None):
    P = mapproj(bb, cx, cy, size)
    for c in (others or []) + cods:
        col = fills.get(c, base if c in cods else (40, 70, 120))
        for r in GEO[c]:
            ctx.new_path(); ctx.move_to(*P(*r[0]))
            for lo, la in r[1:]: ctx.line_to(*P(lo, la))
            ctx.close_path(); src(ctx, col); ctx.fill_preserve(); src(ctx, edge); ctx.set_line_width(ew); ctx.stroke()
    return P

def mappin(ctx, x, y, r, col, k=1.0):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    poly(ctx, [(-r * 0.75, -r * 1.4), (r * 0.75, -r * 1.4), (0, 0)], col)
    circle(ctx, 0, -r * 1.9, r, col); circle(ctx, 0, -r * 1.9, r * 0.42, WHITE)
    ctx.restore()

def confetti(ctx, t, t0, seed=9, n=90):
    if t < t0: return
    rnd = random.Random(seed); dt = t - t0
    for i in range(n):
        x = rnd.uniform(0, W) + math.sin(dt * 3 + i) * 30
        y = -50 + (rnd.uniform(0, 1) * 500 + dt * rnd.uniform(380, 640)) - 400
        if y > H: continue
        ctx.save(); ctx.translate(x, y); ctx.rotate(dt * 4 + i)
        ctx.rectangle(-8, -4, 16, 8); src(ctx, rnd.choice([YEL, RED, SKY, WHITE, (40, 200, 120)])); ctx.fill(); ctx.restore()

# ---------------- sertão / cinema (vídeo 10)
def sertao_ground(ctx, y0, y1=2400, c1=(214, 170, 110), c2=(190, 140, 85)):
    vgrad(ctx, -400, y0, W + 800, y1 - y0, c1, c2)
    rnd = random.Random(2)
    for i in range(40):  # rachaduras
        x = rnd.uniform(-300, W + 300); y = rnd.uniform(y0 + 40, y0 + 900)
        pts = [(x, y)]
        for k in range(4): x += rnd.uniform(-40, 40); y += rnd.uniform(8, 26); pts.append((x, y))
        line(ctx, pts, (160, 115, 70), 3, 0.6)

def hills(ctx, base, col=(176, 128, 82), seed=4, h=160):
    rnd = random.Random(seed)
    ctx.new_path(); ctx.move_to(-400, base)
    x = -400
    while x < W + 400:
        x += rnd.uniform(160, 300); ctx.line_to(x, base - rnd.uniform(h * 0.4, h))
    ctx.line_to(W + 400, base); ctx.close_path(); src(ctx, col); ctx.fill()

def cactus(ctx, x, y, h, col=(70, 140, 80)):
    w = h * 0.16
    rr(ctx, x - w / 2, y - h, w, h, w / 2); src(ctx, col); ctx.fill()
    for side, hy, ah in ((-1, 0.55, 0.35), (1, 0.4, 0.42)):
        ax = x + side * w * 1.6
        rr(ctx, min(x, ax) - (0 if side > 0 else w * 0.1), y - h * hy - w * 0.4, abs(ax - x) + w * 0.1, w * 0.8, w * 0.4); src(ctx, col); ctx.fill()
        rr(ctx, ax - w * 0.4, y - h * hy - h * ah, w * 0.8, h * ah, w * 0.4); src(ctx, col); ctx.fill()

def rock(ctx, x, y, s, col=(160, 140, 120)):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s * 0.6)
    circle(ctx, 0, 0, 60, col); circle(ctx, 40, 10, 45, mix(col, (0, 0, 0), 0.1)); ctx.restore()

def sertao_house(ctx, x, base, w, h, col, seed=0):
    house(ctx, x, base, w, h, col, seed=seed, roof=(180, 90, 55))

def camera(ctx, x, y, s=1.0, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for a in (-0.35, 0, 0.35): line(ctx, [(0, -150), (math.sin(a) * 120, 0)], (40, 40, 46), 9)
    rr(ctx, -90, -240, 150, 90, 14); src(ctx, (35, 35, 42)); ctx.fill()
    rr(ctx, 60, -220, 60, 50, 8); src(ctx, (55, 55, 62)); ctx.fill()
    circle(ctx, 125, -195, 26, (20, 20, 26)); circle(ctx, 125, -195, 14, (90, 150, 220))
    for dx in (-50, 20):
        ctx.save(); ctx.translate(dx, -275); ctx.rotate(t * 3); circle(ctx, 0, 0, 38, (35, 35, 42))
        for k in range(4): circle(ctx, math.cos(k * 1.57) * 20, math.sin(k * 1.57) * 20, 8, (90, 90, 100))
        ctx.restore()
    circle(ctx, -70, -225, 7, RED if int(t * 2) % 2 == 0 else (120, 30, 30))
    ctx.restore()

def clapper(ctx, x, y, s, label="", t=0.0, open_=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rr(ctx, -150, -60, 300, 200, 12); src(ctx, (30, 30, 36)); ctx.fill()
    for i in range(3): line(ctx, [(-150, 30 + i * 36), (150, 30 + i * 36)], (90, 90, 100), 3)
    if label:
        sz = fit(ctx, label, 46, 270); text(ctx, label, 0, 66, sz, WHITE)
    ctx.save(); ctx.translate(-150, -60); ctx.rotate(-0.5 * open_)
    rr(ctx, 0, -50, 300, 50, 8); src(ctx, (30, 30, 36)); ctx.fill()
    for i in range(6): poly(ctx, [(i * 50 + 10, -50), (i * 50 + 35, -50), (i * 50 + 15, 0), (i * 50 - 10, 0)], WHITE)
    ctx.restore(); ctx.restore()

def director_chair(ctx, x, y, s=1.0, label="DIRETOR"):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    line(ctx, [(-60, 0), (60, -110)], (120, 80, 40), 10); line(ctx, [(60, 0), (-60, -110)], (120, 80, 40), 10)
    rr(ctx, -70, -120, 140, 20, 4); src(ctx, (150, 40, 40)); ctx.fill()
    rr(ctx, -70, -230, 140, 60, 6); src(ctx, (150, 40, 40)); ctx.fill()
    line(ctx, [(-66, -110), (-66, -240)], (120, 80, 40), 8); line(ctx, [(66, -110), (66, -240)], (120, 80, 40), 8)
    text(ctx, label, 0, -200, 30, WHITE)
    ctx.restore()

def spotlight_beam(ctx, x, y, ang, length=1500, a=0.25):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    g = cairo.LinearGradient(0, 0, 0, -length); g.add_color_stop_rgba(0, 1, 1, 0.85, a); g.add_color_stop_rgba(1, 1, 1, 0.85, 0)
    ctx.new_path(); ctx.move_to(-30, 0); ctx.line_to(-220, -length); ctx.line_to(220, -length); ctx.line_to(30, 0); ctx.close_path(); ctx.set_source(g); ctx.fill(); ctx.restore()

def letreiro(ctx, x, y, s, k=1.0, words=("ROLIÚDE", "NORDESTINA")):
    """Letreiro estilo Hollywood: letras brancas em pé numa encosta; k = fração de letras já de pé."""
    letters = list(words[0]) + [" "] + list(words[1])
    n = len(letters); vis = int(round(k * n))
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    cx = -n * 34
    for i, ch in enumerate(letters):
        if ch != " " and i < vis:
            ox = cx + i * 68; oy = -i * 6
            line(ctx, [(ox, oy + 8), (ox, oy + 40)], (110, 100, 90), 5)
            text(ctx, ch, ox, oy - 30, 96, WHITE, stroke=(90, 80, 70), sw=3)
    ctx.restore()

def car(ctx, x, y, s, col=RED, t=0.0, d=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * d, s)
    rr(ctx, -110, -70, 220, 50, 18); src(ctx, col); ctx.fill()
    rr(ctx, -60, -115, 120, 55, 18); src(ctx, col); ctx.fill()
    rr(ctx, -45, -105, 40, 36, 6); src(ctx, (200, 235, 255)); ctx.fill(); rr(ctx, 5, -105, 40, 36, 6); src(ctx, (200, 235, 255)); ctx.fill()
    for wx in (-65, 65):
        circle(ctx, wx, -20, 26, (30, 30, 36)); circle(ctx, wx, -20, 10, (170, 170, 180))
    ctx.restore()

# ---------------- Sul (vídeo 11)
def araucaria(ctx, x, y, h, col=(40, 110, 70), t=0.0):
    line(ctx, [(x, y), (x, y - h)], (110, 75, 45), h * 0.045)
    sway = math.sin(t * 1.3 + x) * 0.03
    for i in range(4):
        yy = y - h * (0.62 + i * 0.12); w = h * (0.42 - i * 0.07)
        ctx.save(); ctx.translate(x, yy); ctx.rotate(sway)
        ctx.new_path(); ctx.move_to(-w, 6); ctx.curve_to(-w * 0.5, -h * 0.08, w * 0.5, -h * 0.08, w, 6)
        ctx.curve_to(w * 0.5, -h * 0.02, -w * 0.5, -h * 0.02, -w, 6); src(ctx, mix(col, (0, 0, 0), i * 0.06)); ctx.fill()
        ctx.restore()

def suspension_bridge(ctx, x0, x1, deck_y, tower_h, col=(200, 200, 205)):
    rr(ctx, x0, deck_y, x1 - x0, 22, 4); src(ctx, col); ctx.fill()
    tx = [x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7]
    for x in tx: rr(ctx, x - 14, deck_y - tower_h, 28, tower_h + 40, 4); src(ctx, col); ctx.fill()
    # cabos (catenária)
    ctx.new_path(); ctx.move_to(x0, deck_y - 10)
    ctx.curve_to(x0 + 60, deck_y - 40, tx[0] - 60, deck_y - tower_h + 30, tx[0], deck_y - tower_h)
    ctx.curve_to(tx[0] + 120, deck_y - 30, tx[1] - 120, deck_y - 30, tx[1], deck_y - tower_h)
    ctx.curve_to(tx[1] + 60, deck_y - tower_h + 30, x1 - 60, deck_y - 40, x1, deck_y - 10)
    src(ctx, col); ctx.set_line_width(7); ctx.stroke()
    for k in range(1, 18):
        u = k / 18; x = lerp(tx[0], tx[1], u); sag = deck_y - 30 - (deck_y - tower_h - (deck_y - 30)) * (2 * u - 1) ** 2
        line(ctx, [(x, sag), (x, deck_y)], col, 3)

def enxaimel(ctx, x, base, w, h, col=(250, 245, 230), beam=(110, 60, 40), roof=(170, 60, 45)):
    rr(ctx, x, base - h, w, h, 2); src(ctx, col); ctx.fill()
    poly(ctx, [(x - 14, base - h), (x + w + 14, base - h), (x + w / 2, base - h - w * 0.55)], roof)
    for k in range(4): line(ctx, [(x + k * w / 3, base - h), (x + k * w / 3, base)], beam, 8)
    line(ctx, [(x, base - h / 2), (x + w, base - h / 2)], beam, 8)
    for k in range(3):
        xa, xb = x + k * w / 3, x + (k + 1) * w / 3
        line(ctx, [(xa, base - h / 2), (xb, base - h)], beam, 6)
    for k in range(3):
        rr(ctx, x + k * w / 3 + w / 6 - 16, base - h / 2 + 24, 32, 44, 4); src(ctx, (80, 120, 160)); ctx.fill()
    for k in range(5): circle(ctx, x + 14 + k * (w - 28) / 4, base - h / 2 + 76, 8, [RED, YEL, (240, 120, 180)][k % 3])

def coffee_rows(ctx, y0, y1, t=0.0):
    vgrad(ctx, -400, y0, W + 800, y1 - y0, (160, 70, 45), (130, 55, 35))
    rnd = random.Random(8)
    for r in range(8):
        yy = y0 + 30 + r * (y1 - y0) / 8
        for x in range(-300, W + 300, 70):
            circle(ctx, x + (r % 2) * 35, yy, 26 + r * 2, (40, 120, 60)); circle(ctx, x + (r % 2) * 35 + 8, yy - 6, 6, (200, 40, 40))

def greenhouse(ctx, x, base, s=1.0):
    ctx.save(); ctx.translate(x, base); ctx.scale(s, s)
    rr(ctx, -220, -170, 440, 170, 6); src(ctx, (210, 235, 240), 0.9); ctx.fill()
    ctx.new_path(); ctx.arc(0, -170, 140, math.pi, 2 * math.pi); ctx.close_path(); src(ctx, (210, 235, 240), 0.9); ctx.fill()
    ctx.new_path(); ctx.arc(-160, -170, 60, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    ctx.new_path(); ctx.arc(160, -170, 60, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    for k in range(-4, 5): line(ctx, [(k * 50, 0), (k * 50, -170)], WHITE, 5)
    for k in range(1, 4): line(ctx, [(-220, -k * 42), (220, -k * 42)], WHITE, 4)
    for a in range(1, 6):
        ang = math.pi + a * math.pi / 6
        line(ctx, [(0, -170), (math.cos(ang) * 140, -170 + math.sin(ang) * 140)], WHITE, 4)
    ctx.new_path(); ctx.arc(0, -170, 140, math.pi, 2 * math.pi); src(ctx, WHITE); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
