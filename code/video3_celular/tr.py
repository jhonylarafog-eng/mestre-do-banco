import json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
out={}
for n in "N1 P1 P2 P3 P4 P5 P6 P7 N2".split():
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"wav/{n}.wav","-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.float32)
    segs,_=m.transcribe(a,language="pt",word_timestamps=True)
    out[n]=[(round(w.start,2),round(w.end,2),w.word.strip()) for s in segs for w in s.words]
json.dump(out,open("words.json","w"),ensure_ascii=False)
for k,v in out.items(): print(k,v)
