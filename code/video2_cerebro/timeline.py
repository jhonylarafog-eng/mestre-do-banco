import json
WORDS=json.load(open('/home/claude/work/v3/words.json'))
TXT={
"N1":"Três da manhã. Você finalmente vai dormir.",
"B1":"Ei! Tá dormindo? Lembra de 2014, quando você chamou a professora de mãe?",
"B2":"E o boleto que vence amanhã?",
"B3":"E se o sol apagar? Hein? E se apagar?",
"B4":"A Marina ficou chateada com aquele áudio de 4 minutos?",
"N2":"Seis da manhã. O despertador toca.",
"B5":"Bom dia! Vamos pro dia sem dormir?",
}
SC=[("c1","N1",3.6,0.12),("c2","B1",5.2,0.12),("c3","B2",1.6,0.12),("c4","B3",3.3,0.12),
    ("c5","B4",3.4,0.12),("c6","N2",6.2,0.12),("c7","B5",4.0,0.12)]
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
def talking(name,lt):
    for w,a,b in caption_words(name):
        if a-0.03<=lt<=b+0.05: return True
    return False
