# Vídeo 13 (24/12): o polvo — três corações e sangue azul (estilo 3D)
import json, math, random, subprocess, sys
import cairocffi as cairo
from lib import *

TL = json.load(open("tl.json")); LINES = TL["lines"]; TOTAL = TL["total"]
def S(n): return LINES[n]["start"]
def WT(n, i): return S(n) + LINES[n]["words"][i][1]
def WE(n, i): return S(n) + LINES[n]["words"][i][2]

# fatos (2+ fontes cada): 3 corações (2 das guelras + 1 principal) — Smithsonian, Live Science, IU/A Moment of Science,
# National Aquarium; sangue azul pela hemocianina (cobre) — Scientific American, Live Science, National Aquarium;
# hemoglobina (ferro) deixa o nosso vermelho — Smithsonian, IU; coração para ao nadar, nadar cansa, prefere rastejar —
# Smithsonian, Live Science.
from sea import *
REV_T = S(7) - 0.03   # voz começa ~30 ms antes do tempo da palavra (conferido pela energia do áudio)

def cam(ctx, z=1.0, px=0, py=0, rot=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + px, cy + py); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- overlays
SOURCE = "Fonte: Smithsonian · Live Science · Scientific American"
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

def stage_label(ctx, t, t0, num, title, sub=None, t_sub=None):
    k = eob((t - t0) / 0.4)
    if k <= 0: return
    ctx.save(); ctx.translate(W / 2, 520); ctx.scale(k, k)
    sz = fit(ctx, title, 88, 820)
    text(ctx, title, 30 if num else 0, 0, sz, WHITE, stroke=DARK, sw=10)
    if num: circle(ctx, 30 - tw(ctx, title, sz) / 2 - 70, 0, 46, YEL); text(ctx, str(num), 30 - tw(ctx, title, sz) / 2 - 70, 2, 60, NAVY)
    ctx.restore()
    if sub and t >= t_sub:
        k2 = eob((t - t_sub) / 0.35); ctx.save(); ctx.translate(W / 2, 640); ctx.scale(k2, k2); pill(ctx, sub, 0, 0, 48, RED, WHITE); ctx.restore()

def cell(ctx, x, y, r, rot, tilt, c_rim, c_mid, c_dim, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1, tilt)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source(radial(ctx, 0, 0, r, [(0, c_dim, a), (0.45, c_mid, a), (0.8, c_rim, a), (1, c_dim, a)], -0.2, -0.3)); ctx.fill()
    ctx.restore()

def blood_field(ctx, t, x0, x1, blue, seed=1, n=30):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(x0 - 100, x1 + 100) + t * 60 * rnd.uniform(0.6, 1.3)) % (x1 - x0 + 200) + x0 - 100
        y = rnd.uniform(380, 1380) + math.sin(t + i) * 15
        if blue: cell(ctx, x, y, rnd.uniform(30, 46), rnd.uniform(0, 6) + t * 0.3, rnd.uniform(0.4, 0.9), (90, 170, 255), (50, 110, 210), (20, 60, 150))
        else: cell(ctx, x, y, rnd.uniform(30, 46), rnd.uniform(0, 6) + t * 0.3, rnd.uniform(0.4, 0.9), (230, 50, 60), (180, 25, 40), (130, 10, 25))

# ---------------------------------------------------------------- cenas
OX, OY = 540, 1180
def sc_hook(ctx, t, lt):
    ctx.save(); cam(ctx, 1.2 - 0.15 * eo(lt / 3.5), 0, 0)
    ocean_bg(ctx, t, 0.7); seabed(ctx, 1560, t)
    octopus(ctx, OX, OY + math.sin(t * 1.2) * 12, 1.1, t, mode="dark", glow=1.0, flow=1.0)
    bubbles(ctx, t, 760, 1100)
    ctx.restore()
    if t >= WT(0, 5) - 0.1:
        k = eob((t - WT(0, 5) + 0.1) / 0.35); ctx.save(); ctx.translate(W / 2, 500); ctx.scale(k, k); pill(ctx, "3 CORAÇÕES", 0, 0, 78, RED, WHITE); ctx.restore()
    if t >= WT(0, 8) - 0.1:
        k = eob((t - WT(0, 8) + 0.1) / 0.35); ctx.save(); ctx.translate(W / 2, 630); ctx.scale(k, k); pill(ctx, "SANGUE AZUL", 0, 0, 78, BLUE, WHITE); ctx.restore()

