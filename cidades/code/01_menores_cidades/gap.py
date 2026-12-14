from faster_whisper import WhisperModel
import json,subprocess,numpy as np,wave
def A(p,sr=24000): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ar",str(sr),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
m=WhisperModel("small",device="cpu",compute_type="int8")
def tr(p):
    segs,_=m.transcribe(A(p,16000),language="pt",word_timestamps=True)
    return [(w.word.strip(),w.start,w.end) for s in segs for w in s.words]
out={}
for n in range(10):
    x=A(f"wav/v{n}.wav"); ws=tr(f"wav/v{n}.wav"); SR=24000
    parts=[];cur=0
    for a,b in zip(ws,ws[1:]):
        g0,g1=a[2],b[1]
        if g1-g0>0.22:
            cut0=g0+0.06; cut1=g1-0.06
            parts.append(x[int(cur*SR):int(cut0*SR)]); cur=cut1
    parts.append(x[int(cur*SR):]); y=np.concatenate(parts)
    w=wave.open(f"wav/f{n}.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
    ws2=tr(f"wav/f{n}.wav"); out[n]={"dur":len(y)/SR,"words":[(a,round(b,2),round(c,2)) for a,b,c in ws2]}
    print(n,round(len(x)/SR,2),"->",round(len(y)/SR,2)," ".join(w[0] for w in ws2))
json.dump(out,open("words.json","w"),ensure_ascii=False)
