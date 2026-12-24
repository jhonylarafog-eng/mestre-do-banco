# tl.json + voice.wav a partir dos tempos do ElevenLabs (sem pausa de suspense: curiosidade geral)
import json, subprocess
ws = [(a, float(b), float(c)) for a, b, c in (x.rsplit(" ", 2) for x in open("words.txt").read().strip().split("|"))]
def fi(word, after=0):
    for k in range(after, len(ws)):
        if ws[k][0] == word: return k
    raise SystemExit("missing " + word)
B = [0, fi("Em"), fi("Nos"), fi("Depois,"), fi("Elas"), fi("A", fi("partes.")), fi("E", fi("duro.")), fi("E", fi("novo.")), len(ws)]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "talis_raw.mp3", "-ar", "44100", "-ac", "1", "voice.wav"], check=True)
lines = []
for n in range(len(B) - 1):
    a, b = B[n], B[n + 1]; st = ws[a][1]
    lines.append({"n": n, "start": st, "dur": round(ws[b - 1][2] - st, 3), "words": [[w, round(s - st, 3), round(e - st, 3)] for w, s, e in ws[a:b]]})
json.dump({"lines": lines, "total": round(ws[-1][2] + 0.9, 2)}, open("tl.json", "w"), ensure_ascii=False)
print([l["words"][0][0] for l in lines], round(ws[-1][2] + 0.9, 2))
