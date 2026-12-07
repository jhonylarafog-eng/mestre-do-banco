import json
WORDS=json.load(open('/home/claude/work/v5/words.json'))
TXT={
"N1":"E se o seu cachorro pudesse falar?",
"D1":"Você saiu pra trabalhar? Eu achei que nunca mais ia te ver!",
"D2":"Aí eu comi o seu chinelo. Foi sem querer! Tava com saudade!",
"D3":"A porta abriu! Você voltou! Melhor dia da minha vida!",
"D4":"Você foi no banheiro e eu chorei na porta! Dois minutos!",
"D5":"E quando você pergunta quem é o bonzinho? Sou eu! Sou eu!",
"D6":"Você tem amigos, trabalho, um monte de coisa.",
"D7":"Eu só tenho você. E pra mim, isso já é tudo.",
"N2":"Corre! Marca quem precisa abraçar o cachorro hoje!",
}
SC=[("c1","N1",2.2,0.15),("c2","D1",3.9,0.12),("c3","D2",4.4,0.12),("c4","D3",4.4,0.12),("c5","D4",3.7,0.12),
    ("c6","D5",4.2,0.12),("c7","D6",3.5,0.25),("c8","D7",4.6,0.35),("c9","N2",4.2,0.12)]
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
