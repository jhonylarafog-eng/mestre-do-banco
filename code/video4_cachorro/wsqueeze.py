# encurta pausas entre palavras (inclusive risadas/respiros) usando tempos do faster-whisper
import sys,subprocess,numpy as np,wave
from faster_whisper import WhisperModel
SR=24000; m=WhisperModel("small",device="cpu",compute_type="int8")
for n in sys.argv[1:]:
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'wav/{n}.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).copy()
    a16=np.interp(np.arange(0,len(x),1.5),np.arange(len(x)),x).astype(np.float32)
    segs,_=m.transcribe(a16,language="pt",word_timestamps=True)
    ws=[(w.start,w.end) for s in segs for w in s.words]
    keep=[]; cur=0; fade=int(0.01*SR)
    for i in range(len(ws)-1):
        g0,g1=ws[i][1]+0.06,ws[i+1][0]-0.04
        if g1-g0>0.14:
            keep.append((cur,int(g0*SR)+int(0.05*SR))); cur=int(g1*SR)
    keep.append((cur,len(x)))
    out=[]
    for a,b in keep:
        seg=x[a:b].copy()
        if len(seg)>2*fade: seg[:fade]*=np.linspace(0,1,fade); seg[-fade:]*=np.linspace(1,0,fade)
        out.append(seg)
    y=np.concatenate(out)
    w=wave.open(f'wav/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
    print(n,round(len(x)/SR,2),'->',round(len(y)/SR,2))