def sc_hearts(ctx, t, lt):
    # S1 (2 corações das guelras) e S2 (coração principal): mesma câmera seguindo
    k2 = eio((t - S(2) + 0.3) / 0.8)
    z = lerp(1.7, 1.35, k2) + 0.03 * math.sin(t * 0.5)
    cy = OY - lerp(130, 160, k2) * 1.1
    ctx.save(); cam(ctx, z, 0, 0, cx=OX, cy=cy)
    ocean_bg(ctx, t, 0.85); seabed(ctx, 1560, t)
    octopus(ctx, OX, OY, 1.1, t, mode="dark", glow=1.0, flow=clamp((t - WT(2, 3)) / 0.8))
    s = 1.1
    if t < S(2) - 0.15:
        for dx in (-85, 85):
            r = 70 + 10 * math.sin(t * 6)
            ctx.new_path(); ctx.arc(OX + dx * s, OY - 120 * s, r, 0, 2 * math.pi); src(ctx, YEL, clamp((t - WT(1, 2)) / 0.3)); ctx.set_line_width(6); ctx.stroke()
    else:
        r = 90 + 10 * math.sin(t * 6)
        ctx.new_path(); ctx.arc(OX, OY - 190 * s, r, 0, 2 * math.pi); src(ctx, YEL, clamp((t - WT(2, 2)) / 0.3)); ctx.set_line_width(7); ctx.stroke()
    ctx.restore()
    if t < S(2) - 0.15: stage_label(ctx, t, S(1) - 0.1, 1, "2 CORAÇÕES DAS GUELRAS", "PEGAM OXIGÊNIO", WT(1, 11))
    else: stage_label(ctx, t, S(2) - 0.1, 2, "1 CORAÇÃO PRINCIPAL", "MANDA PRO CORPO TODO", WT(2, 3))

def sc_azul(ctx, t, lt):
    tissue_bg(ctx, t, (30, 70, 160), (5, 12, 40), seed=8, n=30)
    blood_field(ctx, t, 0, W, True, seed=3, n=26)
    k = eob((t - WT(3, 8) + 0.1) / 0.5)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 1000); ctx.scale(k * 2.2, k * 2.2); molecule(ctx, 0, 0, 1, t, (230, 120, 50), "", seed=4); ctx.restore()
        pill(ctx, "COBRE (Cu)", W / 2, 1260, 56, (210, 110, 40), WHITE)
    stage_label(ctx, t, S(3) - 0.1, 0, "SANGUE AZUL", "HEMOCIANINA", WT(3, 12))

def sc_compara(ctx, t, lt):
    ctx.save(); ctx.rectangle(0, 0, W / 2, H); ctx.clip()
    tissue_bg(ctx, t, (150, 25, 40), (40, 4, 12), seed=5, n=14); blood_field(ctx, t, 0, W / 2, False, seed=7, n=12)
    if t >= WT(4, 7) - 0.1:
        ctx.save(); ctx.translate(270, 1000); ctx.scale(1.4, 1.4); molecule(ctx, 0, 0, 1, t, (150, 150, 160), "", seed=6); ctx.restore()
    person(ctx, 270, 1830, 1.15, (198, 134, 88), (255, 255, 255), (40, 50, 80), (20, 14, 10), style="cap", pose="point", facing=1, t=t)
    ctx.restore()
    ctx.save(); ctx.rectangle(W / 2, 0, W / 2, H); ctx.clip()
    tissue_bg(ctx, t, (30, 70, 160), (5, 12, 40), seed=8, n=14); blood_field(ctx, t, W / 2, W, True, seed=3, n=12)
    ctx.save(); ctx.translate(810, 1000); ctx.scale(1.4, 1.4); molecule(ctx, 0, 0, 1, t, (230, 120, 50), "", seed=4); ctx.restore()
    octopus(ctx, 810, 1780, 0.55, t, mode="color")
    ctx.restore()
    line(ctx, [(W / 2, 360), (W / 2, H)], WHITE, 6)
    titles(ctx, [("NÓS  x  ELE", 100, WHITE)], k=clamp((t - S(4)) / 0.4) * 1.0, y=480)
    if t >= WT(4, 7) - 0.1: pill(ctx, "FERRO = VERMELHO", 270, 640, 38, RED, WHITE, padx=20)
    pill(ctx, "COBRE = AZUL", 810, 640, 38, BLUE, WHITE, padx=20)

