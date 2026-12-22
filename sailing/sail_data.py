"""Windsurfing for the radar: writes radar/sail.json.  python3 sailing/sail_data.py
New results are added by hand to sailing/data (the class publishes no open results feed): see README.md."""
import json, math, os
from backtest import test
from model import *

HEB = {'Sharon Kantor': 'שרון קנטור', 'Tamar Steinberg': 'תמר שטיינברג', 'Daniela Peleg': 'דניאלה פלג', 'Shahar Tibi': 'שחר טיבי',
       'Katy Spychakov': 'קטי ספיצ׳קוב', 'Maya Morris': 'מאיה מוריס', 'Tom Reuveny': 'תום ראובני', 'Yoav Omer': 'יואב עומר',
       'Tomer Vardimon': 'תומר ורדימון', 'Yoav Cohen': 'יואב כהן', 'Shahar Reshef': 'שחר רשף'}
# the competitions that move the odds since Paris: year of the results, last day, city. The first one is the Paris Games.
STEPS = [(2024, '2024-08-11', 'og', 'Paris'), (2025, '2025-07-11', 'wch', 'Aarhus'), (2026, '2026-09-12', 'wch', 'Weymouth')]
SHOW = 0.05                                  # sailors under this chance are left out


def main():
    R = load()
    names = sorted({(r[2], r[6]) for r in R if r[5] == 'ISR' and r[0] >= 2023})
    hist = []                                # chance of every Israeli after every step
    for y, d, kind, city in STEPS:
        S = starters(R, 2028 - y)
        c = fit([s[2] for s in S], [s[4] for s in S])
        hist.append({(g, n): prob(c, form(R, key(n), 'ISR', g, y)[0]) for g, n in names})
    last = STEPS[-1][0]
    recent = {(r[2], r[4]) for r in R if r[1] == 'wch' and r[0] >= last - 1}
    active = [(g, n) for g, n in names if (g, key(n)) in recent]
    places = {}
    for f, tag in (('isr_olympics', 'og'), ('isr_worlds', 'wch'), ('isr_europeans', 'ech')):
        for r in rd(f + '.csv'):
            if int(r['year']) >= 2024 and r['position'].strip().isdigit():
                n = ALIAS.get(r['athlete'].strip(), r['athlete'].strip())
                places[n, tag + r['year']] = int(r['position'])
    sailors = []
    for g, n in active:
        p = hist[-1][g, n]
        if p >= SHOW:
            sailors.append(dict(g=g, en=n, he=HEB[n], medal=round(p, 4), hist=[round(h[g, n], 4) for h in hist],
                                res={t: places[n, t] for (m, t) in places if m == n}))
    sailors.sort(key=lambda s: -s['medal'])
    trend = []
    for (y, d, kind, city), h in zip(STEPS, hist):
        w, m = (max(p for (g, n), p in h.items() if g == x) for x in 'WM')
        trend.append(dict(d=d, kind=kind, y=y, city=city, w=round(w, 4), m=round(m, 4), exp=round(w + m, 4), one=round(1 - (1 - w) * (1 - m), 4)))
    # what happened before: Olympic windsurfers by their form the same time before the Games
    S = starters(R, 2028 - last)
    cuts = [0, 5, 8, 12, 20, 999]
    groups = [dict(lo=a, hi=b, n=len(q), medals=sum(q)) for a, b in zip(cuts, cuts[1:]) for q in [[s[4] for s in S if a <= math.exp(s[2]) < b]]]
    P, brier, flat = test(R, 2028 - last)
    hi = [(p, s[4]) for p, s in P if p >= .3]
    t = trend[-1]
    out = dict(as_of=t['d'], last=t, now=dict(exp=t['exp'], one=t['one']), w=t['w'], m=t['m'], sailors=sailors, trend=trend, groups=groups,
               test=dict(starters=len(P), brier=round(brier, 4), flat=round(flat, 4), hi_n=len(hi), hi_medals=sum(y for _, y in hi)))
    json.dump(out, open(os.path.join(HERE, '..', 'radar', 'sail.json'), 'w'), ensure_ascii=False, indent=1)
    print('sailing', out['now'], out['test'], groups, [(s['en'], s['medal'], s['hist'], s['res']) for s in sailors], sep='\n')


main()
