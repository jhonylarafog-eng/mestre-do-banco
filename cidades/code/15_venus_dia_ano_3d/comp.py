# Junta os quadros 3D (15 fps, 540x960) -> interpola pra 30 fps -> 1080x1920 + sobreposições 2D + áudio
import subprocess, json, sys, cairocffi as cairo
from overlays import *
import overlays; overlays.SOURCE = "Fonte: NASA · National Geographic"
FR = sys.argv[1] if len(sys.argv) > 1 else "frames"
def WK(n, key, end=False):
    for w in LINES[n]["words"]:
        if w[0].lower().strip(",.?") == key.lower(): return S(n) + w[2 if end else 1]
    raise SystemExit("missing " + key)
T_SURF = WK(4, "lá") - 0.25; T_BACK = S(6) - 0.15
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

def counter(ctx, t, t0, t1, n_to, label, col):
    k = eob((t - t0 + 0.3) / 0.35)
    if k <= 0: return
    v = int(round(n_to * eio((t - t0) / (t1 - t0))))
    ctx.save(); ctx.translate(W / 2, 1215); ctx.scale(k, k)
    rr(ctx, -330, -75, 660, 150, 34); src(ctx, DARK, 0.78); ctx.fill()
    text(ctx, label, -110, 0, fit(ctx, label, 54, 400), SKY, anchor="c")
    text(ctx, str(v), 170, -2, 100, col, stroke=DARK, sw=6)
    ctx.restore()

def label_at(ctx, t, t0, key, s, bg, dy=-150, t1=None):
    p = pj(t, key)
    if p is None or (t1 and t > t1): return
    k = eob((t - t0) / 0.35)
    if k <= 0: return
    if dy == "auto": dy = 135 if p[1] < 950 else -135      # vista de cima: rótulo do lado de dentro da órbita
    x = clamp(p[0], 180, 900); y = clamp(p[1] + dy, 700, 1240)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); pill(ctx, s, 0, 0, 46, bg, WHITE); ctx.restore()

def bars(ctx, t, t0):
    for i, (lab, n, col) in enumerate((("1 ANO", 225, GREEN), ("1 DIA", 243, ORANGE))):
        k = eo((t - t0 - i * 0.35) / 0.8)
        if k <= 0: continue
        y = 1105 + i * 125; wmax = 600; w = wmax * n / 243 * k
        rr(ctx, 60, y - 52, 960, 104, 26); src(ctx, DARK, 0.75 * clamp(k * 3)); ctx.fill()
        text(ctx, lab, 160, y, 50, WHITE, anchor="c")
        rr(ctx, 250, y - 30, w, 60, 30); src(ctx, col); ctx.fill()
        text(ctx, f"{int(n * k)} DIAS", 250 + w + 20, y, 46, YEL, anchor="l")

def over(ctx, t):
    if t < S(1) - 0.05:
        a = 1 - clamp((t - (S(1) - 0.35)) / 0.3)
        ctx.push_group(); titles(ctx, [("UM DIA MAIOR", 104, WHITE), ("QUE UM ANO?", 116, YEL)], k=1.0, y=500, gap=120); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    elif t < S(2) - 0.1:
        stage_label(ctx, t, S(1), 1, "UM GIRO EM VOLTA DE SI", "243 DIAS DA TERRA", WK(1, "duzentos"))
        counter(ctx, t, WK(1, "volta"), WK(1, "três", True), 243, "DIAS GIRANDO", YEL)
    elif t < S(3) - 0.1:
        # na vista de cima a órbita ocupa o meio da tela: o contador vai na pílula de cima (não esconde Vênus)
        t0c, t1c = WK(2, "volta"), S(3) - 0.25; v = int(round(225 * eio((t - t0c) / (t1c - t0c))))
        stage_label(ctx, t, S(2) - 0.1, 2, "UMA VOLTA NO SOL", f"{v} DIAS DA TERRA", t0c - 0.2)
        label_at(ctx, t, S(2) + 0.6, "venus", "VÊNUS", ORANGE, dy="auto")
    elif t < S(4) - 0.1:
        stage_label(ctx, t, S(3) - 0.1, 3, "O ANO ACABA ANTES DO DIA")
        bars(ctx, t, WK(3, "ano") - 0.2)
    elif t < S(5) - 0.1:
        stage_label(ctx, t, S(4) - 0.1, 4, "GIRA AO CONTRÁRIO", "O SOL NASCE NO OESTE", WK(4, "nasce"))
        if t < T_SURF:
            label_at(ctx, t, WK(4, "vênus"), "venus", "VÊNUS", ORANGE, dy=-110)
            label_at(ctx, t, WK(4, "terra"), "earth", "TERRA", BLUE, dy=-110)
        else:
            label_at(ctx, t, WK(4, "oeste"), "west", "OESTE", PURPLE, dy=-60)
            label_at(ctx, t, WK(4, "leste"), "east", "LESTE", PURPLE, dy=-60)
    elif t < S(6) - 0.1:
        stage_label(ctx, t, S(5) - 0.1, 5, "DE UM NASCER DO SOL AO OUTRO", "117 DIAS DA TERRA", WK(5, "cento"))
        label_at(ctx, t, S(5) - 0.1, "west", "OESTE", PURPLE, dy=-60)
        label_at(ctx, t, S(5) - 0.1, "east", "LESTE", PURPLE, dy=-60)
        if t < T_BACK: counter(ctx, t, WK(5, "de"), WK(5, "dezessete", True), 117, "DIAS ESPERANDO", YEL)
    else:
        titles(ctx, [("AGUENTARIA ESPERAR", 92, WHITE), ("TANTO ASSIM?", 110, YEL)], k=clamp((t - S(6) + 0.1) / 0.5) * 1.0, y=480, gap=115)
        if t >= WK(6, "comenta"):
            k = eob((t - WK(6, "comenta")) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k); pill(ctx, "COMENTA AÍ", 0, 0, 62, RED, WHITE); ctx.restore()
        cms = ["NEM A SEGUNDA EU AGUENTO", "QUERO MORAR LÁ KKK", "PLANETA PREGUIÇOSO", "EU AGUENTARIA FÁCIL"]
        for i, s in enumerate(cms):
            t0 = S(6) + 0.5 + i * 0.6; p = (t - t0) / 1.8
            if 0 <= p <= 1:
                y = lerp(1250, 860, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
                x = 540 + (i % 2) * 120 - 60; sz = 42; w = tw(ctx, s, sz) + 140
                rr(ctx, x - w / 2, y - 46, w, 92, 30); src(ctx, WHITE, a * 0.95); ctx.fill()
                circle(ctx, x - w / 2 + 48, y, 25, SHIRTS[i], a); text(ctx, s, x + 30, y, sz, NAVY, a=a)
    # transição suave (mergulho no escuro) nas trocas de cenário
    for tc in (T_SURF, T_BACK):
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
