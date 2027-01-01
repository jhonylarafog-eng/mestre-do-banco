# ---------------------------------------------------------------- cenas (Fernando de Noronha)
def twin_hills(ctx, cx, base, s, night=False):
    """dois morros arredondados saindo do mar (inspirado no Morro Dois Irmãos)"""
    col = (60, 130, 70) if not night else (20, 40, 35); sh = (40, 100, 55) if not night else (14, 30, 28)
    for dx, h, w in ((-110, 300, 190), (110, 270, 180)):
        ctx.new_path(); ctx.move_to(cx + (dx - w) * s, base)
        ctx.curve_to(cx + (dx - w * 0.8) * s, base - h * 0.9 * s, cx + (dx - w * 0.3) * s, base - h * s, cx + dx * s, base - h * s)
        ctx.curve_to(cx + (dx + w * 0.3) * s, base - h * s, cx + (dx + w * 0.8) * s, base - h * 0.9 * s, cx + (dx + w) * s, base)
        ctx.close_path(); src(ctx, col); ctx.fill()
        ctx.new_path(); ctx.move_to(cx + (dx + w * 0.15) * s, base); ctx.curve_to(cx + (dx + w * 0.4) * s, base - h * 0.7 * s, cx + (dx + w * 0.7) * s, base - h * 0.5 * s, cx + (dx + w) * s, base)
        ctx.close_path(); src(ctx, sh); ctx.fill()

def beach_bg(ctx, t, night=False, hills=True):
    if night:
        sky(ctx, (8, 14, 40), (30, 40, 80)); rnd = random.Random(3)
        for i in range(60): circle(ctx, rnd.uniform(-200, W + 200), rnd.uniform(-100, 1000), rnd.uniform(1.5, 3.5), WHITE, 0.5 + 0.5 * abs(math.sin(t * 2 + i)))
        circle(ctx, 820, 720, 56, (240, 240, 220))
        sea(ctx, 1150, 1450, t, (20, 50, 90), (10, 30, 60))
    else:
        sky(ctx, (80, 180, 245), (210, 240, 252)); sun(ctx, 860, 700, 66, t); clouds(ctx, t, 780, seed=6, n=3, speed=12)
        sea(ctx, 1150, 1450, t, (40, 190, 200), (20, 140, 170))
    if hills: twin_hills(ctx, 700, 1160, 0.75, night)
    sand(ctx, 1440, 2400)

def town_hall(ctx, cx, base, s=1.0):
    ctx.save(); ctx.translate(cx, base); ctx.scale(s, s)
    rr(ctx, -260, -300, 520, 300, 6); src(ctx, (245, 235, 215)); ctx.fill()
    poly(ctx, [(-290, -300), (0, -400), (290, -300)], (210, 190, 160))
    for i in range(5): rr(ctx, -220 + i * 100, -280, 40, 280, 6); src(ctx, WHITE); ctx.fill()
    rr(ctx, -50, -140, 100, 140, 10); src(ctx, (120, 80, 50)); ctx.fill()
    line(ctx, [(0, -400), (0, -520)], (120, 120, 130), 6); rr(ctx, 0, -520, 90, 56, 4); src(ctx, (0, 151, 57)); ctx.fill()
    poly(ctx, [(10, -492), (45, -512), (80, -492), (45, -472)], (254, 221, 0)); circle(ctx, 45, -492, 11, (0, 39, 118))
    rr(ctx, -200, -370, 400, 50, 8); src(ctx, (40, 60, 100)); ctx.fill(); text(ctx, "PREFEITURA", 0, -346, 36, WHITE)
    ctx.restore()

def big_x(ctx, cx, cy, r, k):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    for a in (1, -1): line(ctx, [(-r, -r * a), (r, r * a)], RED, 34)
    ctx.restore()

