W="""Você 0.0 0.24|sabia 0.28 0.64|qual 0.72 0.88|é 0.92 0.96|o 1.0 1.04|estado 1.12 1.44|com 1.56 1.68|mais 1.72 1.92|cidades 1.96 2.4|do 2.44 2.48|Brasil? 2.52 2.96|O 3.36 3.44|país 3.52 3.84|tem 3.92 4.08|cinco 4.16 4.4|mil 4.56 4.64|quinhentos 4.8 5.28|e 5.32 5.36|setenta 5.44 5.92|municípios. 6.0 7.04|Vamos 7.12 7.28|ver 7.32 7.36|o 7.44 7.48|top 7.52 7.68|cinco. 7.76 8.48|Em 8.56 8.64|quinto 8.68 8.88|lugar, 8.96 9.44|o 9.48 9.52|Paraná, 9.6 10.16|com 10.24 10.32|trezentos 10.4 10.88|e 10.96 11.0|noventa 11.04 11.28|e 11.32 11.36|nove. 11.44 12.08|Em 12.16 12.24|quarto, 12.32 12.8|a 12.84 12.88|Bahia, 12.96 13.44|com 13.52 13.6|quatrocentos 13.68 14.32|e 14.36 14.4|dezessete. 14.48 15.52|Em 15.6 15.68|terceiro, 15.8 16.32|o 16.36 16.4|Rio 16.48 16.56|Grande 16.64 16.88|do 16.92 16.96|Sul, 17.12 17.36|com 17.4 17.44|quatrocentos 17.52 18.16|e 18.24 18.28|noventa 18.32 18.56|e 18.64 18.72|sete. 18.8 19.52|Em 19.6 19.68|segundo, 19.76 20.32|São 20.36 20.48|Paulo, 20.64 20.96|com 21.04 21.12|seiscentos 21.2 21.76|e 21.84 21.92|quarenta 22.0 22.2|e 22.24 22.32|cinco. 22.4 23.12|E 23.16 23.2|o 23.24 23.28|estado 23.44 23.6|com 23.68 23.84|mais 23.92 24.08|cidades 24.16 24.56|do 24.6 24.64|Brasil 24.72 25.12|é... 25.2 25.92|Minas 26.0 26.16|Gerais, 26.24 26.8|com 26.88 26.96|oitocentos 27.04 27.68|e 27.76 27.84|cinquenta 27.92 28.24|e 28.32 28.4|três 28.48 28.64|municípios. 28.72 29.84|Sozinho, 29.96 30.48|ele 30.52 30.56|tem 30.64 30.8|quase 30.84 31.04|o 31.08 31.12|dobro 31.2 31.52|de 31.6 31.68|cidades 31.72 32.16|de 32.24 32.32|toda 32.48 32.64|a 32.68 32.72|região 32.8 33.04|Norte. 33.12 33.92|Enquanto 34.0 34.32|isso, 34.4 34.72|Roraima 34.8 35.2|tem 35.28 35.36|só 35.4 35.52|quinze, 35.6 36.24|e 36.28 36.32|o 36.347 36.373|Distrito 36.4 36.72|Federal, 36.8 37.44|só 37.48 37.6|um. 37.68 38.32|E 38.36 38.4|o 38.44 38.48|seu 38.52 38.64|estado, 38.84 39.28|quantas 39.36 39.6|cidades 39.707 39.92|tem? 40.0 40.48|Comenta 40.56 40.8|aí. 40.84 41.28"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
def fi(word,after=0):
    for k in range(after,len(ws)):
        if ws[k][0]==word: return k
    raise SystemExit("missing "+word)
REV=fi("Minas")
B=[0,fi("O"),fi("Em"),fi("Em",fi("Em")+1),fi("Em",fi("quarto,")),fi("Em",fi("terceiro,")),fi("E",fi("segundo,")),REV,fi("Sozinho,"),fi("Enquanto"),fi("E",fi("Enquanto")),len(ws)]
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
