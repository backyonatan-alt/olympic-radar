import json
L=lambda f:json.load(open(f+'.json')); J,F,G,S,W,M,H,Q=map(L,('judo','floor','group','solo','sailing','marathon','highjump','swimming')); out={}
def run(loo=''):
    o={}
    for g,won in (('2016',2),('2021',3),('2024',7)):
        s=dict(judo=[x[1] for x in J[g]['judo']]+[J[g].get('team') or 0],floor=[x[1] for x in F[g]['floor']],windsurf=[x[1][0][1] for x in W[g]['sailing'+loo]],rhythmic=[G[g]['group']]+[x[1] for x in S[g]['solo']],marathon=[x[1] for x in M[g]['marathon'+loo]],highjump=[x[1] for x in H[g]['highjump'+loo]],swimming=[x[3] for x in Q[g]['swimming'+loo]])
        c=[1.]
        for p in sum(s.values(),[]): c=[a*(1-p)+b*p for a,b in zip(c+[0],[0]+c)]
        cum=lambda k:sum(c[:k+1]); lo=next(k for k in range(20) if cum(k)>=.1); hi=next(k for k in range(20) if cum(k)>=.9)
        o[g]=dict(exp=round(sum(sum(v) for v in s.values()),2),won=won,by={k:round(sum(v),2) for k,v in s.items()},r80=(lo,hi),p_ge=round(1-cum(won-1),3))
    return o
for l in('','_loo'):
    o=run(l); print(l or 'strict'); [print(' ',k,v) for k,v in o.items()]
json.dump(run(),open('total.json','w'))
