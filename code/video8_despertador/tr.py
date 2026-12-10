import json,subprocess,numpy as np,re
from faster_whisper import WhisperModel
TXT={"N1":"Você é o despertador às seis da manhã!","A1":"Bom dia! São seis horas! Vamos brilhar!","P1":"Só mais cinco minutinhos, por favor!","A2":"Tá bom! Mas é só cinco!","A3":"Seis e cinco! Bom dia de novo!","P2":"Mais cinco minutinhos!","A4":"Seis e meia! Eu só quero ajudar!","P3":"Calma! Eu já levanto!","A5":"Quase oito horas! Você está muito atrasado!","P4":"Por que você não me acordou?!","N2":"Marca quem aperta a soneca dez vezes!"}
m=WhisperModel("small",device="cpu",compute_type="int8")
out={}
for n in TXT:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"wav/{n}.wav","-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.float32)
    segs,_=m.transcribe(a,language="pt",word_timestamps=True,initial_prompt=TXT[n])
    out[n]=[(round(w.start,2),round(w.end,2),w.word.strip()) for s in segs for w in s.words]
    print(n,len(TXT[n].split()),len(out[n]),[w[2] for w in out[n]])
json.dump(out,open("words.json","w"),ensure_ascii=False)
