# Junta os quadros 3D (15 fps, 540x960) -> interpola pra 30 fps -> 1080x1920 + sobreposições 2D + áudio
import subprocess, json, sys, cairocffi as cairo
from overlays import *
import overlays; overlays.SOURCE = "Fonte: Stanford Blood Center · NHLBI · MSD Manuals"
FR = sys.argv[1] if len(sys.argv) > 1 else "frames"
def WK(n, key, end=False):
    for w in LINES[n]["words"]:
        if w[0].lower().strip(",.?") == key.lower(): return S(n) + w[2 if end else 1]
    raise SystemExit("missing " + key)
T_HEART = WK(1, "coração") - 0.3; T_VES2 = S(2) - 0.15; T_BONE = S(4) - 0.15; T_VES3 = S(6) - 0.15
P = {}
for ln in open(f"{FR}/proj.jsonl"):
    d = json.loads(ln); P[d["f"]] = d
def pj(t, key):
    f = round(t * 15)
    for df in (0, -1, 1, -2, 2, -3, 3):
        d = P.get(f + df)
        if d and key in d: return d[key]
    return None
PURPLE = (150, 60, 170); ORANGE = (240, 120, 40); GREEN = (40, 160, 110)

def stage_label(ctx, t, t0, num, title, sub=None, t_sub=None):
    k = eob((t - t0) / 0.4)
    if k <= 0: return
    ctx.save(); ctx.translate(W / 2, 520); ctx.scale(k, k)
    sz = fit(ctx, title, 92, 800); w_ = tw(ctx, title, sz)
    text(ctx, title, 30, 0, sz, WHITE, stroke=DARK, sw=10)
    circle(ctx, 30 - w_ / 2 - 70, 0, 46, YEL); text(ctx, str(num), 30 - w_ / 2 - 70, 2, 60, NAVY)
    ctx.restore()
    if sub and t >= t_sub:
        k2 = eob((t - t_sub) / 0.35); ctx.save(); ctx.translate(W / 2, 640); ctx.scale(k2, k2)
        sz2 = fit(ctx, sub, 50, 860); pill(ctx, sub, 0, 0, sz2, RED, WHITE); ctx.restore()

def pop_in(ctx, t, t0, fn):
    k = eob((t - t0) / 0.35)
    if k > 0: fn(k)

def counter(ctx, t, t0, t1, n_to, label, col, y=1215, sc_=1.0):
    k = eob((t - t0 + 0.3) / 0.35)
    if k <= 0: return
    v = int(round(n_to * eio((t - t0) / (t1 - t0))))
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k * sc_, k * sc_)
    rr(ctx, -330, -75, 660, 150, 34); src(ctx, DARK, 0.78); ctx.fill()
    text(ctx, label, -110, 0, fit(ctx, label, 54, 400), SKY, anchor="c")
    text(ctx, f"{v:,}".replace(",", "."), 170, -2, 100, col, stroke=DARK, sw=6)
    ctx.restore()

def label_at(ctx, t, t0, key, s, bg, dy=-150, t1=None):
    p = pj(t, key)
    if p is None or (t1 and t > t1): return
    k = eob((t - t0) / 0.35)
    if k <= 0: return
    if dy == "auto": dy = 135 if p[1] < 950 else -135      # vista de cima: rótulo do lado de dentro da órbita
    x = clamp(p[0], 180, 900); y = clamp(p[1] + dy, 700, 1240)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); pill(ctx, s, 0, 0, 46, bg, WHITE); ctx.restore()

def big_counter(ctx, t, t0, value, label, col, y=1200):
    k = eob((t - t0) / 0.35)
    if k <= 0: return
    s_ = f"{int(value):,}".replace(",", ".")
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k)
    rr(ctx, -400, -110, 800, 220, 40); src(ctx, DARK, 0.8); ctx.fill()
    text(ctx, s_, 0, -28, fit(ctx, s_, 110, 740), col, stroke=DARK, sw=6)
    text(ctx, label, 0, 62, fit(ctx, label, 46, 720), SKY)
    ctx.restore()

