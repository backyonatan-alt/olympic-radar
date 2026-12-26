import sys,json,math; B=__import__('os').path.abspath(__file__+'/../../..')+'/'; w=sys.argv[1]; sys.path.insert(0,B+w)
import model as M
G=(2016,2021,2024); out={str(g):{} for g in G}
for loo in(0,1):
  for g in G:
    past=[x for x in (2012,2016,2021,2024) if (x!=g if loo else x<g)]; k=w+('_loo' if loo else '')
    if w=='swimming':
        Q=M.ranks(); S=[s for s in M.sample(Q) if s[0] in past]; c=M.fit([s[1] for s in S],[s[2] for s in S]); held={r['event'] for r in M.rd('olympics.csv') if int(r['games'])==g}
        L=[(r['name'],f"{'Women' if s=='F' else 'Men'}'s {d}m {st.title()}",n,round(M.prob(c,math.log(n)),4)) for (y,(s,st,d)),q in Q.items() if y==M.BEFORE[g] for n,r in q if r['nat']=='ISR']; out[str(g)][k]=[x for x in L if x[1] in held]
        continue
    R=M.load()
    if w=='sailing':
        S=[s for s in M.starters(R,2,past)]; c=M.fit([s[2] for s in S],[s[4] for s in S])
        for x in 'WM':
            n={r[6] for r in R if r[5]=='ISR' and r[1]=='wch' and r[2]==x and g-3<=r[0]<=g-2}; out[str(g)].setdefault(k,[]).append((x,sorted(((q,round(M.prob(c,M.form(R,M.key(q),'ISR',x,g-2)[0]),4)) for q in n),key=lambda z:-z[1])[:3]))
    else:
        S=[s for s in M.starters(R,2) if s[0] in past]; c=M.fit([s[1] for s in S],[s[3] for s in S]); f=(85+140+76+71)/447 if w=='marathon' else 1
        n={r[4] for r in R if (r[5] if w=='marathon' else r[5] in('Israel','ISR')) and g-3<=r[0]<=g-2}; out[str(g)][k]=sorted(((q,round(f*M.prob(c,M.form(R,M.key(q),g-2)[0]),4)) for q in n),key=lambda z:-z[1])[:3]
json.dump(out,open(w+'.json','w'),ensure_ascii=False); print(json.dumps(out,ensure_ascii=False))
