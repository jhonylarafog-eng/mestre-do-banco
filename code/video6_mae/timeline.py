import json
WORDS=json.load(open('/home/claude/work/v6/words.json'))
TXT={
"N1":"Mãe brasileira tem superpoder, viu!",
"F1":"Mãe! Cadê meu carregador? Procurei na casa inteira!",
"M1":"Se eu for aí e eu achar, você vai ver!",
"F2":"Pode vir! Não tá aqui não!",
"N2":"Nem olhou! Achou em três segundos!",
"M2":"Tava na sua cara! Você não procura, você só olha!",
"F3":"Mas eu juro que não tava aí!",
"N3":"Agora me diz: ela acha, ou ela coloca lá?",
"N4":"Marca aquele que nunca acha nada!",
}
SC=[("c1","N1",3.0,0.2),("c2","F1",3.8,0.15),("c3","M1",3.5,0.15),("c4","F2",2.4,0.15),("c5","N2",3.4,0.65),
    ("c6","M2",4.2,0.15),("c7","F3",2.4,0.15),("c8","N3",4.1,0.35),("c9","N4",3.4,0.15)]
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