def ecg(ctx, x, y, w, h, t, stop_t):
    rr(ctx, x, y, w, h, 24); src(ctx, DARK, 0.85); ctx.fill()
    pts = []
    for i in range(120):
        u = i / 119; tt = t - (1 - u) * 2.0
        v = 0
        if tt < stop_t:
            ph = (tt * 1.6) % 1
            v = -1.0 if 0.4 < ph < 0.45 else (0.5 if 0.45 <= ph < 0.5 else 0)
        pts.append((x + 20 + u * (w - 40), y + h / 2 + v * h * 0.35))
    stopped = t >= stop_t
    line(ctx, pts, (255, 80, 90) if stopped else (90, 255, 140), 6)
    heart_shape(ctx, x + w - 60, y + 50, 26, (255, 80, 110) if not stopped else (120, 120, 140))

def sc_nada(ctx, t, lt):
    crawl_t = WT(5, 20) - 0.3
    k = eio((t - crawl_t) / 0.9)
    ctx.save(); cam(ctx, 1.0, 0, 0)
    ocean_bg(ctx, t, 0.4); seabed(ctx, 1560, t)
    sy = lerp(1230 - (t - S(5)) * 25, 1420, k); sx = lerp(540 + math.sin(t) * 60, 540 + (t - crawl_t) * 40, k)
    octopus(ctx, sx, sy, 0.85, t, mode="color", swim=1 - k, crawl=k)
    if k < 0.5: bubbles(ctx, t, sx, sy + 300, n=10, seed=9)
    ctx.restore()
    ecg(ctx, 140, 570, 800, 170, t, WT(5, 9))
    if t >= WT(5, 9) and t < WT(5, 13):
        pill(ctx, "O CORAÇÃO PRINCIPAL PARA", W / 2, 800, 48, RED, WHITE)
    if t >= WT(5, 15): pill(ctx, "NADAR CANSA", W / 2, 800, 52, RED, WHITE)
    titles(ctx, [("QUANDO ELE NADA", 90, WHITE)], k=clamp((t - WT(5, 3)) / 0.4) * 1.0, y=470)

def sc_susp(ctx, t, lt):
    ctx.save(); cam(ctx, 1.0 + 0.3 * eio(lt / 2.4) ** 2, math.sin(t * 60) * 4 * clamp((lt - 0.8) / 1.2), 0, cx=OX, cy=OY - 150)
    ocean_bg(ctx, t, 1.0)
    octopus(ctx, OX, OY, 1.1, t, mode="dark", glow=0.0, cute=False)
    ctx.restore()
    spotlight_beam(ctx, W / 2, 1900, 0, 1600, 0.2)
    titles(ctx, [("ESSE ANIMAL É", 104, WHITE)], k=clamp(lt / 0.4) * 1.0, y=520)
    e0, e1 = WT(6, 2), WE(6, 2)
    if t >= e0:
        n = 1 + int(clamp((t - e0) / (e1 - e0 + 0.6)) * 3)
        ctx.save(); ctx.translate(W / 2, 830); s = 1 + 0.05 * math.sin(t * 10) + 0.25 * clamp((t - e1) / 1.1); ctx.scale(s, s)
        text(ctx, "?" * n, 0, 0, 180, YEL, stroke=DARK, sw=12); ctx.restore()

