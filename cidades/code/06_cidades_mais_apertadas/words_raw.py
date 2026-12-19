W="""Você 0.0 0.24|sabe 0.32 0.48|qual 0.56 0.72|é 0.747 0.773|a 0.8 0.84|cidade 0.88 1.28|mais 1.44 1.6|apertada 1.68 2.16|do 2.2 2.24|Brasil? 2.32 2.96|É 3.2 3.28|a 3.307 3.333|que 3.36 3.44|tem 3.52 3.68|mais 3.76 3.92|gente 4.0 4.24|espremida 4.32 4.8|em 4.88 4.96|cada 5.0 5.2|quilômetro 5.28 5.68|quadrado. 5.76 6.44|Vamos 6.64 6.88|ver 6.92 6.96|o 7.04 7.08|top 7.12 7.28|cinco. 7.36 7.76|Em 8.16 8.24|quinto 8.32 8.48|lugar, 8.56 9.12|Carapicuíba, 9.2 10.0|em 10.04 10.08|São 10.16 10.24|Paulo, 10.4 10.8|com 10.88 10.96|onze 11.04 11.36|mil 11.52 11.6|e 11.68 11.76|duzentas 11.8 12.16|pessoas 12.24 12.72|por 12.8 12.88|quilômetro 12.96 13.28|quadrado. 13.36 13.92|Em 14.24 14.32|quarto, 14.4 14.96|Osasco, 15.08 15.76|quase 15.8 16.0|empatada, 16.08 16.72|só 16.76 16.88|um 16.92 16.96|pouquinho 17.04 17.36|a 17.44 17.48|mais. 17.52 17.92|Em 18.16 18.24|terceiro, 18.36 18.88|São 18.96 19.12|João 19.2 19.36|de 19.44 19.52|Meriti, 19.6 20.08|no 20.12 20.16|Rio 20.24 20.32|de 20.36 20.4|Janeiro, 20.52 20.88|com 20.96 21.04|doze 21.12 21.36|mil 21.52 21.6|e 21.68 21.76|quinhentas. 21.8 22.52|Em 22.64 22.72|segundo, 22.8 23.36|Diadema, 23.44 24.08|com 24.16 24.24|quase 24.28 24.48|doze 24.64 24.88|mil 25.04 25.12|e 25.2 25.28|oitocentas. 25.32 26.12|E 26.24 26.28|a 26.32 26.36|cidade 26.4 26.8|mais 26.88 27.04|apertada 27.12 27.52|do 27.6 27.64|Brasil 27.68 28.08|é... 28.24 28.8|Taboão 28.88 29.2|da 29.28 29.36|Serra, 29.52 29.787|em 29.813 29.84|São 29.92 30.0|Paulo, 30.16 30.56|com 30.64 30.72|mais 30.76 30.88|de 30.96 31.12|treze 31.2 31.44|mil 31.68 31.76|e 31.84 31.92|quatrocentas 31.96 32.48|pessoas 32.64 33.12|por 33.16 33.2|quilômetro 33.28 33.68|quadrado. 33.76 34.56|Isso 34.6 34.72|é 34.76 34.8|mais 34.88 34.96|de 35.04 35.2|quinhentas 35.28 35.84|vezes 35.92 36.24|a 36.293 36.347|média 36.4 36.56|do 36.64 36.72|Brasil. 36.76 37.52|E 37.547 37.573|a 37.6 37.64|cidade 37.68 37.92|de 38.0 38.08|São 38.16 38.32|Paulo 38.44 38.72|nem 38.773 38.88|aparece 38.96 39.36|no 39.44 39.52|top 39.6 39.68|cinco. 39.84 40.48|E 40.507 40.533|a 40.56 40.6|sua 40.64 40.72|cidade, 40.8 41.44|é 41.467 41.493|apertada 41.52 42.16|ou 42.24 42.4|tem 42.48 42.56|espaço 42.64 42.96|de 43.04 43.12|sobra? 43.227 43.68|Comenta 43.76 44.0|aí. 44.04 44.48"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
def fi(word,after=0):
    for k in range(after,len(ws)):
        if ws[k][0]==word: return k
    raise SystemExit("missing "+word)
REV=fi("Taboão")
e1=fi("Em")
B=[0,fi("É"),e1,fi("Em",e1+1),fi("Em",fi("quarto,")),fi("Em",fi("terceiro,")),fi("E",fi("segundo,")),REV,fi("Isso"),fi("E",fi("Brasil.",REV)),fi("E",fi("cinco.",REV)),len(ws)]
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
