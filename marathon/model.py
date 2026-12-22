"""Men's marathon form and Olympic medal odds, from places at the World Championships and the Olympics.

The method of sailing/model.py: form = average of log(place) over four years, newer races counting more, pulled toward an
"unknown" place when there are few. The odds are a logistic curve fitted on everyone who finished an Olympic marathon since 2012.
"""
import csv, importlib.util, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('sail_model', os.path.join(HERE, '..', 'sailing', 'model.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
key, same, fit, prob = _m.key, _m.same, _m.fit, _m.prob
GAMES = [2012, 2016, 2021, 2024]
HALF, PRIOR_N, PRIOR = 3.0, 0.5, math.log(30)
ALIAS = {'Marhu Teferi': 'Maru Teferi'}


def load():
    R = []
    for r in csv.DictReader(open(os.path.join(HERE, 'results.csv'), encoding='utf8')):
        n = ALIAS.get(r['name'], r['name']); R.append((int(r['year']), r['kind'], int(r['place']), key(n), n, r['isr'] == '1'))
    return R


def form(R, k, last, half=None, prior=None, window=4):
    half, prior = half or HALF, PRIOR if prior is None else prior
    sw, s, n = PRIOR_N, PRIOR_N * prior, 0
    for y, _, p, kk, _, _ in R:
        if last - window < y <= last and (kk == k or same(kk, k) and kk[0][0] == k[0][0]):
            w = 0.5 ** ((last - y) / half); sw += w; s += w * math.log(p); n += 1
    return s / sw, n


def starters(R, lead, games=GAMES, **kw):
    return [(G, *form([r for r in R if r[0] < G], k, G - lead, **kw), int(p <= 3), p, n) for G in games for y, kind, p, k, n, _ in R if kind == 'og' and y == G]


def test(R, lead, **kw):
    """Each Games predicted by a curve fitted on the other three."""
    S = starters(R, lead, **kw); P = []
    for G in GAMES:
        tr = [s for s in S if s[0] != G]; c = fit([s[1] for s in tr], [s[3] for s in tr])
        P += [(prob(c, s[1]), s) for s in S if s[0] == G]
    n = {G: sum(s[0] == G for s in S) for G in GAMES}
    return P, sum((p - s[3]) ** 2 for p, s in P) / len(P), sum((3 / n[s[0]] - s[3]) ** 2 for _, s in P) / len(P)


if __name__ == '__main__':
    R = load()
    for lead in (1, 2, 3):
        for half in (1.5, 3):
            for pr in (20, 40):
                P, b, f = test(R, lead, half=half, prior=math.log(pr)); S = starters(R, lead, half=half, prior=math.log(pr)); c = fit([s[1] for s in S], [s[3] for s in S])
                print(lead, half, pr, f'{b:.4f} flat {f:.4f}', {n: f'{prob(c, form(R, key(n), 2028 - lead if lead > 2 else 2025, half=half, prior=math.log(pr))[0]):.0%}' for n in ('Maru Teferi', 'Haimro Alame', 'Gashau Ayale')}, f'nobody {prob(c, math.log(pr)):.0%}')
    S = starters(R, 3); 
    for a, b in ((0, 6), (6, 12), (12, 20), (20, 29), (29, 31), (31, 99)):
        q = [s for s in S if a <= math.exp(s[1]) < b]; print(a, b, len(q), sum(s[3] for s in q), [s[5] for s in q if s[3]])
