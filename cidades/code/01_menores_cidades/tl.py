import json
W=json.load(open('words.json'))
gaps={0:0.10,1:0.15,2:0.12,3:0.12,4:0.12,5:0.15,6:0.75,7:0.25,8:0.15,9:0.0}
t=0.0;L=[]
for n in range(10):
    d=W[str(n)]['dur'];L.append({'n':n,'start':round(t,3),'dur':d,'words':W[str(n)]['words']});t+=d+gaps[n]
TOTAL=round(t+0.9,2)
json.dump({'lines':L,'total':TOTAL},open('tl.json','w'),ensure_ascii=False)
print(TOTAL,[ (l['start'],round(l['dur'],2)) for l in L])
