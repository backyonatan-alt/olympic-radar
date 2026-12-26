import sys,json,math; sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../../judo')); sys.argv=['x']
import numpy as np
from datetime import date,timedelta
from multiprocessing import Pool
import age as A, attend, team
from agetest import fit
from elo import Ratings,load,d
from backtest import WEIGHTS,entrants,events,placings
H=579; rows=load(); EV,P=events(),placings(); OG=[('2016','1339'),('2021','2035'),('2024','2653')]; dt={i:d(EV[i]['date']) for i in EV}
EVS=sorted((dt[i],i) for i,e in EV.items() if e['tier'] in('OG','WC') and dt[i]>=date(2014,1,1)); ENT={i:entrants(rows,i) for _,i in EVS}; EVS=[x for x in EVS if len(ENT[x[1]])>=14]
R=Ratings(); snaps={}; last=None; fz={}; todo=sorted((t-timedelta(days=H),i) for t,i in EVS)
import copy
for r in rows:
    while todo and todo[0][0]<=r['d']:
        on,i=todo.pop(0); by={w:[] for w in WEIGHTS}
        for (p,w) in R.r:
            m=R.months_idle((p,w),on)
            if m<=18: by[w].append((R.get(p,w,on),p,m,R.nat[p]))
        fz[i]=by
        if i in('2035','2653'): fz['R'+i]=copy.deepcopy(R)
    k=r['d'].year*12+r['d'].month
    if k!=last: snaps[k]=dict(R.r),dict(R.n); last=k
    R.fight(r)
cut=lambda v:min(max(v,A.YOUNG),A.OLD)-A.PIVOT
def slope(before):
    pts=[]
    for days in(31,120,240,365,579,800):
        X=[]
        for r in rows:
            if r['d']>=before: break
            s=r['d']-timedelta(days=days); k=s.year*12+s.month
            if k not in snaps: continue
            a,b=(r['winner_id'],r['weight']),(r['loser_id'],r['weight']); q,n=snaps[k]
            if min(n.get(a,0),n.get(b,0))<8: continue
            x,y=A.age(a[0],s),A.age(b[0],s)
            if x is not None and y is not None: X.append(((q[a]-q[b])/400*math.log(10),cut(x)-cut(y)))
        if len(X)>=1000: pts.append((days/365.25,-fit(np.array(X))))
    m,c=np.polyfit(*zip(*pts),1); return float(c),float(m)
def proj(act,on,games,sl): return sorted(((r-(sl[0]+sl[1]*(games-on).days/365.25)*(cut(A.age(p,on)) if p in A.BORN else 0),p,m,n) for r,p,m,n in act),reverse=True)
def attfit(before,sl):
    X,y=[],[]
    for t,i in EVS:
        if t>=before: continue
        for w,act in fz[i].items():
            seen,gone=set(),set()
            for k,(r,p,idle,nat) in enumerate(proj(act,t-timedelta(days=H),t,sl)[:attend.DEEP]):
                if nat in gone: continue
                X.append(attend.feats(k,idle,nat in seen)); y.append(p in ENT[i][w]); seen.add(nat)
                if y[-1]: gone.add(nat)
    X,y=np.array(X),np.array(y,float); th=np.zeros(4)
    for _ in range(25): q=1/(1+np.exp(-X@th)); pr=.5*np.array([0,1,1,1]); th+=np.linalg.solve((X*(q*(1-q))[:,None]).T@X+np.diag(pr),X.T@(y-q)-pr*th)
    return tuple(float(v) for v in th),len(y)
def job(z):
    g,i,w,sl,th=z; t=dt[i]; on=t-timedelta(days=H); act=proj(fz[i][w],on,t,sl); attend.FIT={H:th}
    c=attend.candidates([(r,p) for r,p,_,_ in act],{a[1]:a[3] for a in act},{a[1]:a[2] for a in act}.get,H); s=A.play(c,20000,on,t,size=len(ENT[i][w]))
    il=[(R.name[x[0]],round(s[x[0]][3],4)) for x in c if x[3]=='ISR']; return g,w,sum(v for _,v in il),sorted(il,key=lambda x:-x[1])[:3],[(R.name[p],P[i].get((p,w))) for p in ENT[i][w] if R.nat[p]=='ISR' and P[i].get((p,w),99)<=3]
if __name__=='__main__':
    J=[]
    for g,i in OG:
        b=dt[i]-timedelta(days=H); sl=slope(b); th,n=attfit(b,sl); print(g,'freeze',b,'age',[round(x,1) for x in sl],'attend',[round(x,2) for x in th],n,flush=True); J+=[(g,i,w,sl,th) for w in WEIGHTS]
    with Pool(4) as p: Z=p.map(job,J,1)
    out={g:dict(judo=[]) for g,_ in OG}
    for g,w,v,il,won in Z: out[g]['judo'].append((w,round(v,4),il,won))
    for g,i in OG[1:]:
        on=dt[i]-timedelta(days=H); b=team.teams(fz['R'+i],on,games=dt[i]); F=team.field(b)
        if 'ISR' not in F: F=F[:-1]+['ISR']
        out[g]['team']=team.simulate(F,b,20000,team.spread(on,dt[i]))['ISR'][1]
    json.dump(out,open('judo.json','w'))
    for g in out: print(g,'judo',round(sum(x[1] for x in out[g]['judo']),2),'team',out[g].get('team'),[(x[0],x[2][0],x[3]) for x in out[g]['judo'] if x[2]])
