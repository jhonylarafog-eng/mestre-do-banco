# Vídeo 12 (TESTE, 24/12): como um osso quebrado se recupera — estilo 3D (células, osso, sangue)
import json, math, random, subprocess, sys
import cairocffi as cairo
from lib import *

TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
def S(n): return LINES[n]["start"]
def WT(n, i): return S(n) + LINES[n]["words"][i][1]
def WE(n, i): return S(n) + LINES[n]["words"][i][2]

# fatos (2+ fontes cada, ver README): coágulo em poucas horas; inflamação nos primeiros dias; vasos novos trazem
# células de reparo; calo mole (cartilagem e fibras); calo duro a partir da ~3ª semana; remodelação por meses
# (osteoclastos desmancham, osteoblastos constroem). Fontes: MSD Manuals, Radiopaedia, NIH/StatPearls, OpenStax.
from body import *
REV_T = S(7) - 0.07   # voz começa ~70 ms antes do tempo da palavra (conferido pela energia do áudio)

def cam(ctx, z=1.0, px=0, py=0, rot=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + px, cy + py); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- overlays
SOURCE = "Fonte: MSD Manuals · Radiopaedia · NIH"
def header(ctx):
    sw = max(500, tw(ctx, SOURCE, 26, "Poppins") + 60)
    rr(ctx, W / 2 - sw / 2, 262, sw, 112, 30); src(ctx, DARK, 0.72); ctx.fill()
    a, b = "RAIO-X ", "DAS CIDADES"; wa = tw(ctx, a, 46); wb = tw(ctx, b, 46); x0 = W / 2 - (wa + wb) / 2
    text(ctx, a, x0, 300, 46, YEL, anchor="l"); text(ctx, b, x0 + wa, 300, 46, WHITE, anchor="l")
    text(ctx, SOURCE, W / 2, 350, 26, SKY, font="Poppins")

def caption(ctx, t, n, size=80):
    ws = LINES[n]["words"]; st = S(n)
    # blocos que NUNCA atravessam o fim de uma frase (pedido do dono, 22/12):
    # "MUITA GENTE CHUTA SALVADOR." / "MAS O ÚLTIMO" ... nunca "SALVADOR. MAS".
    # Cada frase vira blocos de 3 palavras; se sobrar 1 palavra sozinha, ela junta no bloco anterior (fica com 4).
    chunks, sent = [], []
    for i, w in enumerate(ws):
        sent.append(i)
        if w[0].rstrip().endswith((".", "?", "!", "…")) or i == len(ws) - 1:
            part = [sent[k:k + 3] for k in range(0, len(sent), 3)]
            if len(part) > 1 and len(part[-1]) == 1:
                last = part.pop(); part[-1] += last
            chunks += part; sent = []
    cur = None
    for ch in chunks:
        if st + ws[ch[0]][1] - 0.05 <= t: cur = ch
    if cur is None: return
    parts = [ws[i][0].upper() for i in cur]
    size = fit(ctx, " ".join(parts), size, 960)
    rr(ctx, -20, 1420 - size * 0.9, W + 40, size * 1.8, 0); src(ctx, DARK, 0.55); ctx.fill()
    gap = size * 0.26
    tot = sum(tw(ctx, p, size) for p in parts) + gap * (len(parts) - 1); x = W / 2 - tot / 2
    for i, p in zip(cur, parts):
        on = st + ws[i][1] - 0.03 <= t and (i == len(ws) - 1 or t < st + ws[i + 1][1] - 0.03)
        x += text(ctx, p, x, 1420, size, YEL if on else WHITE, stroke=DARK, sw=9, anchor="l") + gap

def captions(ctx, t):
    for n in range(len(LINES)):
        end = S(n) + LINES[n]["dur"] + 0.35
        if n + 1 < len(LINES): end = min(end, S(n + 1) - 0.02)
        if S(n) - 0.05 <= t < end: caption(ctx, t, n)

def titles(ctx, lines, k=1.0, y=500, gap=108):
    for i, (s, size, col) in enumerate(lines):
        kk = eob((k - i * 0.15) / 0.85) if isinstance(k, float) else 1
        if kk <= 0: continue
        ctx.save(); ctx.translate(W / 2, y + i * gap); ctx.scale(kk, kk)
        size = fit(ctx, s, size, 940)
        text(ctx, s, 0, 0, size, col, stroke=DARK, sw=11); ctx.restore()

