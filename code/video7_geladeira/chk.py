import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for n in sys.argv[1:]:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"wav/{n}.wav","-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.float32)
    segs,_=m.transcribe(a,language="pt",word_timestamps=True)
    ws=[(round(w.start,2),round(w.end,2),w.word.strip()) for s in segs for w in s.words]
    print(n,round(len(a)/16000,2),'s',len(ws),'w',round(len(ws)/(len(a)/16000),2),'w/s |',' '.join(w[2] for w in ws))
    print('   gaps:',[ (ws[i][2],round(ws[i+1][0]-ws[i][1],2)) for i in range(len(ws)-1) if ws[i+1][0]-ws[i][1]>0.15])
