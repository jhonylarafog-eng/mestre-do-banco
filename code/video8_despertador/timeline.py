import json
WORDS=json.load(open('/home/claude/work/v8/words.json'))
TXT={
"N1":"Você é o despertador às seis da manhã!",
"A1":"Bom dia! São seis horas! Vamos brilhar!",
"P1":"Só mais cinco minutinhos, por favor!",
"A2":"Tá bom! Mas é só cinco!",
"A3":"Seis e cinco! Bom dia de novo!",
"P2":"Mais cinco minutinhos!",
"A4":"Seis e meia! Eu só quero ajudar!",
"P3":"Calma! Eu já levanto!",
"A5":"Quase oito horas! Você está muito atrasado!",
"P4":"Por que você não me acordou?!",
"N2":"Marca quem aperta a soneca dez vezes!",
}
SC=[("c1","N1",3.1,0.25),("c2","A1",3.2,0.3),("c3","P1",2.5,0.3),("c4","A2",2.2,0.3),("c5","A3",3.1,0.3),
    ("c6","P2",2.4,0.3),("c7","A4",2.8,0.3),("c8","P3",2.8,0.3),("c9","A5",4.1,0.25),("c10","P4",3.4,0.35),("c11","N2",4.0,0.25)]
START={};t=0
for n,v,l,o in SC:
    START[n]=t;t+=l
TOTAL=round(t,2)
def scene_at(t):
    for n,v,l,o in SC:
        if START[n]<=t<START[n]+l: return n,t-START[n],l
    return SC[-1][0],SC[-1][2],SC[-1][2]
def caption_words(name):
    for n,v,l,o in SC:
        if n==name and v in TXT:
            ws=TXT[v].split(); tm=[(float(a),float(b),w) for a,b,w in WORDS[v]]
            if len(ws)==len(tm): return [(w,tm[i][0]+o,tm[i][1]+o) for i,w in enumerate(ws)]
            a=tm[0][0]; b=tm[-1][1]; tot=sum(len(w)+1 for w in ws); cur=a; out=[]
            for w in ws:
                d=(b-a)*(len(w)+1)/tot; out.append((w,cur+o,cur+d+o)); cur+=d
            return out
    return []
def word_t(name,i):
    return caption_words(name)[i][1]
def talking(name,lt):
    for w,a,b in caption_words(name):
        if a-0.03<=lt<=b+0.05: return True
    return False
