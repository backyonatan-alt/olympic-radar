"""Leave one Games out: fit on the other Games, predict that one. Brier score, lower is better.  python3 sailing/backtest.py"""
import math, sys
from model import *


def test(R, lead, **kw):
    S = starters(R, lead, **kw); P = []
    for G in GAMES:
        tr = [s for s in S if s[0] != G]
        c = fit([s[2] for s in tr], [s[4] for s in tr])
        P += [(prob(c, s[2]), s) for s in S if s[0] == G]
    flat = sum((3 / sum(1 for q in S if q[:2] == s[:2]) - s[4]) ** 2 for _, s in P) / len(P)
    return P, sum((p - s[4]) ** 2 for p, s in P) / len(P), flat


if __name__ == '__main__':
    R = load()
    for half in (1, 1.5, 2.5, 5):
        for pn in (0.25, 0.5, 1):
            print(half, pn, [round(test(R, l, half=half, pn=pn)[1], 4) for l in (0, 1, 2, 3)], round(test(R, 0)[2], 4))
    for lead in (0, 1, 2, 3):
        P, b, fl = test(R, lead)
        S = [s for _, s in P]
        print('\nlead', lead, 'starters', len(P), 'Brier %.4f flat %.4f' % (b, fl), 'coef', fit([s[2] for s in S], [s[4] for s in S]))
        for lo, hi in ((0, .05), (.05, .15), (.15, .3), (.3, .5), (.5, 1)):
            q = [(p, s[4]) for p, s in P if lo <= p < hi]
            if q: print(f'  {lo:.2f}-{hi:.2f}: n={len(q)} said {sum(x for x, _ in q) / len(q):.0%} happened {sum(y for _, y in q) / len(q):.0%}')
        print('  ISR', [(s[0], s[6], f'{p:.0%}', s[5]) for p, s in P if s[7] == 'ISR'])
        print('  medals by best form group', [(f'place<{t}', len(z), sum(z)) for t in (3, 5, 8, 12) for z in [[s[4] for s in S if math.exp(s[2]) < t]]])
