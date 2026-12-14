import numpy as np,subprocess,wave
SR=24000
for n in range(10):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'wav/raw{n}.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).copy()
    fr=int(0.01*SR); e=np.array([np.sqrt(np.mean(x[i:i+fr]**2)) for i in range(0,len(x),fr)])
    q=e<10**(-38/20)
    s=np.argmax(~q); t=len(q)-np.argmax(~q[::-1])
    out=[];i=s;maxq=16
    while i<t:
        if q[i]:
            j=i
            while j<t and q[j]: j+=1
            out.append(x[i*fr:(i+min(j-i,maxq))*fr]); i=j
        else: out.append(x[i*fr:(i+1)*fr]); i+=1
    y=np.concatenate(out)
    w=wave.open(f'wav/s{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
    # extra speed 1.1 via atempo
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'wav/s{n}.wav','-af','atempo=1.1','-ar','24000',f'wav/v{n}.wav'])
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'wav/v{n}.wav'],capture_output=True,text=True).stdout)
    print(n,round(len(x)/SR,2),'->',round(d,2))
