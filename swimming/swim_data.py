"""Swimming for the radar: writes radar/swim.json.

  people  every Israeli with a real swim in the world top 50 this year: the best event and the chance in it
  swims   every Israeli swim in the top 50, place per year since Paris
  now     at least one medal, and expected medals, over all their events
"""
import datetime, json, math, os
from model import HERE, fit, prob, rd, ranks, sample, test

HEB = json.load(open(os.path.join(HERE, 'names_he.json'), encoding='utf8'))


def nice(n): return ' '.join(w for w in n.split() if not w.isupper()) + ' ' + ' '.join(w.title() for w in n.split() if w.isupper())


def main():
    Q = ranks(); S = sample(Q); c = fit([s[1] for s in S], [s[2] for s in S])
    now = max(y for y, _ in Q)
    if datetime.date.today().month < 9 and now > 2026: now -= 1              # a season is only full in the autumn
    years = [y for y in range(2024, now + 1)]
    E = {}
    for (y, ev), L in Q.items():
        if y in years:
            for n, r in L:
                if r['nat'] == 'ISR':
                    e = E.setdefault((r['pid'], ev), dict(en=nice(r['name']), pid=r['pid'], sex=ev[0], stroke=ev[1], dist=ev[2], ranks={}, dates={}))
                    e['ranks'][str(y)] = n; e['dates'][y] = r['date']
    for e in E.values(): e['he'] = HEB.get(e['en'], e['en'])
    last = {y: max(e['dates'][y] for e in E.values() if y in e['dates']) for y in years}       # the day of the last swim that counts
    for e in E.values(): del e['dates']
    chances = lambda y: [prob(c, math.log(e['ranks'][str(y)])) for e in E.values() if str(y) in e['ranks']]
    def total(y):
        p = chances(y)
        return round(sum(p), 4), round(1 - math.prod(1 - x for x in p), 4)
    people = {}
    for e in E.values():
        if str(now) in e['ranks']:
            m = prob(c, math.log(e['ranks'][str(now)])); x = people.setdefault(e['pid'], dict(en=e['en'], he=e['he'], medal=0))
            if m > x['medal']: x.update(medal=round(m, 4), best={k: e[k] for k in ('stroke', 'dist', 'ranks')})
    cuts = [0, 3, 8, 16, 30, 999]
    groups = [dict(lo=a if b > 99 else a + 1 if a else 0, hi=b, n=len(q), medals=sum(q)) for a, b in zip(cuts, cuts[1:]) for q in [[s[2] for s in S if a < s[3] <= b]]]
    P, br, flat = test(S)
    trend = [dict(d='2024-08-11' if y == 2024 else last[y], exp=total(y)[0], one=total(y)[1], kind='rank', y=y, city='') for y in years]
    out = dict(as_of=str(datetime.date.today()), year=now, years=years, now=dict(exp=trend[-1]['exp'], one=trend[-1]['one']), ps=[round(x, 4) for x in chances(now)], trend=trend, n_now=sum(str(now) in e['ranks'] for e in E.values()),
               people=sorted(people.values(), key=lambda x: -x['medal']), swims=sorted(E.values(), key=lambda e: (e['ranks'].get(str(now), 99), min(e['ranks'].values()))),
               groups=groups, test=dict(n=len(P), brier=round(br, 4), flat=round(flat, 4)))
    json.dump(out, open(os.path.join(HERE, '..', 'radar', 'swim.json'), 'w'), indent=1, ensure_ascii=False)
    print('swim.json', trend, groups, out['test'], *[(p['en'], p['medal'], p['best']) for p in out['people']], sep='\n')
    print([(e['en'], e['sex'], e['stroke'], e['dist'], e['ranks']) for e in out['swims']])


if __name__ == '__main__':
    main()