def stamp(ctx, s, x, y, k, col=RED, rot=-0.12, size=64):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k)
    w = tw(ctx, s, size) + 70
    rr(ctx, -w / 2, -size * 0.9, w, size * 1.8, 18); src(ctx, WHITE, 0.92); ctx.fill()
    rr(ctx, -w / 2, -size * 0.9, w, size * 1.8, 18); src(ctx, col); ctx.set_line_width(8); ctx.stroke()
    text(ctx, s, 0, 2, size, col); ctx.restore()

def ballot_box(ctx, cx, base, s, t, t_vote):
    ctx.save(); ctx.translate(cx, base); ctx.scale(s, s)
    rr(ctx, -150, -220, 300, 220, 16); src(ctx, (225, 228, 235)); ctx.fill()
    rr(ctx, -150, -220, 300, 50, 14); src(ctx, (40, 60, 100)); ctx.fill()
    rr(ctx, -60, -205, 120, 14, 6); src(ctx, DARK); ctx.fill()
    text(ctx, "URNA", 0, -110, 50, (40, 60, 100))
    for k in range(4):
        p = ((t - t_vote) * 0.9 - k * 0.35) % 1.4
        if t >= t_vote and p < 1:
            y = lerp(-420, -205, eo(p)); rr(ctx, -30, y - 40, 60, 80, 6); src(ctx, WHITE, 1 - p * 0.5); ctx.fill()
    ctx.restore()

def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.08 - 0.05 * eo(lt / 3.0))
    beach_bg(ctx, t, hills=False)
    town_hall(ctx, 540, 1460, 1.0)
    ctx.restore()
    crowd(ctx, 5, 90, W - 90, 1840, 1.05, t, seed=3, pose="think")
    tx = WK(0, "prefeito")
    if t >= tx: big_x(ctx, 540, 1170, 190, eob((t - tx) / 0.35))
    titles(ctx, [("TEM +3 MIL MORADORES", 92, WHITE), ("E NÃO TEM PREFEITO?", 100, YEL)], k=1.0, y=500)
    if t >= WK(0, "vereador"): pop_pill(ctx, t, WK(0, "vereador"), "NEM VEREADOR", 760, 56, RED)

def sc_distrito(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (250, 235, 200), (240, 200, 150))
    rnd = random.Random(2)
    for i in range(14): circle(ctx, rnd.uniform(0, W), rnd.uniform(700, 1900), rnd.uniform(30, 60), (255, 255, 255), 0.25)
    # cartões: CIDADE (riscado) e DISTRITO ESTADUAL
    k1 = eob((t - S(1) - 0.05) / 0.4)
    if k1 > 0:
        ctx.save(); ctx.translate(540, 800); ctx.scale(k1, k1)
        rr(ctx, -330, -100, 660, 200, 34); src(ctx, WHITE); ctx.fill(); text(ctx, "CIDADE", 0, 0, 96, NAVY)
        tc = WK(1, "cidade")
        if t >= tc: kk = clamp((t - tc) / 0.3); line(ctx, [(-260, 0), (-260 + 520 * kk, 0)], RED, 18)
        ctx.restore()
    td = WK(1, "distrito")
    if t >= td - 0.05:
        k2 = eob((t - td + 0.05) / 0.4); ctx.save(); ctx.translate(540, 1030); ctx.scale(k2, k2)
        rr(ctx, -430, -110, 860, 220, 40); src(ctx, (40, 60, 100)); ctx.fill()
        text(ctx, "DISTRITO ESTADUAL", 0, 0, fit(ctx, "DISTRITO ESTADUAL", 92, 800), YEL); ctx.restore()
    titles(ctx, [("NEM É CONSIDERADO", 96, WHITE), ("UMA CIDADE", 110, YEL)], k=clamp((t - S(1) + 0.1) / 0.5) * 1.0, y=500)
    if t >= WK(1, "único"): stamp(ctx, "ÚNICO DO BRASIL", 540, 1245, eob((t - WK(1, "único")) / 0.35))
    person(ctx, 200, 1840, 1.15, (198, 134, 88), (40, 160, 110), (40, 50, 80), (20, 14, 10), style="cap", pose="point", facing=1, t=t)

