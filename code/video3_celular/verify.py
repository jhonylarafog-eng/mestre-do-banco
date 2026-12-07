import subprocess,numpy as np,re
from faster_whisper import WhisperModel
from timeline import *
raw=subprocess.run(['ffmpeg','-v','error','-i','final.mp4','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32)
m=WhisperModel("small",device="cpu",compute_type="int8")
segs,_=m.transcribe(a,language="pt",word_timestamps=True)
heard=[(w.start,w.word.strip()) for s in segs for w in s.words]
norm=lambda s: re.sub(r'[^a-zà-ú0-9]','',s.lower())
cap=[(START[n]+a_,w) for n,v,l,o in SC for (w,a_,b_) in caption_words(n)]
j=0; bad=[]
for t,w in cap:
    best=None
    for k in range(max(0,j-3),min(len(heard),j+6)):
        if norm(heard[k][1])==norm(w) or (len(norm(w))>3 and norm(heard[k][1])[:4]==norm(w)[:4]):
            best=k;break
    if best is None: print('?? ',w,round(t,2)); continue
    j=best+1; d=heard[best][0]-t
    flag='  <<<' if abs(d)>0.15 else ''
    if flag: bad.append((w,round(t,2),round(d,2)))
    print(f'{w:12s} cap={t:6.2f} heard={heard[best][0]:6.2f} d={d:+.2f}{flag}')
print('BAD',bad)