def eyes(ctx, x, y, s, look=1, a=1.0):
    for dx in (-1, 1):
        circle(ctx, x + dx * 11 * s, y, 8 * s, WHITE, a); circle(ctx, x + dx * 11 * s + 2.5 * s * look, y + 1 * s, 4.2 * s, (20, 20, 30), a)

def stage_label(ctx, t, t0, num, title, sub=None, t_sub=None):
    k = eob((t - t0) / 0.4)
    if k <= 0: return
    ctx.save(); ctx.translate(W / 2, 520); ctx.scale(k, k)
    sz = fit(ctx, title, 92, 860)
    text(ctx, title, 0, 0, sz, WHITE, stroke=DARK, sw=10)
    circle(ctx, -tw(ctx, title, sz) / 2 - 70, 0, 46, YEL); text(ctx, str(num), -tw(ctx, title, sz) / 2 - 70, 2, 60, NAVY)
    ctx.restore()
    if sub and t >= t_sub:
        k2 = eob((t - t_sub) / 0.35); ctx.save(); ctx.translate(W / 2, 640); ctx.scale(k2, k2); pill(ctx, sub, 0, 0, 50, RED, WHITE); ctx.restore()

# ---------------------------------------------------------------- cenas
def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.15 - 0.1 * eo(lt / 3.5), 0, 40); xray_arm(ctx, t); ctx.restore()
    k = eob((lt + 0.35) / 0.5)
    ctx.save(); ctx.translate(820, 860 - abs(math.sin(lt * 4)) * 18); ctx.scale(k, k)
    circle(ctx, 0, 0, 90, RED); circle(ctx, 0, 0, 66, WHITE); text(ctx, "?", 0, 4, 110, RED); ctx.restore()
    rr(ctx, 70, 430, 330, 100, 20); src(ctx, (20, 50, 90), 0.85); ctx.fill()
    text(ctx, "RAIO-X", 235, 482, 70, SKY)

RCELLS = [(random.Random(i).uniform(0, 1), random.Random(i + 99).uniform(0, 1), random.Random(i + 7).uniform(0, 6.28)) for i in range(70)]
DEBRIS = [(random.Random(i * 3).uniform(GAP_L - 10, GAP_R + 10), random.Random(i * 5).uniform(BONE_T + 40, BONE_B - 40)) for i in range(14)]
def gap_xy(u, v):
    y = lerp(BONE_T + 30, BONE_B - 30, v); return lerp(GAP_L - 20, GAP_R + 20, u), y

CAMK = None
def inside_cam(t):
    keys = [(S(1) - 0.2, 1.75, 0, 30), (S(2), 1.55, 0, 30), (S(3), 1.4, 0, 30), (S(4), 1.15, 0, 20), (S(5), 1.0, 0, 0), (S(6), 0.95, 0, 0)]
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if t < b[0]:
            k = eio((t - a[0]) / (b[0] - a[0])); return lerp(a[1], b[1], k), lerp(a[2], b[2], k), lerp(a[3], b[3], k)
    return keys[-1][1:]

