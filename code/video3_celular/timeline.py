import json
WORDS=json.load(open('/home/claude/work/v4/words.json'))
TXT={
"N1":"E se você fosse o seu celular?",
"P1":"Seis da manhã, e eu já tô gritando pra acordar ele!",
"P2":"E o primeiro carinho do dia... é um tapa na minha cara!",
"P3":"Depois, ele me encara nove horas por dia. Nove!",
"P4":"Nem a mãe dele olha tanto pra ele!",
"P5":"Me leva pro banheiro... toda santa vez!",
"P6":"De noite, eu escorrego e caio na cara dele... e a culpa é minha?!",
"P7":"Mas é só eu ficar com um por cento... que aí ele lembra que eu existo!",
"N2":"Marca aquele amigo que maltrata o celular!",
}
SC=[("c1","N1",2.2,0.15),("c2","P1",3.4,0.12),("c3","P2",4.1,0.12),("c4","P3",3.5,0.12),("c5","P4",2.5,0.12),
    ("c6","P5",2.9,0.12),("c7","P6",3.9,0.12),("c8","P7",4.6,0.12),("c9","N2",3.8,0.12)]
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
