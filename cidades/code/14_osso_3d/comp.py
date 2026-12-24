# Junta os quadros 3D (15 fps, 540x960) -> interpola pra 30 fps -> 1080x1920 + sobreposições 2D + áudio
import subprocess, numpy as np, cairocffi as cairo, sys
from overlays import *
SOURCE_ = "Fonte: MSD Manuals · Radiopaedia · NIH"
import overlays; overlays.SOURCE = SOURCE_

def stage_label(ctx, t, t0, num, title, sub=None, t_sub=None):
    k = eob((t - t0) / 0.4)
    if k <= 0: return
    ctx.save(); ctx.translate(W / 2, 520); ctx.scale(k, k)
    sz = fit(ctx, title, 92, 820); w_ = tw(ctx, title, sz)
    text(ctx, title, 30, 0, sz, WHITE, stroke=DARK, sw=10)
    circle(ctx, 30 - w_ / 2 - 70, 0, 46, YEL); text(ctx, str(num), 30 - w_ / 2 - 70, 2, 60, NAVY)
    ctx.restore()
    if sub and t >= t_sub:
        k2 = eob((t - t_sub) / 0.35); ctx.save(); ctx.translate(W / 2, 640); ctx.scale(k2, k2); pill(ctx, sub, 0, 0, 50, RED, WHITE); ctx.restore()

def over(ctx, t):
    if t < S(1) - 0.15:
        rr(ctx, 70, 430, 330, 100, 20); src(ctx, (20, 50, 90), 0.85); ctx.fill(); text(ctx, "RAIO-X", 235, 482, 70, SKY)
    elif t < S(2) - 0.1: stage_label(ctx, t, S(1) - 0.1, 1, "COÁGULO", "EM POUCAS HORAS", WT(1, 1))
    elif t < S(3) - 0.1: stage_label(ctx, t, S(2) - 0.1, 2, "INFLAMAÇÃO", "PRIMEIROS DIAS", WT(2, 1))
    elif t < S(4) - 0.1: stage_label(ctx, t, S(3) - 0.1, 3, "VASOS NOVOS", "CÉLULAS DE REPARO", WT(3, 9))
    elif t < S(5) - 0.1: stage_label(ctx, t, S(4) - 0.1, 4, "CALO MOLE", "CARTILAGEM + FIBRAS", WT(4, 8))
    elif t < S(6) - 0.1: stage_label(ctx, t, S(5) - 0.1, 5, "CALO DURO", "A PARTIR DA 3ª SEMANA", WT(5, 3))
    elif t < S(7) - 0.1:
        stage_label(ctx, t, S(6) - 0.1, 6, "REMODELAÇÃO", "PODE LEVAR MESES", WT(6, 3))
        if t >= WT(6, 7) - 0.1:
            k = eob((t - WT(6, 7) + 0.1) / 0.35); ctx.save(); ctx.translate(W / 2, 760); ctx.scale(k, k); pill(ctx, "OSTEOCLASTOS: DESMANCHAM", 0, 0, 44, (150, 60, 170), WHITE); ctx.restore()
        if t >= WT(6, 15) - 0.1:
            k = eob((t - WT(6, 15) + 0.1) / 0.35); ctx.save(); ctx.translate(W / 2, 870); ctx.scale(k, k); pill(ctx, "OSTEOBLASTOS: CONSTROEM", 0, 0, 44, BLUE, WHITE); ctx.restore()
    else:
        titles(ctx, [("E VOCÊ, JÁ QUEBROU", 96, WHITE), ("ALGUM OSSO?", 104, YEL)], k=clamp((t - S(7) + 0.1) / 0.5) * 1.0, y=480)
        if t >= WT(7, 6):
            k = eob((t - WT(7, 6)) / 0.35); ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k); pill(ctx, "COMENTA AÍ QUAL FOI", 0, 0, 60, RED, WHITE); ctx.restore()
        cms = ["JÁ QUEBREI O BRAÇO!", "O PÉ, JOGANDO BOLA", "A CLAVÍCULA!", "NUNCA QUEBREI"]
        for i, s in enumerate(cms):
            t0 = S(7) + 0.5 + i * 0.6; p = (t - t0) / 1.8
            if 0 <= p <= 1:
                y = lerp(1250, 860, eo(p)); a = clamp((1 - p) * 3) * clamp(p * 6)
                x = 540 + (i % 2) * 120 - 60; sz = 42; w = tw(ctx, s, sz) + 140
                rr(ctx, x - w / 2, y - 46, w, 92, 30); src(ctx, WHITE, a * 0.95); ctx.fill()
                circle(ctx, x - w / 2 + 48, y, 25, SHIRTS[i], a); text(ctx, s, x + 30, y, sz, NAVY, a=a)
    fl = 1 - clamp((t - (S(1) - 0.15)) / 0.4)
    if 0 < fl < 1: ctx.rectangle(0, 0, W, H); src(ctx, WHITE, fl * 0.9); ctx.fill()
    header(ctx); captions(ctx, t)

if __name__ == "__main__":
    n = int(TOTAL * 30)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-framerate", "15", "-i", "frames/f%05d.jpg", "-vf",
                            "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1080:1920:flags=lanczos", "-pix_fmt", "bgra", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                            "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", "out.mp4"], stdin=subprocess.PIPE)
    fs = W * H * 4; fi = 0
    while fi < n:
        buf = dec.stdout.read(fs)
        if len(buf) < fs: break
        arr = bytearray(buf)
        surf = cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, W, H, W * 4)
        ctx = cairo.Context(surf); over(ctx, fi / 30); surf.flush()
        enc.stdin.write(bytes(arr)); fi += 1
    enc.stdin.close(); enc.wait(); print("frames", fi)
