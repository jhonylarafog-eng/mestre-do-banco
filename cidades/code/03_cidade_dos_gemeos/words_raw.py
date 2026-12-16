W="""Você 0.0 0.24|sabia 0.28 0.64|que 0.68 0.72|existe 0.8 1.04|uma 1.12 1.2|cidade 1.4 1.6|no 1.68 1.76|Brasil 1.8 2.24|onde 2.32 2.48|nascem 2.56 2.88|gêmeos 2.96 3.28|o 3.4 3.52|tempo 3.64 3.84|todo? 4.0 4.24|No 4.72 4.8|Brasil, 4.84 5.52|menos 5.6 5.76|de 5.84 6.08|um 6.16 6.24|em 6.32 6.4|cada 6.48 6.64|cem 6.8 6.96|nascimentos 7.04 7.6|é 7.64 7.68|de 7.72 7.76|gêmeos. 7.84 8.56|Mas 8.8 8.96|numa 9.04 9.16|comunidade 9.2 9.68|rural 9.76 10.08|dessa 10.16 10.32|cidade, 10.56 11.04|chegou 11.12 11.32|a 11.36 11.4|ser 11.44 11.76|um 11.84 12.0|em 12.08 12.16|cada 12.24 12.4|dez. 12.56 13.28|Dez 13.52 13.84|vezes 13.92 14.24|mais 14.32 14.56|que 14.6 14.64|a 14.68 14.72|média 14.8 15.04|do 15.08 15.12|país. 15.2 15.84|Ela 16.08 16.32|fica 16.36 16.56|no 16.6 16.64|noroeste 16.72 17.2|do 17.28 17.32|Rio 17.36 17.44|Grande 17.52 17.68|do 17.76 17.84|Sul, 17.92 18.32|pertinho 18.48 18.8|da 18.84 18.88|Argentina. 19.16 19.6|E 19.92 20.0|o 20.027 20.053|nome 20.08 20.24|dessa 20.32 20.48|cidade 20.56 21.04|é... 21.2 22.0|Cândido 22.08 22.4|Godói, 22.52 23.12|a 23.16 23.2|Terra 23.36 23.6|dos 23.68 23.76|Gêmeos. 23.84 24.4|Lá 24.8 24.96|moram 25.04 25.28|pouco 25.333 25.52|mais 25.6 25.76|de 25.84 25.92|seis 26.0 26.16|mil 26.32 26.4|pessoas, 26.48 27.12|e 27.36 27.4|a 27.44 27.48|cidade 27.52 27.76|até 27.84 28.0|faz 28.08 28.32|festa 28.36 28.64|de 28.72 28.8|gêmeos. 28.84 29.52|Segundo 29.76 30.08|pesquisadores 30.16 30.8|da 30.88 30.96|UFRGS, 31.04 32.24|a 32.48 32.533|explicação 32.587 33.04|está 33.12 33.307|na 33.333 33.36|genética. 33.44 34.16|Poucas 34.56 34.88|famílias 34.92 35.28|de 35.32 35.36|imigrantes 35.4 35.84|alemães 35.96 36.32|fundaram 36.44 36.8|a 36.827 36.853|região, 36.88 37.6|e 37.64 37.68|essa 37.76 37.84|tendência 37.92 38.4|foi 38.44 38.56|passando 38.68 38.96|de 39.04 39.12|geração 39.24 39.68|em 39.72 39.76|geração. 39.84 40.4|E 40.88 40.92|a 40.96 40.987|sua 41.013 41.12|cidade, 41.2 41.84|tem 41.92 42.0|alguma 42.04 42.24|curiosidade 42.32 42.8|assim? 42.88 43.32|Comenta 43.52 43.84|aí. 43.92 44.4"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
def idx(word,after=0):
    for i in range(after,len(ws)):
        if ws[i][0]==word: return i
    raise SystemExit("faltou "+word)
B=[0,idx("No"),idx("Mas"),idx("Dez"),idx("Ela"),idx("E",50),idx("Cândido"),idx("Lá"),idx("Segundo"),idx("E",100),len(ws)]
REV=B[6]
print(B,[ws[b][0] for b in B[:-1]])
SR=44100
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","talis_raw.mp3","-ar",str(SR),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
def quiet_point(a,b):
    fr=int(0.01*SR); ia,ib=int(a*SR),int(b*SR); best=None
    for i in range(ia,max(ia+1,ib-fr),fr//2):
        e=float(np.sqrt(np.mean(x[i:i+fr]**2)))
        if best is None or e<best[0]: best=(e,i+fr//2)
    return best[1]
ins={B[1]:0.1,B[2]:0.1,B[3]:0.1,B[4]:0.15,B[5]:0.15,REV:1.1,B[7]:0.15,B[8]:0.15,B[9]:0.2}
segs=[];shift=0.0;cur=0;newws=[];F=int(0.08*SR)
for i,(w,s,e) in enumerate(ws):
    if i in ins:
        pe=ws[i-1][2]
        k=quiet_point(pe-0.02, s+0.02) if i!=REV else quiet_point(pe-0.05, s+0.01)
        seg=x[cur:k].copy()
        if i==REV:
            n=min(F,len(seg)); seg[-n:]*=np.linspace(1,0,n)
        segs.append(seg); segs.append(np.zeros(int(ins[i]*SR),np.float32))
        if i==REV:
            nxt=x[k:k+F].copy(); nxt*=np.linspace(0,1,len(nxt)); x[k:k+F]=nxt
        cur=k; shift+=ins[i]
    newws.append((w,round(s+shift,3),round(e+shift,3)))
segs.append(x[cur:]); y=np.concatenate(segs)
wf=wave.open("voice.wav","wb");wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(SR);wf.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());wf.close()
lines=[]
for n in range(10):
    a,b=B[n],B[n+1]; st=newws[a][1]
    lines.append({"n":n,"start":st,"dur":round(newws[b-1][2]-st,3),"words":[[w,round(s-st,3),round(e-st,3)] for w,s,e in newws[a:b]]})
total=round(len(y)/SR+0.9,2)
json.dump({"lines":lines,"total":total},open("tl.json","w"),ensure_ascii=False)
print(total,[(l["start"],l["dur"]) for l in lines])
