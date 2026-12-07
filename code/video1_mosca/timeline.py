import json
WORDS=json.load(open('/home/claude/work/v2/words.json'))
DUR={"L1":2.32,"L2":3.52,"L3":3.28,"L4":5.04,"L5":4.32,"L6":2.96,"L7":2.8,"F1":1.44,"L8":3.36,"F2":2.08,"L9":6.56,"F3":1.6}
TXT={
"L1":"Uma mosca decidiu te seguir o dia inteiro.",
"L2":"Seis da manhã. Ela já tá no teu café. Você ignora.",
"L3":"Ônibus lotado. Ela tá no teu ombro. Você ignora.",
"L4":"Reunião importante. Ela pousa na tua testa. Você respira fundo... e ignora.",
"L5":"Onze da noite. Ela pousa no teu travesseiro. Aí... não deu.",
"L6":"Silêncio. Aí você ouve... o zumbido.",
"L7":"Cinquenta moscas. Todas de colete.",
"L8":"Elas te pegam pelo pijama... e te levam voando pela cidade.",
"L9":"Elas te deixam na porta do trabalho. Sete e cinquenta e oito. Pela primeira vez na vida... você chegou cedo.",
}
# (name, voice key, length, voice offset)
SC=[("s1","L1",2.62,0.12),("s2","L2",3.82,0.12),("s3","L3",3.58,0.12),("s4","L4",5.34,0.12),
    ("s5","L5",5.40,0.12),("s6","L6",3.26,0.30),("s7","L7",3.10,0.12),("s8","F1",1.74,0.12),
    ("s9","L8",3.66,0.12),("s10","F2",2.38,0.12),("s11","L9",6.86,0.12),("s12","F3",2.80,0.12)]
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
            ws=TXT[v].split(); tm=WORDS[v]
            assert len(ws)==len(tm),(v,len(ws),len(tm))
            return [(w,tm[i][0]+o,tm[i][1]+o) for i,w in enumerate(ws)]
    return []
if __name__=="__main__":
    print(TOTAL,START)
