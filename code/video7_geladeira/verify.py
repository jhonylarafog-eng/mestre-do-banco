import subprocess,numpy as np,re
from faster_whisper import WhisperModel
from timeline import *
# 1) transcreve o audio do proprio final.mp4
raw=subprocess.run(['ffmpeg','-v','error','-i','final.mp4','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32)
m=WhisperModel("small",device="cpu",compute_type="int8")
segs,_=m.transcribe(a,language="pt",word_timestamps=True)
heard=[(w.start,w.word.strip()) for s in segs for w in s.words]
# 2) trilha so de vozes (mesmo posicionamento do audio.py) para conferir o inicio real das palavras
SR=16000; vox=np.zeros(len(a)+SR)
for n,v,l,o in SC:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'wav/{v}.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    i=int((START[n]+o)*SR); vox[i:i+len(x)]+=x[:len(vox)-i]
fr=int(0.01*SR); rms=np.array([np.sqrt(np.mean(vox[i:i+fr]**2)) for i in range(0,len(vox)-fr,fr)])
db=20*np.log10(rms+1e-9)
def onset(t):
    # primeiro quadro com voz (> -40 dB) depois de pelo menos 50 ms de silencio, perto de t
    best=None
    for k in range(max(5,int((t-0.3)*100)),min(len(db),int((t+0.3)*100))):
        if db[k]>-40 and np.all(db[k-5:k]<-40):
            if best is None or abs(k/100-t)<abs(best-t): best=k/100
    return best
norm=lambda s: re.sub(r'[^a-zà-ú0-9]','',s.lower())
cap=[(START[n]+a_,w) for n,v,l,o in SC for (w,a_,b_) in caption_words(n)]
j=0; bad=[]; miss=[]
for t,w in cap:
    best=None
    for k in range(j,min(len(heard),j+6)):
        if norm(heard[k][1])==norm(w) or (len(norm(w))>3 and norm(heard[k][1])[:4]==norm(w)[:4]) or (norm(w)=='tava' and norm(heard[k][1])=='estava') or (norm(w)=='tá' and norm(heard[k][1])=='está') or (norm(w)=='três' and norm(heard[k][1])=='3'):
            best=k;break
    if best is None: miss.append((w,round(t,2))); print('?? ',w,round(t,2)); continue
    j=best+1; d=heard[best][0]-t; note=''
    if abs(d)>0.15:
        on=onset(t)
        if on is not None and abs(on-t)<=0.05: note=f'  (whisper erra; inicio real da voz={on:.2f} confere)'
        else: bad.append((w,round(t,2),round(d,2))); note='  <<<'
    print(f'{w:12s} cap={t:6.2f} heard={heard[best][0]:6.2f} d={d:+.2f}{note}')
print('NAO_OUVIDAS',miss)
print('BAD',bad)