def draw_bone_world(ctx, t, show_cells=True):
    hem = clamp((t - WT(1, 4)) / 2.6)
    soft = clamp((t - WT(4, 3)) / 1.6); hard = clamp((t - WT(5, 8)) / 2.0)
    tissue_bg(ctx, t)
    bone_piece(ctx, -1); bone_piece(ctx, 1)
    # vasos rompidos nas pontas
    for side, x in ((-1, GAP_L - 60), (1, GAP_R + 60)):
        for yy in (BONE_T + 200, BONE_B - 200):
            tube(ctx, [(x - side * 300, yy + 10), (x - side * 120, yy - 6), (x, yy)], 22)
    # conteúdo do espaço da fratura
    ctx.save(); gap_path(ctx); ctx.clip()
    ctx.rectangle(0, 0, W, H); src(ctx, (60, 8, 20)); ctx.fill()
    if show_cells:
        n = int(len(RCELLS) * hem); fade = 1 - soft
        for i, (u, v, r0) in enumerate(RCELLS[:n]):
            x, y = gap_xy(u, v); y += math.sin(t * 1.5 + i) * 4
            red_cell(ctx, x, y, 26, r0 + t * 0.3, 0.45 + 0.4 * abs(math.sin(r0)), a=fade)
        if t >= WT(1, 10):
            kf = clamp((t - WT(1, 10)) / 0.8) * (1 - soft); rnd = random.Random(4)
            for i in range(22):
                x0, y0 = gap_xy(rnd.random(), rnd.random()); x1, y1 = gap_xy(rnd.random(), rnd.random())
                line(ctx, [(x0, y0), (lerp(x0, x1, kf), lerp(y0, y1, kf))], (250, 220, 150), 3, 0.8 * kf)
    if soft > 0:
        col = mix((120, 170, 230), (245, 235, 210), hard)
        gap_path(ctx); src(ctx, col, 0.85 * soft); ctx.fill()
        rnd = random.Random(6)
        for i in range(16):
            x0, y0 = gap_xy(0, rnd.random()); line(ctx, [(x0, y0), (x0 + 200, y0 + rnd.uniform(-40, 40))], mix((200, 230, 255), (255, 250, 235), hard), 4, 0.7 * soft)
    ctx.restore()
    # calo externo (anel)
    if soft > 0:
        collar_path(ctx, soft); col = mix((120, 170, 230), (245, 235, 210), hard)
        ctx.set_source(radial(ctx, (GAP_L + GAP_R) / 2, (BONE_T + BONE_B) / 2, 420, [(0, mix(col, WHITE, 0.3), 0.9), (1, col, 0.9)])); ctx.fill()
    if hard > 0 and t < S(6) + 1:
        rnd = random.Random(11)
        for i in range(18):
            x, y = gap_xy(rnd.uniform(-0.8, 1.8), rnd.uniform(-0.2, 1.2)); tw_ = 0.5 + 0.5 * math.sin(t * 8 + i)
            sparkle(ctx, x, y, 22, hard * tw_ * (1 - clamp((t - S(6)) / 1)))
    return hem, soft, hard

def sc_inside(ctx, t, lt):
    z, px, py = inside_cam(t)
    ctx.save(); cam(ctx, z, px, py, cx=(GAP_L + GAP_R) / 2, cy=(BONE_T + BONE_B) / 2)
    hem, soft, hard = draw_bone_world(ctx, t)
    # inflamação: brilho vermelho + restos + células de defesa
    if S(2) - 0.2 <= t < S(4) + 0.5:
        ki = clamp((t - WT(2, 5)) / 0.6) * (1 - clamp((t - S(3)) / 1.5))
        if ki > 0: fuzzy(ctx, (GAP_L + GAP_R) / 2, (BONE_T + BONE_B) / 2, 520, (255, 60, 40), 0.35 * ki * (0.8 + 0.2 * math.sin(t * 5)))
        clean = clamp((t - WT(2, 13)) / 1.2)
        for i, (x, y) in enumerate(DEBRIS):
            if i / len(DEBRIS) < clean: continue
            ctx.save(); ctx.translate(x, y); ctx.rotate(i); poly(ctx, [(-14, -8), (10, -12), (16, 6), (-6, 14)], (150, 140, 130)); ctx.restore()
        kw = clamp((t - WT(2, 8) + 0.2) / 1.2)
        for i in range(5):
            sx, sy = (GAP_L - 380 + i * 30, BONE_T - 140 + i * 60) if i % 2 == 0 else (GAP_R + 380 - i * 30, BONE_B + 120 - i * 40)
            tx_, ty_ = gap_xy(0.2 + 0.15 * i, 0.15 + 0.17 * i)
            x, y = lerp(sx, tx_, eo(kw)), lerp(sy, ty_, eo(kw))
            fade = 1 - clamp((t - S(3) - 0.8) / 1.0)
            if fade > 0: white_cell(ctx, x, y, 48, t, seed=i, a=fade); eyes(ctx, x, y - 6, 1.1, 1 if i % 2 == 0 else -1, fade)
    # vasos novos + células de reparo
    if t >= WT(3, 5) - 0.2 and t < S(6):
        kv = clamp((t - WT(3, 5)) / 1.4)
        for j, (y0, dy) in enumerate(((BONE_T + 200, 120), (BONE_B - 200, -120))):
            pts = [(GAP_L - 60 + (GAP_R - GAP_L + 120) * u * kv, y0 + math.sin(u * 3.14) * dy * kv) for u in [i / 12 for i in range(13)]]
            tube(ctx, pts, 18, (190, 30, 50), 1 - soft * 0.6)
        kb = clamp((t - WT(3, 9)) / 1.6)
        for i in range(4):
            u = clamp(kb * 1.2 - i * 0.12); x = lerp(GAP_L - 260, GAP_L + 20 + i * 30, eo(u)); y = BONE_T + 230 + i * 90
            if u > 0:
                fb = 1 - clamp((t - S(5)) / 1.0)
                if fb > 0: builder_cell(ctx, x, y, 1.1, t, seed=i, a=fb); eyes(ctx, x - 6, y - 4, 0.9, 1, fb)
    ctx.restore()
    if t < S(2) - 0.1: stage_label(ctx, t, S(1) - 0.1, 1, "COÁGULO", "EM POUCAS HORAS", WT(1, 1))
    elif t < S(3) - 0.1: stage_label(ctx, t, S(2) - 0.1, 2, "INFLAMAÇÃO", "PRIMEIROS DIAS", WT(2, 1))
    elif t < S(4) - 0.1: stage_label(ctx, t, S(3) - 0.1, 3, "VASOS NOVOS", "CÉLULAS DE REPARO", WT(3, 9))
    elif t < S(5) - 0.1: stage_label(ctx, t, S(4) - 0.1, 4, "CALO MOLE", "CARTILAGEM + FIBRAS", WT(4, 8))
    else: stage_label(ctx, t, S(5) - 0.1, 5, "CALO DURO", "A PARTIR DA 3ª SEMANA", WT(5, 3))

