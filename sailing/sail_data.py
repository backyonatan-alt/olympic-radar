"""Windsurfing for the radar: writes radar/sail.json.  python3 sailing/sail_data.py
sailing/fetch.py brings the new Worlds and Europeans."""
import json, math, os
from backtest import test
from model import *

HEB = {'Sharon Kantor': 'שרון קנטור', 'Tamar Steinberg': 'תמר שטיינברג', 'Daniela Peleg': 'דניאלה פלג', 'Shahar Tibi': 'שחר טיבי',
       'Katy Spychakov': 'קטי ספיצ׳קוב', 'Maya Morris': 'מאיה מוריס', 'Tom Reuveny': 'תום ראובני', 'Yoav Omer': 'יואב עומר',
       'Tomer Vardimon': 'תומר ורדימון', 'Yoav Cohen': 'יואב כהן', 'Shahar Reshef': 'שחר רשף'}
# the competitions that move the odds: the Paris Games and every Worlds since. year of the results, last day, kind, city
STEPS = [(2024, '2024-08-11', 'og', 'Paris')] + sorted({(y, d, k, '') for y, d, k, g, *_ in feed() if k == 'wch' and y > 2024})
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
    for y, d, kind, g, p, nat, n in feed():
        if nat == 'ISR': places[n, kind + str(y)] = p
    sailors = []
    for g, n in active:
        p = hist[-1][g, n]
        if p >= SHOW:
            sailors.append(dict(g=g, en=n, he=HEB.get(n, n), medal=round(p, 4), hist=[round(h[g, n], 4) for h in hist],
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
    cols = sorted({k for s in sailors for k in s['res'] if k != 'og2024'}, key=lambda k: (k[-4:], k[:3]))[-4:]
    out = dict(cols=['og2024'] + cols, as_of=t['d'], last=t, now=dict(exp=t['exp'], one=t['one']), w=t['w'], m=t['m'], sailors=sailors, trend=trend, groups=groups,
               test=dict(starters=len(P), brier=round(brier, 4), flat=round(flat, 4), hi_n=len(hi), hi_medals=sum(y for _, y in hi)))
    json.dump(out, open(os.path.join(HERE, '..', 'radar', 'sail.json'), 'w'), ensure_ascii=False, indent=1)
    print('sailing', out['now'], out['test'], groups, [(s['en'], s['medal'], s['hist'], s['res']) for s in sailors], sep='\n')


main()
