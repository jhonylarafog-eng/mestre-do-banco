W="""Você 0.0 0.24|sabe 0.32 0.56|qual 0.64 0.8|cidade 0.88 1.28|do 1.32 1.36|Brasil 1.44 1.84|tem 1.92 2.0|o 2.04 2.08|nome 2.2 2.32|mais 2.4 2.64|comprido? 2.76 3.44|O 3.68 3.76|nome 3.88 4.0|dela 4.04 4.32|tem 4.4 4.64|vinte 4.72 4.96|e 5.0 5.04|oito 5.08 5.2|letras. 5.36 6.0|Ela 6.16 6.4|fica 6.453 6.56|em 6.6 6.64|Mato 6.72 6.96|Grosso, 7.0 7.52|pertinho 7.68 8.0|da 8.04 8.08|fronteira 8.16 8.48|com 8.56 8.64|a 8.667 8.693|Bolívia. 8.72 9.52|E 9.56 9.6|já 9.64 9.76|foi 9.84 9.92|a 9.96 10.0|capital 10.2 10.4|do 10.44 10.48|estado, 10.56 11.12|muito 11.16 11.52|antes 11.64 11.76|de 11.8 11.84|Cuiabá. 11.92 12.4|O 12.88 12.92|nome 12.96 13.12|dessa 13.16 13.36|cidade 13.44 13.92|é... 14.0 14.8|Vila 14.84 15.12|Bela 15.2 15.52|da 15.56 15.6|Santíssima 15.68 16.32|Trindade. 16.4 17.16|São 17.36 17.6|vinte 17.68 17.92|e 17.96 18.0|oito 18.08 18.16|letras, 18.32 18.8|contra 18.96 19.12|só 19.16 19.36|três 19.44 19.76|de 19.84 19.92|cidades 19.96 20.32|como 20.4 20.56|Itu, 20.68 21.12|Ubá 21.24 21.6|e 21.64 21.68|Icó. 21.76 22.16|Ela 22.64 22.8|foi 22.84 22.96|fundada 23.08 23.36|em 23.44 23.52|mil 23.6 23.68|setecentos 23.76 24.32|e 24.4 24.48|cinquenta 24.52 24.8|e 24.88 24.96|dois, 25.0 25.52|e 25.6 25.68|hoje 25.72 25.92|tem 26.0 26.16|pouco 26.24 26.48|mais 26.56 26.72|de 26.8 26.88|dezesseis 26.96 27.44|mil 27.6 27.68|moradores. 27.76 28.4|E 28.88 28.92|o 28.96 29.013|nome 29.067 29.12|da 29.2 29.28|sua 29.333 29.44|cidade, 29.68 30.08|é 30.12 30.16|grande 30.24 30.56|ou 30.72 30.8|pequeno? 30.88 31.36|Comenta 31.6 32.0|aí. 32.04 32.48"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
def fi(word,after=0):
    for k in range(after,len(ws)):
        if ws[k][0]==word: return k
    raise SystemExit("missing "+word)
REV=fi("Vila")
B=[0,fi("O"),fi("Ela"),fi("E"),fi("O",fi("Cuiabá.")),REV,fi("São",REV),fi("Ela",REV),fi("E",fi("moradores.")),len(ws)]
assert ws[REV-1][0]=="é..."
print([ws[k][0] for k in B[:-1]])
SR=44100
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","talis_raw.mp3","-ar",str(SR),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
def quiet_point(a,b):
    # ponto mais silencioso entre a e b (s), em janelas de 10 ms
    fr=int(0.01*SR); ia,ib=int(a*SR),int(b*SR)
    best=None
    for i in range(ia,max(ia+1,ib-fr),fr//2):
        e=float(np.sqrt(np.mean(x[i:i+fr]**2)))
        if best is None or e<best[0]: best=(e,i+fr//2)
    return best[1]
ins={b:0.15 for b in B[1:-1]}; ins[B[2]]=0.1; ins[REV]=1.1
segs=[];shift=0.0;cur=0;newws=[]
F=int(0.08*SR)
for i,(w,s,e) in enumerate(ws):
    if i in ins:
        pe=ws[i-1][2]
        k=quiet_point(pe-0.02, s+0.02) if i!=REV else quiet_point(pe-0.05, s+0.01)
        seg=x[cur:k].copy()
        if i==REV:  # fade-out suave no "é..." e fade-in no nome
            n=min(F,len(seg)); seg[-n:]*=np.linspace(1,0,n)
        segs.append(seg); segs.append(np.zeros(int(ins[i]*SR),np.float32))
        if i==REV:
            nxt=x[k:k+F].copy(); nxt*=np.linspace(0,1,len(nxt)); x[k:k+F]=nxt
        cur=k; shift+=ins[i]
    newws.append((w,round(s+shift,3),round(e+shift,3)))
segs.append(x[cur:]); y=np.concatenate(segs)
wf=wave.open("voice.wav","wb");wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(SR);wf.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());wf.close()
lines=[]
for n in range(len(B)-1):
    a,b=B[n],B[n+1]; st=newws[a][1]
    lines.append({"n":n,"start":st,"dur":round(newws[b-1][2]-st,3),"words":[[w,round(s-st,3),round(e-st,3)] for w,s,e in newws[a:b]]})
total=round(len(y)/SR+0.9,2)
json.dump({"lines":lines,"total":total},open("tl.json","w"),ensure_ascii=False)
print(total,[(l["start"],l["dur"]) for l in lines])
