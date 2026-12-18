W="""Você 0.0 0.24|sabe 0.32 0.48|qual 0.64 0.8|cidade 0.88 1.2|do 1.28 1.36|Brasil 1.4 1.76|tem 1.84 2.0|mais 2.08 2.32|boi 2.4 2.6|do 2.64 2.72|que 2.76 2.8|qualquer 2.88 3.2|outra? 3.28 3.68|Lá 4.08 4.24|são 4.32 4.48|mais 4.52 4.64|de 4.72 4.88|dois 4.96 5.12|milhões 5.2 5.6|e 5.68 5.76|setecentos 5.84 6.32|mil 6.48 6.64|bois. 6.72 7.36|E 7.52 7.6|só 7.68 7.76|sessenta 7.84 8.32|e 8.4 8.48|cinco 8.52 8.64|mil 8.8 8.88|moradores. 8.96 9.6|Dá 9.92 10.08|mais 10.12 10.24|de 10.32 10.4|quarenta 10.48 10.96|bois 11.04 11.28|para 11.36 11.44|cada 11.52 11.76|pessoa. 11.84 12.56|Ela 12.8 12.96|fica 13.013 13.12|no 13.2 13.28|Pará, 13.4 13.76|e 14.0 14.04|o 14.08 14.12|território 14.16 14.56|dela 14.64 14.88|é 14.96 15.04|maior 15.08 15.28|que 15.36 15.44|países 15.52 15.84|inteiros, 15.92 16.56|como 16.64 16.72|a 16.747 16.773|Holanda. 16.8 17.52|O 17.76 17.8|nome 17.84 18.0|dessa 18.08 18.24|cidade 18.32 18.8|é... 18.96 19.76|São 19.8 20.0|Félix 20.16 20.56|do 20.6 20.64|Xingu. 20.72 21.2|Há 21.6 21.68|mais 21.72 21.84|de 21.92 22.0|dez 22.08 22.32|anos, 22.48 22.8|ela 22.88 22.96|tem 23.04 23.12|o 23.16 23.2|maior 23.28 23.52|rebanho 23.6 24.0|de 24.04 24.08|bois 24.16 24.32|do 24.36 24.4|Brasil, 24.48 24.96|segundo 25.2 25.52|o 25.56 25.6|IBGE. 25.68 26.32|E 26.72 26.8|na 26.84 26.88|sua 26.92 27.04|cidade, 27.12 27.68|tem 27.76 27.84|mais 27.88 28.08|gente 28.12 28.48|ou 28.64 28.72|mais 28.76 28.96|boi? 29.04 29.52|Comenta 29.6 29.92|aí. 29.96 30.4"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
def fi(word,after=0):
    for k in range(after,len(ws)):
        if ws[k][0]==word: return k
    raise SystemExit("missing "+word)
REV=fi("São")
B=[0,fi("Lá"),fi("E"),fi("Dá"),fi("Ela"),fi("O"),REV,fi("Há"),fi("E",fi("IBGE.")),len(ws)]
assert ws[REV-1][0]=="é..."
print([ws[b][0] for b in B[:-1]])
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
