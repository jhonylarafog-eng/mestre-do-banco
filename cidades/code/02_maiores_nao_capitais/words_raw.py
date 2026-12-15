W="""Você 0.0 0.24|sabia 0.32 0.64|qual 0.72 0.88|é 0.96 0.987|a 1.013 1.04|maior 1.12 1.44|cidade 1.52 1.84|do 1.92 2.0|Brasil 2.04 2.4|que 2.48 2.64|não 2.72 2.88|é 2.92 2.96|capital? 3.2 3.52|Vamos 3.92 4.16|ver 4.24 4.32|o 4.36 4.4|top 4.52 4.64|cinco. 4.72 5.12|Em 5.44 5.52|quinto 5.6 5.84|lugar, 5.88 6.48|Duque 6.56 6.8|de 6.84 6.88|Caxias, 6.96 7.52|no 7.56 7.6|Rio 7.68 7.76|de 7.84 7.88|Janeiro, 7.92 8.56|com 8.64 8.72|mais 8.76 8.88|de 8.96 9.0|oitocentos 9.04 9.68|e 9.76 9.8|oito 9.84 10.0|mil 10.16 10.32|moradores. 10.4 11.2|Em 11.36 11.44|quarto, 11.52 12.16|São 12.2 12.32|Bernardo 12.4 12.8|do 12.84 12.88|Campo, 13.04 13.32|em 13.36 13.4|São 13.44 13.6|Paulo, 13.68 14.0|quase 14.24 14.48|oitocentos 14.56 15.2|e 15.28 15.32|onze 15.36 15.52|mil. 15.68 16.08|Em 16.24 16.32|terceiro, 16.44 17.04|São 17.12 17.28|Gonçalo, 17.32 17.92|no 17.96 18.0|Rio 18.08 18.16|de 18.2 18.24|Janeiro, 18.36 18.88|quase 18.96 19.2|novecentos 19.24 19.92|mil. 20.08 20.56|Em 20.64 20.72|segundo, 20.84 21.36|Campinas, 21.52 22.027|em 22.053 22.08|São 22.16 22.24|Paulo, 22.32 22.88|mais 22.96 23.12|de 23.2 23.36|um 23.4 23.44|milhão 23.52 23.84|e 23.92 24.08|cem 24.16 24.24|mil. 24.32 24.88|E 24.907 24.933|a 24.96 25.0|maior 25.04 25.36|cidade 25.44 25.76|do 25.8 25.84|Brasil 25.92 26.24|que 26.32 26.4|não 26.56 26.64|é 26.72 26.8|capital 27.08 27.36|é... 27.44 28.08|Guarulhos, 28.12 28.747|em 28.773 28.8|São 28.88 28.96|Paulo, 29.12 29.68|quase 29.72 30.0|um 30.16 30.24|milhão 30.32 30.64|e 30.72 30.8|trezentos 30.88 31.44|mil 31.6 31.68|moradores. 31.76 32.48|Ela 32.8 32.88|tem 32.96 33.12|mais 33.2 33.36|gente 33.44 33.68|que 33.76 33.84|quinze 34.08 34.32|capitais 34.4 34.88|do 34.92 34.96|Brasil. 35.04 35.64|E 35.84 35.88|a 35.92 35.96|sua 36.0 36.08|cidade, 36.16 36.8|quantos 36.88 37.04|moradores 37.12 37.52|tem? 37.64 38.0|Comenta 38.16 38.48|aí. 38.52 38.96"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
B=[0,13,18,36,50,61,74,85,96,105,len(ws)]
assert ws[85][0].startswith("Guarulhos") and ws[84][0]=="é..." and ws[105][0]=="E" and ws[96][0]=="Ela"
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
ins={13:0.12,18:0.12,36:0.15,50:0.15,61:0.15,74:0.2,85:1.1,96:0.15,105:0.2}
segs=[];shift=0.0;cur=0;newws=[]
F=int(0.08*SR)
for i,(w,s,e) in enumerate(ws):
    if i in ins:
        pe=ws[i-1][2]
        k=quiet_point(pe-0.02, s+0.02) if i!=85 else quiet_point(pe-0.05, s+0.01)
        seg=x[cur:k].copy()
        if i==85:  # fade-out suave no "é..." e fade-in no nome
            n=min(F,len(seg)); seg[-n:]*=np.linspace(1,0,n)
        segs.append(seg); segs.append(np.zeros(int(ins[i]*SR),np.float32))
        if i==85:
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
