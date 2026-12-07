import json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
out={}
for n in "L1 L2 L3 L4 L5 L6 L7 F1 L8 F2 L9 F3".split():
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"wav/{n}.wav","-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.float32)
    segs,_=m.transcribe(a,language="pt",word_timestamps=True)
    out[n]=[(round(w.start,2),round(w.end,2),w.word.strip()) for s in segs for w in s.words]
json.dump(out,open("words.json","w"),ensure_ascii=False)
for k,v in out.items(): print(k,v)