def sc_susp(ctx, t, lt):
    z = 0.95 - 0.15 * eio(lt / 2.0)
    ctx.save(); cam(ctx, z, 0, 0, cx=(GAP_L + GAP_R) / 2, cy=(BONE_T + BONE_B) / 2); draw_bone_world(ctx, t, show_cells=False); ctx.restore()
    dk = clamp((t - WT(6, 9)) / 0.8)
    ctx.rectangle(0, 0, W, H); src(ctx, (5, 5, 15), 0.75 * dk); ctx.fill()
    titles(ctx, [("ACABAMENTO", 100, WHITE), ("PODE LEVAR MESES", 96, YEL)], k=clamp((t - S(6)) / 0.5) * 1.0, y=500, gap=112)
    if dk > 0:
        for i, (x, col) in enumerate(((330, (180, 90, 200)), (750, (90, 160, 235)))):
            spotlight_beam(ctx, x, 1300, 0, 900, 0.25 * dk)
            ctx.save(); ctx.translate(x, 1060); s = dk * (1 + 0.06 * math.sin(t * 9 + i)); ctx.scale(s, s)
            blob_path(ctx, 0, 0, 120, t, seed=i * 3, amp=0.1); src(ctx, (15, 15, 25)); ctx.fill()
            text(ctx, "?", 0, 4, 140, col); ctx.restore()

