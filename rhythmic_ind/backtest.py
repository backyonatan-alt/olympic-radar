"""Predict the individual all-around medals at every Worlds and Olympics since 2015 from earlier scores."""
import datetime, sys
from model import *


def big(R):
    ev = {}
    for r in R:
        if 'Olympiad' in r['title'] or 'Olympic Games' in r['title'] or 'World Championships' in r['title']: ev.setdefault(r['ev'], []).append(r)
    for L in ev.values():
        f = sorted((r for r in L if r['round'] == 'final'), key=lambda r: -r['score'])
        if len(f) < 8: continue
        yield L[0]['d'], 'Olymp' in L[0]['title'], sorted({r['nat'] for r in L}), [r['nat'] for r in f[:3]]


def run(R, lead=0, half=None, ridge=None, drift=0.0, sims=1500, start='2015-01-01', og=None):
    P = []
    for d, o, F, medal in big(R):
        if str(d) < start or og and not o: continue
        p = simulate(F, rate(R, d - datetime.timedelta(days=lead), half, ridge), sims, drift, final_n=10 if o else 18)
        P += [(p[c][0], c in medal, 3 / len(F), d, o, c) for c in F]
    return sum((x[0] - x[1]) ** 2 for x in P) / len(P), sum((x[2] - x[1]) ** 2 for x in P) / len(P), P


if __name__ == '__main__':
    R = load(); nm = {r['nat']: r['name'] + ' ' + r['ctry'] for r in R}
    print([(str(d), o, len(F), [nm[m] for m in M]) for d, o, F, M in big(R)])
    for lead, dr in ((0, 0), (580, DRIFT)):
        b, f, P = run(R, lead, drift=dr); print('lead', lead, f'{b:.4f} flat {f:.4f}', len(P))
        for lo, hi in ((0, .01), (.01, .05), (.05, .15), (.15, .3), (.3, .5), (.5, 1.01)):
            q = [x for x in P if lo <= x[0] < hi]
            if q: print(f'  {lo}-{hi} n={len(q)} said {sum(x[0] for x in q) / len(q):.1%} happened {sum(x[1] for x in q) / len(q):.1%}')
    day = datetime.date.today(); rat = rate(R, day); F = field(R, rat, day)
    for dr in (DRIFT,):
        p = simulate(F, rat, 8000, dr, final_n=10); print(dr)
        for g in sorted(F, key=lambda g: -p[g][0])[:14] + ['80187', '93312']: print('  ', nm[g], round(rat[g]['mu'], 3), round(rat[g]['sd'], 3), rat[g]['n'], [f'{x:.1%}' for x in p.get(g, (0, 0, 0))])
