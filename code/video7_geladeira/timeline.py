import json
WORDS=json.load(open('/home/claude/work/v7/words.json'))
TXT={
"N1":"Você é a geladeira às três da manhã!",
"G1":"Quem é? São três da manhã!",
"P1":"Só vim ver se tem alguma coisa nova!",
"G2":"Nada mudou! Faz dez minutos!",
"P2":"E se apareceu uma pizza?",
"G3a":"Eu sou geladeira, não sou mágica!",
"G3b":"Tem ovo, ketchup e uma cenoura triste!",
"P3":"Tá bom! Só mais uma olhadinha e eu vou dormir!",
"G4":"Para! Eu só quero ficar fria em paz!",
"N2":"Marca quem abre a geladeira dez vezes por noite!",
}
SC=[("c1","N1",3.2,0.25),("c2","G1",3.0,0.5),("c3","P1",2.9,0.3),("c4","G2",3.0,0.4),("c5","P2",2.6,0.4),
    ("c6","G3a",2.6,0.25),("c7","G3b",3.0,0.25),("c8","P3",3.0,0.3),("c9","G4",3.0,0.35),("c10","N2",4.2,0.25)]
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