def sc_reveal(ctx, t, lt):
    # metade de cima: osteoclasto desmanchando o excesso
    ctx.save(); ctx.rectangle(0, 0, W, 1040); ctx.clip()
    tissue_bg(ctx, t, (90, 30, 90), (20, 6, 26), seed=3, n=20)
    eat = clamp((t - WT(7, 3)) / 3.0)
    rr(ctx, -50, 900, W + 100, 200, 10); ctx.set_source(radial(ctx, W / 2, 1000, 700, [(0, (250, 242, 222), 1), (1, (215, 195, 160), 1)])); ctx.fill()
    ctx.new_path(); ctx.move_to(200, 905); ctx.curve_to(380, 905 - 150 * (1 - eat), 700, 905 - 150 * (1 - eat), 880, 905); ctx.close_path()
    src(ctx, (240, 228, 205)); ctx.fill()
    ox = 540 + math.sin(t * 2) * 30
    osteoclast(ctx, ox, 760 - 60 * (1 - eat), 150, t); eyes(ctx, ox, 700 - 60 * (1 - eat), 1.6, 0)
    for i in range(6):
        p = ((t * 0.8 + i / 6) % 1)
        circle(ctx, ox - 120 + i * 45, 860 - p * 200, 7, (250, 240, 220), 1 - p)
    ctx.restore()
    # metade de baixo: osteoblastos construindo
    ctx.save(); ctx.rectangle(0, 1040, W, H); ctx.clip()
    tissue_bg(ctx, t, (40, 70, 120), (8, 16, 36), seed=4, n=20)
    built = clamp((t - WT(7, 10)) / 2.0)
    rr(ctx, -50, 1640, W + 100, 300, 10); src(ctx, (235, 222, 195)); ctx.fill()
    nb = int(12 * built)
    for i in range(nb):
        rr(ctx, 60 + i * 80, 1590, 74, 48, 8); src(ctx, (250, 240, 220)); ctx.fill()
    for i in range(5):
        x = 140 + i * 200; y = 1540 + math.sin(t * 3 + i) * 8
        builder_cell(ctx, x, y, 1.4, t, seed=i); eyes(ctx, x - 6, y - 6, 1.1, 1)
    ctx.restore()
    line(ctx, [(0, 1040), (W, 1040)], WHITE, 6)
    k1 = eob((t - REV_T) / 0.4)
    if k1 > 0:
        ctx.save(); ctx.translate(W / 2, 470); ctx.scale(k1, k1); text(ctx, "OSTEOCLASTOS", 0, 0, 100, (240, 170, 250), stroke=DARK, sw=10); ctx.restore()
        if t >= WT(7, 3): pill(ctx, "DESMANCHAM O QUE SOBROU", W / 2, 580, 46, (150, 60, 170), WHITE)
    if t >= WT(7, 10) - 0.1:
        k2 = eob((t - WT(7, 10) + 0.1) / 0.4)
        ctx.save(); ctx.translate(W / 2, 1140); ctx.scale(k2, k2); text(ctx, "OSTEOBLASTOS", 0, 0, 100, SKY, stroke=DARK, sw=10); ctx.restore()
        if t >= WT(7, 12): pill(ctx, "CONSTROEM OSSO NOVO", W / 2, 1250, 46, BLUE, WHITE)
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (250, 225, 190), (235, 200, 160))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    rr(ctx, 140, 780, 420, 440, 12); src(ctx, (120, 190, 240)); ctx.fill()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (198, 134, 88), (235, 64, 64), (40, 50, 80), (20, 14, 10), style="curly", pose="phone", facing=1, t=t)
    # gesso no braço esquerdo
    rr(ctx, 400 - 30 * 1.5 - 34, 1700 - 188 * 1.5 + 50, 40, 110, 16); src(ctx, WHITE); ctx.fill()
    cms = ["JÁ QUEBREI O BRAÇO!", "O PÉ, JOGANDO BOLA", "A CLAVÍCULA!", "NUNCA QUEBREI"]
    for i, s in enumerate(cms):
        t0 = S(8) + 0.4 + i * 0.55; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40; sz = 44; w = tw(ctx, s, sz) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a); text(ctx, s, x + 30, y, sz, NAVY, a=a)
    titles(ctx, [("E VOCÊ, JÁ QUEBROU", 96, WHITE), ("ALGUM OSSO?", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    if t >= WT(8, 6):
        k = eob((t - WT(8, 6)) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
        pill(ctx, "COMENTA AÍ QUAL FOI", 0, 0, 62, RED, WHITE); ctx.restore()

SCENES = [(0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, S(6) - 0.15, sc_inside), (S(6) - 0.15, REV_T, sc_susp), (REV_T, S(8) - 0.15, sc_reveal), (S(8) - 0.15, TOTAL + 0.1, sc_comment)]
TR = 0.32
NO_TR = {REV_T}  # a revelação entra com flash no instante da voz (sem esperar o círculo)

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

if __name__ == "__main__":
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    if mode == "stills":
        for tt in [float(x) for x in sys.argv[2].split(",")]:
            ctx = cairo.Context(surf); ctx.set_source_rgb(0, 0, 0); ctx.paint(); frame(ctx, tt)
            surf.write_to_png(f"st_{tt:05.2f}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", "out.mp4"], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for fi in range(n):
        ctx = cairo.Context(surf); ctx.set_source_rgb(0, 0, 0); ctx.paint(); frame(ctx, fi / FPS)
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