def sc_admin(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (230, 225, 215), (200, 190, 175))
    rr(ctx, -20, 1380, W + 40, 600, 0); src(ctx, (150, 110, 80)); ctx.fill()
    # mesa e documento
    rr(ctx, 180, 1250, 720, 40, 10); src(ctx, (120, 80, 50)); ctx.fill(); rr(ctx, 220, 1290, 30, 200, 6); src(ctx, (100, 70, 45)); ctx.fill(); rr(ctx, 830, 1290, 30, 200, 6); src(ctx, (100, 70, 45)); ctx.fill()
    ti = WK(2, "indicada")
    person(ctx, 300, 1840, 1.2, (241, 194, 150), (40, 60, 100), (40, 40, 50), (120, 120, 120), style="short", pose="point" if t >= ti else "stand", facing=1, t=t, label="GOV")
    person(ctx, 780, 1840, 1.2, (198, 134, 88), (240, 240, 245), (40, 50, 80), (20, 14, 10), style="short", pose="wave" if t >= ti + 0.5 else "stand", facing=-1, t=t)
    if t >= ti:
        k = clamp((t - ti) / 0.8); x = lerp(360, 700, eo(k)); y = 1180 - math.sin(k * math.pi) * 80
        rr(ctx, x - 50, y - 64, 100, 128, 8); src(ctx, WHITE); ctx.fill()
        for j in range(4): line(ctx, [(x - 34, y - 40 + j * 22), (x + 34, y - 40 + j * 22)], (150, 150, 160), 4)
    titles(ctx, [("QUEM ADMINISTRA", 100, WHITE)], k=clamp((t - S(2) + 0.1) / 0.5) * 1.0, y=500)
    if t < WK(2, "assembleia"): pop_pill(ctx, t, ti, "INDICADO PELO GOVERNADOR", 640, 52, (40, 60, 100))
    else:
        pop_pill(ctx, t, WK(2, "assembleia"), "APROVADO PELA ASSEMBLEIA", 640, 52, (40, 160, 110))
        stamp(ctx, "APROVADO", 540, 980, eob((t - WK(2, "assembleia")) / 0.35), col=(40, 160, 110))

def sc_voto(ctx, t, lt):
    vgrad(ctx, 0, 0, W, H, (215, 235, 245), (180, 210, 230))
    rr(ctx, -20, 1400, W + 40, 600, 0); src(ctx, (170, 170, 180)); ctx.fill()
    tv = WK(3, "votam")
    ballot_box(ctx, 540, 1320, 1.0, t, tv)
    crowd(ctx, 5, 90, W - 90, 1840, 1.05, t, seed=7, pose="stand")
    ts = WK(3, "sete")
    if t >= ts:
        n = min(7, 1 + int((t - ts) / 0.12))
        for i in range(n):
            x = 120 + i * 140; k = eob((t - ts - i * 0.12) / 0.3)
            ctx.save(); ctx.translate(x, 900); ctx.scale(k, k)
            circle(ctx, 0, -40, 34, (241, 194, 150)); rr(ctx, -42, -4, 84, 90, 26); src(ctx, SHIRTS[i % len(SHIRTS)]); ctx.fill()
            ctx.restore()
    titles(ctx, [("OS MORADORES VOTAM EM", 88, WHITE), ("7 CONSELHEIROS", 110, YEL)], k=clamp((t - S(3) + 0.1) / 0.5) * 1.0, y=500, gap=115)
    pop_pill(ctx, t, WK(3, "fiscalizam"), "QUE FISCALIZAM A ADMINISTRAÇÃO", 1020, 44, (40, 60, 100))