def over(ctx, t):
    if t < S(1) - 0.05:
        a = 1 - clamp((t - (S(1) - 0.35)) / 0.3)
        ctx.push_group(); titles(ctx, [("QUANTO TEMPO SEU SANGUE", 92, WHITE), ("LEVA PRA DAR A VOLTA?", 100, YEL)], k=1.0, y=500, gap=115); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    elif t < T_HEART:
        stage_label(ctx, t, S(1) - 0.05, 1, "CERCA DE 1 MINUTO", "EM REPOUSO", WK(1, "repouso"))
    elif t < T_VES2:
        stage_label(ctx, t, T_HEART + 0.1, 2, "O CORAÇÃO BOMBEIA", "QUASE TODO O SEU SANGUE", WK(1, "quase"))
        counter(ctx, t, WK(1, "cinco"), WK(1, "cinco") + 0.6, 5, "LITROS POR MINUTO", (255, 120, 110))
    elif t < S(3) - 0.15:
        stage_label(ctx, t, T_VES2 + 0.1, 3, "GLÓBULOS VERMELHOS", "FAZEM ESSA VIAGEM", WK(2, "viagem"))
        counter(ctx, t, WK(2, "vinte"), WK(2, "trilhões"), 25, "TRILHÕES NO SEU CORPO", YEL)
    elif t < T_BONE:
        tr_ = WK(3, "reciclado") - 0.3
        sub, ts = ("CADA UM VIVE", WK(3, "vive")) if t < tr_ else ("DEPOIS É RECICLADO", tr_)
        stage_label(ctx, t, S(3) - 0.1, 4, "120 DIAS", sub, ts)
        if t < tr_: counter(ctx, t, WK(3, "cento"), WK(3, "dias", True), 120, "DIAS DE VIDA", (255, 180, 170))
    elif t < S(5) - 0.1:
        stage_label(ctx, t, T_BONE + 0.1, 5, "MEDULA ÓSSEA", "A FÁBRICA DE SANGUE", WK(4, "medula"))
        t0 = WK(4, "dois"); t1 = WK(4, "segundo", True)
        if t >= t0 - 0.3: big_counter(ctx, t, t0 - 0.3, 2000000 * eio((t - t0) / max(0.3, t1 - t0)), "GLÓBULOS NOVOS POR SEGUNDO", YEL)
    elif t < T_VES3:
        stage_label(ctx, t, S(5) - 0.1, 6, "DESDE O COMEÇO DO VÍDEO", None, None)
        big_counter(ctx, t, S(5) - 0.1, 2000000 * t, "GLÓBULOS NOVOS FABRICADOS", (120, 230, 140))
    else:
        titles(ctx, [("QUAL PARTE DO CORPO", 96, WHITE), ("VOCÊ QUER VER?", 110, YEL)], k=clamp((t - S(6) + 0.1) / 0.5) * 1.0, y=480, gap=115)
        if t >= WK(6, "comenta"):
            k = eob((t - WK(6, "comenta")) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k); pill(ctx, "COMENTA AÍ", 0, 0, 62, RED, WHITE); ctx.restore()
        cms = ["O CÉREBRO!", "OS PULMÕES", "O ESTÔMAGO", "OS OLHOS"]
        for i, s in enumerate(cms):
            t0 = S(6) + 0.5 + i * 0.6; p = (t - t0) / 1.8
            if 0 <= p <= 1:
                y = lerp(1250, 860, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
                x = 540 + (i % 2) * 120 - 60; sz = 42; w = tw(ctx, s, sz) + 140
                rr(ctx, x - w / 2, y - 46, w, 92, 30); src(ctx, WHITE, a * 0.95); ctx.fill()
                circle(ctx, x - w / 2 + 48, y, 25, SHIRTS[i], a); text(ctx, s, x + 30, y, sz, NAVY, a=a)
    for tc in (T_HEART, T_VES2, T_BONE, T_VES3):
        d = abs(t - tc)
        if d < 0.3: ctx.rectangle(0, 0, W, H); src(ctx, DARK, 1 - d / 0.3); ctx.fill()
    header(ctx); captions(ctx, t)

if __name__ == "__main__":
    n = int(TOTAL * 30); OUTF = sys.argv[2] if len(sys.argv) > 2 else "out.mp4"
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-framerate", "15", "-i", f"{FR}/f%05d.jpg", "-vf",
                            "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1080:1920:flags=lanczos", "-pix_fmt", "bgra", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                            "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", OUTF], stdin=subprocess.PIPE)
    fs = W * H * 4; fi = 0
    while fi < n:
        buf = dec.stdout.read(fs)
        if len(buf) < fs: break
        arr = bytearray(buf)
        surf = cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, W, H, W * 4)
        ctx = cairo.Context(surf); over(ctx, fi / 30); surf.flush()
        enc.stdin.write(bytes(arr)); fi += 1
    enc.stdin.close(); enc.wait(); print("frames", fi)
