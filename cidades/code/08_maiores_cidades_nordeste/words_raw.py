W="""Você 0.0 0.24|sabe 0.32 0.56|qual 0.64 0.72|é 0.8 0.827|a 0.853 0.88|maior 0.96 1.28|cidade 1.36 1.68|do 1.76 1.8|Nordeste? 1.84 2.48|Muita 2.88 3.12|gente 3.2 3.44|chuta 3.52 3.76|Salvador. 3.84 4.6|Mas 4.8 4.96|o 5.0 5.04|último 5.08 5.36|Censo 5.44 5.84|mudou 5.88 6.16|esse 6.28 6.4|ranking. 6.48 6.96|Vamos 7.2 7.44|ver 7.52 7.6|o 7.64 7.68|top 7.76 7.92|cinco. 8.0 8.6|Em 8.8 8.96|quinto 9.0 9.2|lugar, 9.28 9.84|Maceió, 9.92 10.64|com 10.72 10.8|quase 10.88 11.12|novecentos 11.16 11.76|e 11.8 11.84|sessenta 11.92 12.24|mil 12.4 12.56|moradores. 12.64 13.28|Em 13.6 13.76|quarto, 13.84 14.4|São 14.48 14.64|Luís, 14.72 15.12|com 15.2 15.28|pouco 15.36 15.6|mais 15.68 15.84|de 15.92 16.0|um 16.04 16.08|milhão. 16.16 16.56|Em 16.96 17.04|terceiro, 17.12 17.68|Recife, 17.76 18.4|com 18.48 18.56|quase 18.64 18.88|um 18.96 19.0|milhão 19.04 19.28|e 19.32 19.36|meio. 19.44 19.84|Em 20.16 20.24|segundo, 20.32 20.8|Salvador, 20.96 21.6|com 21.68 21.76|dois 21.84 22.0|milhões, 22.08 22.56|quatrocentos 22.6 23.12|e 23.2 23.28|dezessete 23.36 23.76|mil. 23.92 24.16|E 24.48 24.56|a 24.6 24.64|maior 24.72 24.96|cidade 25.04 25.36|do 25.44 25.52|Nordeste 25.6 26.08|é... 26.16 26.88|Fortaleza, 26.96 27.76|com 27.84 27.92|dois 28.0 28.24|milhões, 28.32 28.72|quatrocentos 28.8 29.36|e 29.44 29.52|vinte 29.573 29.68|e 29.76 29.8|oito 29.84 29.92|mil 30.16 30.24|moradores. 30.32 30.96|A 31.36 31.4|diferença 31.44 31.84|para 31.92 32.0|Salvador 32.08 32.56|é 32.64 32.72|de 32.8 32.88|só 32.92 33.04|onze 33.2 33.52|mil 33.6 33.68|pessoas. 33.76 34.56|Em 34.8 34.88|dois 34.92 35.04|mil 35.12 35.16|e 35.2 35.28|dez, 35.4 35.68|Salvador 35.76 36.16|ainda 36.24 36.4|estava 36.48 36.72|na 36.8 36.88|frente, 36.92 37.36|com 37.4 37.44|mais 37.52 37.68|de 37.72 37.76|duzentos 37.84 38.32|mil 38.4 38.48|moradores 38.56 38.96|de 39.0 39.04|vantagem. 39.12 40.08|Hoje, 40.12 40.64|Fortaleza 40.76 41.12|é 41.16 41.2|a 41.253 41.307|quarta 41.36 41.68|maior 41.76 42.0|cidade 42.2 42.4|do 42.44 42.48|Brasil. 42.56 42.96|E 43.44 43.52|você, 43.56 44.16|é 44.24 44.28|de 44.32 44.4|qual 44.48 44.56|cidade 44.76 44.96|do 45.0 45.04|Nordeste? 45.12 45.84|Comenta 45.92 46.16|aí. 46.2 46.64"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
def fi(word,after=0):
    for k in range(after,len(ws)):
        if ws[k][0]==word: return k
    raise SystemExit("missing "+word)
REV=fi("Fortaleza,")
e1=fi("Em")
B=[0,fi("Muita"),e1,fi("Em",e1+1),fi("Em",fi("quarto,")),fi("Em",fi("terceiro,")),fi("E",fi("segundo,")),REV,fi("A",REV),fi("Em",REV),fi("Hoje,"),fi("E",fi("Hoje,")),len(ws)]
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