def sc_mapa(ctx, t, lt):
    map_bg(ctx)
    P0 = mapproj(BRBB, 540, 1010, 800)
    cx_, cy_ = P0(-34.0, -6.0)
    z = 1.0 + 4.2 * eio(lt / 1.3)
    ctx.save(); ctx.translate(540, 1000); ctx.scale(z, z); ctx.translate(-lerp(540, cx_, (z - 1) / 4.2), -lerp(1010, cy_, (z - 1) / 4.2))
    hi = {"24": (60, 130, 210)} if t < WK(4, "pernambuco") else {"26": (230, 160, 40)}
    P = draw_map(ctx, list(GEO), BRBB, 540, 1010, 800, hi, base=(50, 100, 175), edge=(16, 40, 86), ew=3 / z)
    pts = {k: ctx.user_to_device(*P(*v)) for k, v in (("nor", NOR), ("nat", NAT), ("rec", REC))}
    ctx.restore()
    (nx, ny), (ax, ay), (rx, ry) = pts["nor"], pts["nat"], pts["rec"]
    kq = eob((t - S(4) - 0.2) / 0.4)
    if t >= S(4) + 0.2:
        circle(ctx, nx, ny, 26 * kq, YEL); text(ctx, "?", nx, ny - 60, 60, YEL, stroke=DARK, sw=7)
    tp = WK(4, "perto")
    if t >= tp:
        k = clamp((t - tp) / 0.6); ctx.save(); ctx.set_dash([20, 14]); line(ctx, [(nx, ny), (lerp(nx, ax, k), lerp(ny, ay, k))], (120, 200, 255), 7); ctx.restore()
        circle(ctx, ax, ay, 14, WHITE); text(ctx, "NATAL (RN)", ax - 20, ay - 50, 40, WHITE, stroke=DARK, sw=6, anchor="r")
    tpe = WK(4, "pernambuco")
    if t >= tpe - 0.3:
        k = clamp((t - tpe + 0.3) / 0.6); ctx.save(); ctx.set_dash([20, 14]); line(ctx, [(nx, ny), (lerp(nx, rx, k), lerp(ny, ry, k))], (240, 170, 60), 7); ctx.restore()
        circle(ctx, rx, ry, 14, WHITE); text(ctx, "RECIFE (PE)", rx - 20, ry + 50, 40, WHITE, stroke=DARK, sw=6, anchor="r")
    titles(ctx, [("FICA MAIS PERTO DO RN", 92, WHITE)], k=clamp((t - S(4) + 0.1) / 0.5) * 1.0, y=500)
    pop_pill(ctx, t, tpe, "MAS É DE PERNAMBUCO", 640, 56, (230, 140, 30))

