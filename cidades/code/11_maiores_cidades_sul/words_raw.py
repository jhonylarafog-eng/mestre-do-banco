# Monta voice.wav (com pausa de suspense antes do nome) e tl.json a partir dos tempos do ElevenLabs
import json, subprocess, numpy as np, wave
W = open("words.txt").read().strip()
ws = [(a, float(b), float(c)) for a, b, c in (x.rsplit(" ", 2) for x in W.split("|"))]
def fi(word, after=0):
    for k in range(after, len(ws)):
        if ws[k][0] == word: return k
    raise SystemExit("missing " + word)
REV = fi("Curitiba.")
assert ws[REV - 1][0] == "é..."
B = [0, fi("O"), fi("Em"), fi("Isso"), fi("Em", fi("Isso")), fi("Em", fi("quarto,")), fi("Em", fi("terceiro,")), fi("E", fi("segundo,")), REV, fi("Com", REV), fi("E", fi("juntas.")), len(ws)]
print([ws[k][0] for k in B[:-1]])
SR = 44100
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "talis_raw.mp3", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
def quiet_point(a, b):
    fr = int(0.01 * SR); ia, ib = int(a * SR), int(b * SR); best = None
    for i in range(ia, max(ia + 1, ib - fr), fr // 2):
        e = float(np.sqrt(np.mean(x[i:i + fr] ** 2)))
        if best is None or e < best[0]: best = (e, i + fr // 2)
    return best[1]
ins = {b: 0.12 for b in B[1:-1]}; ins[REV] = 1.1
segs = []; shift = 0.0; cur = 0; newws = []; F = int(0.08 * SR)
for i, (w, s, e) in enumerate(ws):
    if i in ins:
        pe = ws[i - 1][2]
        k = quiet_point(pe - 0.02, s + 0.02) if i != REV else quiet_point(pe - 0.05, s + 0.01)
        seg = x[cur:k].copy()
        if i == REV:
            n = min(F, len(seg)); seg[-n:] *= np.linspace(1, 0, n)
        segs.append(seg); segs.append(np.zeros(int(ins[i] * SR), np.float32))
        if i == REV:
            nxt = x[k:k + F].copy(); nxt *= np.linspace(0, 1, len(nxt)); x[k:k + F] = nxt
        cur = k; shift += ins[i]
    newws.append((w, round(s + shift, 3), round(e + shift, 3)))
segs.append(x[cur:]); y = np.concatenate(segs)
wf = wave.open("voice.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); wf.close()
lines = []
for n in range(len(B) - 1):
    a, b = B[n], B[n + 1]; st = newws[a][1]
    lines.append({"n": n, "start": st, "dur": round(newws[b - 1][2] - st, 3), "words": [[w, round(s - st, 3), round(e - st, 3)] for w, s, e in newws[a:b]]})
total = round(len(y) / SR + 0.9, 2)
json.dump({"lines": lines, "total": total}, open("tl.json", "w"), ensure_ascii=False)
print(total, [(l["start"], l["dur"]) for l in lines])