def sc_reveal(ctx, t, lt):
    ctx.save(); cam(ctx, 1.1 - 0.1 * eo(lt / 1.2), 0, 0)
    ocean_bg(ctx, t, 0.3); seabed(ctx, 1560, t)
    octopus(ctx, OX, OY + math.sin(t * 1.5) * 10, 1.1, t, mode="color")
    bubbles(ctx, t, 300, 1300, n=10, seed=2); bubbles(ctx, t, 800, 1300, n=10, seed=4)
    ctx.restore()
    k = eob((t - REV_T) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 520); ctx.scale(k, k); text(ctx, "O POLVO", 0, 0, 150, YEL, stroke=DARK, sw=12); ctx.restore()
        pill(ctx, "3 CORAÇÕES + SANGUE AZUL", W / 2, 670, 46, RED, WHITE)
    fl = 1 - clamp((t - REV_T) / 0.35)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.8); ctx.fill()

def sc_comment(ctx, t, lt):
    ctx.save(); cam(ctx, 1.03 + 0.02 * lt)
    vgrad(ctx, -200, -200, W + 400, 1700, (250, 225, 190), (235, 200, 160))
    rr(ctx, 120, 760, 460, 480, 20); src(ctx, WHITE); ctx.fill()
    ctx.save(); rr(ctx, 140, 780, 420, 440, 12); ctx.clip(); ocean_bg(ctx, t, 0.3); octopus(ctx, 350, 1150, 0.4, t, mode="color"); ctx.restore()
    line(ctx, [(350, 780), (350, 1220)], WHITE, 14); line(ctx, [(140, 1000), (560, 1000)], WHITE, 14)
    vgrad(ctx, -200, 1500, W + 400, 700, (150, 100, 70), (120, 80, 55))
    rr(ctx, 600, 1260, 460, 260, 40); src(ctx, (40, 120, 150)); ctx.fill()
    rr(ctx, 560, 1340, 540, 180, 40); src(ctx, (50, 140, 170)); ctx.fill()
    ctx.restore()
    person(ctx, 400, 1700, 1.5, (241, 194, 150), (0, 150, 170), (40, 50, 80), (40, 26, 18), style="bun", pose="phone", facing=1, t=t)
    cms = ["TUBARÃO!", "BICHO-PREGUIÇA", "BALEIA AZUL!", "FORMIGA"]
    for i, s in enumerate(cms):
        t0 = S(8) + 0.4 + i * 0.5; p = (t - t0) / 1.8
        if 0 <= p <= 1:
            y = lerp(1250, 820, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
            x = 700 + (i % 2) * 60 - 40; sz = 46; w = tw(ctx, s, sz) + 140
            rr(ctx, x - w / 2, y - 48, w, 96, 30); src(ctx, WHITE, a); ctx.fill()
            circle(ctx, x - w / 2 + 50, y, 26, SHIRTS[i], a); text(ctx, s, x + 30, y, sz, NAVY, a=a)
    titles(ctx, [("QUAL ANIMAL VOCÊ", 96, WHITE), ("QUER VER AQUI?", 104, YEL)], k=clamp(lt / 0.5) * 1.0, y=480)
    if t >= WT(8, 10):
        k = eob((t - WT(8, 10)) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
        pill(ctx, "COMENTA AÍ", 0, 0, 70, RED, WHITE); ctx.restore()

SCENES = [(0.0, S(1) - 0.15, sc_hook), (S(1) - 0.15, S(3) - 0.15, sc_hearts), (S(3) - 0.15, S(4) - 0.15, sc_azul), (S(4) - 0.15, S(5) - 0.15, sc_compara),
          (S(5) - 0.15, S(6) - 0.15, sc_nada), (S(6) - 0.15, REV_T, sc_susp), (REV_T, S(8) - 0.15, sc_reveal), (S(8) - 0.15, TOTAL + 0.1, sc_comment)]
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
