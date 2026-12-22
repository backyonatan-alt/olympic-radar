"""Predict the group all-around medals at every Worlds and Olympics since 2015 from earlier scores. Brier, lower is better."""
import datetime
from model import *


def big(R):
    ev = {}
    for r in R:
        if 'Olympiad' in r['title'] or 'World Championships' in r['title']: ev.setdefault(r['ev'], []).append(r)
    for L in ev.values():
        f = [r for r in L if r['round'] == 'final']
        yield L[0]['d'], 'Olympiad' in L[0]['title'], sorted({r['nat'] for r in L}), [r['nat'] for r in sorted(f, key=lambda r: -r['score'])[:3]]


def run(R, lead=0, half=None, ridge=None, drift=0.0, sims=3000, start='2015-01-01'):
    P = []
    for d, og, F, medal in big(R):
        if str(d) < start: continue
        p = simulate(F, rate(R, d - datetime.timedelta(days=lead), half, ridge), sims, drift, final_n=8 if og else 0)
        P += [(p[c][0], c in medal, 3 / len(F), d, og, c) for c in F]
    return sum((x[0] - x[1]) ** 2 for x in P) / len(P), sum((x[2] - x[1]) ** 2 for x in P) / len(P), P


if __name__ == '__main__':
    R = load()
    for half in (200, 400, 800):
        for ridge in (.3, 1): print(half, ridge, [round(run(R, l, half, ridge, sims=1000)[0], 4) for l in (0, 365, 580)], flush=True)
    for dr in (0, .03, .06, .1): print('drift', dr, [round(run(R, l, drift=dr, sims=1500)[0], 4) for l in (0, 365, 580)], flush=True)
    for lead in (0, 580):
        b, f, P = run(R, lead, drift=0.06 if lead else 0); print('lead', lead, f'{b:.4f} flat {f:.4f}', len(P))
        for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .5), (.5, 1)):
            q = [x for x in P if lo <= x[0] < hi]
            if q: print(f'  {lo}-{hi} n={len(q)} said {sum(x[0] for x in q) / len(q):.0%} happened {sum(x[1] for x in q) / len(q):.0%}')
        print([(str(x[3])[:4], 'OG' if x[4] else 'W', f'{x[0]:.0%}', x[1]) for x in P if x[5] == 'ISR'])
    rat = rate(R, datetime.date.today()); F = field(rat); p = simulate(F, rat, 10000, .06)
    for c in sorted(F, key=lambda c: -p[c][0]): print(c, round(rat[c]['mu'], 3), round(rat[c]['sd'], 3), rat[c]['n'], f'medal {p[c][0]:.0%} final {p[c][1]:.0%} gold {p[c][2]:.0%}')
    print(sorted(((c, round(x['mu'], 3)) for c, x in rat.items()), key=lambda x: -x[1])[:22])
