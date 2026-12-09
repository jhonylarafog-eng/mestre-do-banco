import numpy as np,subprocess,sys,wave
SR=24000
for n in sys.argv[1:]:
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'wav/{n}.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).copy()
    fr=int(0.01*SR); e=np.array([np.sqrt(np.mean(x[i:i+fr]**2)) for i in range(0,len(x),fr)])
    thr=10**(-40/20)*np.abs(x).max()*0+ 10**(-40/20)
    quiet=e<thr; out=[]; i=0; maxq=int(0.20/0.01)
    while i<len(e):
        if quiet[i]:
            j=i
            while j<len(e) and quiet[j]: j+=1
            keep=min(j-i,maxq); out.append(x[i*fr:(i+keep)*fr]); i=j
        else:
            out.append(x[i*fr:(i+1)*fr]); i+=1
    y=np.concatenate(out)
    pcm=(np.clip(y,-1,1)*32767).astype(np.int16)
    w=wave.open(f'wav/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes());w.close()
    print(n,round(len(x)/SR,2),'->',round(len(y)/SR,2))
