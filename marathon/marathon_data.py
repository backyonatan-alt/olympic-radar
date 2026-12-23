"""Men's marathon for the radar: writes radar/marathon.json.
marathon/fetch.py adds each new Worlds to results.csv and races.csv."""
import csv, datetime, json, math, os
from model import HERE, fit, form, key, load, prob, same, starters, test

STEPS = [(int(r['year']), r['date'], r['kind'], r['city']) for r in csv.DictReader(open(os.path.join(HERE, 'races.csv'), encoding='utf8'))]
HEB = json.load(open(os.path.join(HERE, 'names_he.json'), encoding='utf8'))


# Finishers and starters of the last four Olympic marathons (from their Wikipedia pages). The curve is fitted on people who finished, and about
# one in six does not, so everyone's chance is multiplied by this. Before 23 Dec 2026 it was not, and the odds read a fifth too high.
FINISH = (85 + 140 + 76 + 71) / (105 + 155 + 106 + 81)


def main():
    R = load(); last = STEPS[-1][0]
    names = sorted({r[4] for r in R if r[5] and r[0] >= last - 1})
    hist = []
    for y, *_ in STEPS:
        S = starters(R, 2028 - y); c = fit([s[1] for s in S], [s[3] for s in S])
        hist.append({n: FINISH * prob(c, form(R, key(n), y)[0]) for n in names})
    top = sorted(names, key=lambda n: -hist[-1][n])[:3]                       # three places per country
    was = [sorted(h.values(), reverse=True)[:3] for h in hist]
    res = lambda n: {('og' if r[1] == 'og' else 'wch') + str(r[0]): r[2] for r in R if r[5] and r[0] >= 2021 and r[4] == n}
    P, b, f = test(R, 2028 - last)
    S = [s for s in starters(R, 2028 - last) if s[2]]; un = [s for s in starters(R, 2028 - last) if not s[2]]
    cuts = [0, 12, 20, 999]
    groups = [dict(lo=a, hi=z, n=len(q), medals=sum(q)) for a, z in zip(cuts, cuts[1:]) for q in [[s[3] for s in S if a <= math.exp(s[1]) < z]]] + [dict(n=len(un), medals=sum(s[3] for s in un))]
    trend = [dict(d=d, kind=k, y=y, city=city, exp=round(sum(w), 4), one=round(1 - math.prod(1 - x for x in w), 4)) for (y, d, k, city), w in zip(STEPS, was)]
    big = sorted({('og' if r[1] == 'og' else 'wch') + str(r[0]) for r in R if r[0] >= 2021}, key=lambda k: k[-4:])[-5:]
    out = dict(cols=big, as_of=STEPS[-1][1], last=trend[-1], now=dict(exp=trend[-1]['exp'], one=trend[-1]['one']), trend=trend, groups=groups,
               people=[dict(en=n, he=HEB.get(n, n), medal=round(hist[-1][n], 4), hist=[round(h[n], 4) for h in hist], res=res(n)) for n in top],
               test=dict(n=len(P), brier=round(b, 4), flat=round(f, 4)), n_races=len({r[:2] for r in R}), n=len(R))
    json.dump(out, open(os.path.join(HERE, '..', 'radar', 'marathon.json'), 'w'), indent=1, ensure_ascii=False)
    print('marathon.json', out['now'], [(p['en'], p['medal'], p['hist'], p['res']) for p in out['people']], groups, out['test'])


if __name__ == '__main__':
    main()
