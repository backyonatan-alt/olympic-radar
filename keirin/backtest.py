"""Predict every championship from the races before it. Brier score on "won a medal", lower is better."""
import datetime, sys
from model import *


def finals(R):
    ev = {}
    for r in R: ev.setdefault((r['ev'], r['city']), []).append(r)
    for k, L in ev.items():
        f = [r for r in L if r['round'] == 'final']
        if len(f) == 1 and len(f[0]['ok']) >= 3 and len(L) >= 10:
            F = sorted({x for r in L for x in r['ok'] + r['bad']})
            yield k, min(r['d'] for r in L), F, [x[0] for x in f[0]['ok'][:3]]


def run(R, lead=0, half=400, ridge=0.6, drift=0.0, sims=3000, start='2025-02-01', pick=None):
    P = []
    for k, d, F, medal in finals(R):
        if str(d) < start or (pick and not any(p in ' '.join(k[0]) for p in pick)): continue
        rat = rate(R, d - datetime.timedelta(days=lead), half, ridge)
        p = simulate(F, rat, sims, drift)
        P += [(p[a][0], a in medal, 3 / len(F), k, a) for a, _ in F]
    b = sum((x[0] - x[1]) ** 2 for x in P) / len(P); f = sum((x[2] - x[1]) ** 2 for x in P) / len(P)
    return b, f, P


if __name__ == '__main__':
    R = load()
    W = ['World', 'European', 'Nations Cup', 'World Cup']
    for half in (250, 400, 800):
        for ridge in (0.3, 0.6, 1.2):
            print('day before', half, ridge, '%.4f flat %.4f' % run(R, 0, half, ridge, pick=W, sims=1500)[:2], flush=True)
    for lead in (365, 580):
        for drift in (0, .5, 1):
            print('lead', lead, 'drift', drift, '%.4f flat %.4f' % run(R, lead, drift=drift, start='2026-01-01' if lead < 500 else '2026-03-20', pick=W, sims=1500)[:2], flush=True)
    b, f, P = run(R, 0, pick=W)
    for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .45), (.45, 1)):
        q = [x for x in P if lo <= x[0] < hi]
        if q: print(f'{lo}-{hi} n={len(q)} said {sum(x[0] for x in q) / len(q):.0%} happened {sum(x[1] for x in q) / len(q):.0%}')
    print([(x[3][0][-1], x[3][1], f'{x[0]:.0%}', x[1]) for x in P if 'Yakovlev' in x[4]])
    day = datetime.date.today(); rat = rate(R, day); F = field(R, rat, day); p = simulate(F, rat, 10000)
    for a, n in sorted(F, key=lambda x: -p[x[0]][0])[:16]: print(f'{a:32}{n} {rat[a][0]:.2f} races {rat[a][1]} medal {p[a][0]:.0%} final {p[a][1]:.0%} gold {p[a][2]:.0%}')