def sc_susp(ctx, t, lt):
    z = 1.0 + 0.4 * eio(lt / 2.0) ** 2; shake = math.sin(t * 60) * 4 * clamp((lt - 0.8) / 1.2)
    ctx.save(); cam(ctx, z, shake, 0); beach_bg(ctx, t, night=True); ctx.restore()
    for i in range(2): spotlight_beam(ctx, 300 + i * 480, 1900, math.sin(t * 1.3 + i * 2) * 0.5, 1500, 0.28)
    crowd(ctx, 9, -40, W + 40, 1820, 1.0, t, seed=5, pose="stand", look=0)
    titles(ctx, [("ESSE LUGAR É", 116, YEL)], k=clamp(lt / 0.5) * 1.0, y=520)
    e0 = WK(5, "é"); e1 = WK(5, "é", end=True)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 800); s = 1 + 0.05 * math.sin(t * 10) + 0.25 * clamp((t - e1) / 1.1); ctx.scale(s, s)
        text(ctx, "?" * n, 0, 0, 180, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_rev(ctx, t, lt):
    ctx.save(); cam(ctx, 1.15 - 0.1 * eo(lt / 1.5), 0, 20); beach_bg(ctx, t); ctx.restore()
    palm(ctx, 110, 1500, 420, t); palm(ctx, 990, 1520, 380, t, lean=-0.15)
    crowd(ctx, 6, 40, W - 40, 1830, 1.05, t, seed=12, pose="cheer")
    confetti(ctx, t, REV_T, seed=4, n=60)
    k = eob((t - REV_T) / 0.4)
    if t >= REV_T:
        ctx.save(); ctx.translate(W / 2, 580); ctx.scale(k, k); ctx.translate(-W / 2, -580)
        rr(ctx, 60, 420, 960, 330, 44); src(ctx, DARK, 0.88); ctx.fill()
        rr(ctx, 60, 420, 960, 330, 44); src(ctx, YEL); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "FERNANDO", W / 2, 500, 104, YEL); text(ctx, "DE NORONHA", W / 2, 600, 92, YEL)
        pill(ctx, "PERNAMBUCO", W / 2, 690, 34, (230, 140, 30), WHITE, padx=26, pady=8, font="Poppins")
        ctx.restore()
    t7 = S(7)
    if t >= WK(7, "vinte"):
        kk = eob((t - WK(7, "vinte")) / 0.4); ctx.save(); ctx.translate(540, 900); ctx.scale(kk, kk)
        pill(ctx, "21 ILHAS E ILHOTAS", 0, 0, 54, (20, 140, 170), WHITE); ctx.restore()
    if t >= WK(7, "três"):
        tt = WK(7, "três"); kk = eob((t - tt) / 0.4); v = POP * eo((t - tt) / 0.8)
        ctx.save(); ctx.translate(540, 1060); ctx.scale(kk, kk)
        rr(ctx, -330, -90, 660, 180, 40); src(ctx, DARK, 0.85); ctx.fill()
        text(ctx, fmt(v) + " MORADORES", 0, -18, 74, WHITE); text(ctx, "IBGE, Censo 2022", 0, 50, 30, SKY, font="Poppins"); ctx.restore()
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (225, 240, 235), (200, 225, 215))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); ctx.translate(-200, 0); beach_bg(ctx, t); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (141, 85, 50), (255, 204, 0), (40, 50, 80), (20, 14, 10), style="short", pose="phone", facing=1, t=t)
    cms = ["NÃO SABIA DISSO!", "JÁ FUI PRA NORONHA", "QUE LUGAR LINDO", "ACHAVA QUE ERA CIDADE"]
    for i, s in enumerate(cms):
        t0 = S(8) + 0.4 + i * 0.5; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 860, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 640 + (i % 2) * 50 - 25
            sz = 46; w = tw(ctx, s, sz) + 140
            if w > 760: sz = 36; w = tw(ctx, s, sz) + 140
            x = min(x, W - 20 - w / 2)
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a)
            text(ctx, s, x + 30, y, sz, NAVY, a=a)
    titles(ctx, [("VOCÊ CONHECIA", 96, WHITE), ("ESSA HISTÓRIA?", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    pop_pill(ctx, t, WK(8, "comenta"), "COMENTA AÍ", 755, 70, RED)

SCENES = [
    (0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, S(2) - 0.15, sc_distrito), (S(2) - 0.15, S(3) - 0.15, sc_admin), (S(3) - 0.15, S(4) - 0.15, sc_voto),
    (S(4) - 0.15, S(5) - 0.15, sc_mapa), (S(5) - 0.15, REV_T, sc_susp), (REV_T, S(8) - 0.15, sc_rev), (S(8) - 0.15, TOTAL + 0.1, sc_comment)]
TR = 0.32
NO_TR = {REV_T}

def frame(ctx, t):
    for i, (a, b, f) in enumerate(SCENES):
        if a <= t < b: break
    lt = t - a
    if i > 0 and lt < TR and a not in NO_TR:
        pa, pb, pf = SCENES[i - 1]
        pf(ctx, t, t - pa)
        r = eo(lt / TR) * 1300
        ctx.save(); ctx.new_path(); ctx.arc(W / 2, H / 2, max(r, 1), 0, 2 * math.pi); ctx.clip(); f(ctx, t, lt); ctx.restore()
    else:
        f(ctx, t, lt)
    header(ctx)
    captions(ctx, t)

