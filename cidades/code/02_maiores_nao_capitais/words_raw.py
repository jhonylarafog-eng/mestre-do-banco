W="""Você 0.0 0.24|sabia 0.28 0.64|qual 0.72 0.88|é 0.96 0.987|a 1.013 1.04|maior 1.12 1.36|cidade 1.44 1.76|do 1.84 1.92|Brasil 1.96 2.32|que 2.4 2.48|não 2.64 2.8|é 2.84 2.88|capital? 3.12 3.44|Vamos 3.92 4.16|ver 4.24 4.32|o 4.36 4.4|top 4.52 4.64|cinco. 4.72 5.12|Em 5.44 5.52|quinto 5.6 5.84|lugar, 5.88 6.48|Duque 6.56 6.8|de 6.84 6.88|Caxias, 6.96 7.48|no 7.52 7.6|Rio 7.68 7.76|de 7.8 7.84|Janeiro, 7.96 8.4|com 8.48 8.56|mais 8.6 8.72|de 8.8 8.84|oitocentos 8.88 9.52|e 9.6 9.64|oito 9.68 9.84|mil 10.0 10.08|moradores. 10.16 10.88|Em 11.12 11.28|quarto, 11.32 11.92|São 11.96 12.08|Bernardo 12.16 12.56|do 12.6 12.64|Campo, 12.72 13.067|em 13.093 13.12|São 13.2 13.28|Paulo, 13.44 13.92|quase 13.96 14.16|oitocentos 14.24 14.8|e 14.88 14.92|onze 14.96 15.12|mil. 15.28 15.76|Em 15.8 15.84|terceiro, 15.92 16.56|São 16.64 16.72|Gonçalo, 16.8 17.4|no 17.44 17.48|Rio 17.52 17.6|de 17.68 17.72|Janeiro, 17.76 18.32|quase 18.36 18.56|novecentos 18.64 19.28|mil. 19.44 19.92|Em 20.0 20.08|segundo, 20.16 20.64|Campinas, 20.8 21.307|em 21.333 21.36|São 21.44 21.52|Paulo, 21.68 22.16|mais 22.2 22.32|de 22.4 22.48|um 22.52 22.56|milhão 22.64 22.96|e 23.04 23.12|cem 23.2 23.28|mil. 23.36 23.84|E 23.88 23.92|a 23.96 24.0|maior 24.08 24.32|cidade 24.4 24.72|do 24.8 24.84|Brasil 24.88 25.2|que 25.28 25.36|não 25.44 25.6|é 25.64 25.68|capital 25.96 26.24|é 26.32 26.4|Guarulhos, 26.48 27.067|em 27.093 27.12|São 27.2 27.28|Paulo, 27.44 27.92|quase 27.96 28.24|um 28.28 28.32|milhão 28.4 28.72|e 28.8 28.88|trezentos 28.92 29.44|mil 29.52 29.6|moradores. 29.68 30.56|Ela 30.613 30.72|tem 30.8 30.88|mais 30.96 31.2|gente 31.28 31.44|que 31.52 31.76|quinze 31.84 32.08|capitais 32.16 32.56|do 32.64 32.68|Brasil. 32.72 33.44|E 33.467 33.493|a 33.52 33.56|sua 33.6 33.76|cidade, 33.96 34.4|quantos 34.48 34.6|moradores 34.64 35.04|tem? 35.12 35.6|Comenta 35.68 35.92|aí. 35.96 36.4"""
import json,subprocess,numpy as np,wave
ws=[(a,float(b),float(c)) for a,b,c in (x.split() for x in W.split("|"))]
# line boundaries (first word index of each line)
B=[0,13,18,36,50,61,74,85,96,105,len(ws)]
assert ws[85][0].startswith("Guarulhos") and ws[105][0]=="E" and ws[96][0]=="Ela"
SR=44100
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","talis_raw.mp3","-ar",str(SR),"-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
# pausa dramatica antes da revelacao + pequenas pausas entre linhas
ins={13:0.15,18:0.15,36:0.2,50:0.2,61:0.2,74:0.25,85:1.25,96:0.2,105:0.25}
segs=[];shift=0.0;cur=0;newws=[]
cuts=sorted(ins)
for i,(w,s,e) in enumerate(ws):
    if i in ins:
        t=(ws[i-1][2]+s)/2; k=int(t*SR)
        segs.append(x[cur:k]); segs.append(np.zeros(int(ins[i]*SR),np.float32)); cur=k; shift+=ins[i]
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
