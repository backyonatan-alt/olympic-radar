"""Men's high jump: form from places at the World Championships and the Olympics, and Olympic medal odds.

The method of marathon/model.py. Form = average of log(place) over four years, newer meetings counting more, pulled toward an "unknown"
place when there are few. Someone who went out in qualifying gets his place in the whole qualifying list. The odds are a logistic curve
fitted on everyone who jumped at an Olympics since 2012.
"""
import csv, importlib.util, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('sail_model', os.path.join(HERE, '..', 'sailing', 'model.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
key, same, fit, prob = _m.key, _m.same, _m.fit, _m.prob
GAMES = [2012, 2016, 2021, 2024]
HALF, PRIOR_N, PRIOR = 3.0, 0.5, math.log(15)


def load(): return [(int(r['year']), r['kind'], int(r['place']), key(r['name']), r['name'], r['nation'], r['height']) for r in csv.DictReader(open(os.path.join(HERE, 'results.csv'), encoding='utf8'))]


def form(R, k, last, window=4, half=None, prior=None):
    half, prior = half or HALF, PRIOR if prior is None else prior
    sw, s, n = PRIOR_N, PRIOR_N * prior, 0
    for y, _, p, kk, *_ in R:
        if last - window < y <= last and (kk == k or same(kk, k) and kk[0][0] == k[0][0]): w = 0.5 ** ((last - y) / half); sw += w; s += w * math.log(p); n += 1
    return s / sw, n


def starters(R, lead, **kw): return [(G, *form([r for r in R if r[0] < G], k, G - lead, **kw), int(p <= 3), p, n) for G in GAMES for y, kind, p, k, n, *_ in R if kind == 'og' and y == G]


def curve(S): return fit([s[1] for s in S], [s[3] for s in S])


def test(R, lead, **kw):
    """Each Games predicted by a curve fitted on the other three."""
    S = starters(R, lead, **kw); P = []
    for G in GAMES:
        c = curve([s for s in S if s[0] != G]); P += [(prob(c, s[1]), s) for s in S if s[0] == G]
    n = {G: sum(s[0] == G for s in S) for G in GAMES}
    return P, sum((p - s[3]) ** 2 for p, s in P) / len(P), sum((3 / n[s[0]] - s[3]) ** 2 for _, s in P) / len(P)


if __name__ == '__main__':
    R = load(); me = key('Yonathan Kapitolnik')
    for lead in (1, 2, 3):
        for half in (1.5, 3):
            for pr in (15, 25):
                P, b, f = test(R, lead, half=half, prior=math.log(pr)); c = curve(starters(R, lead, half=half, prior=math.log(pr))); q = [(p, s[3]) for p, s in P if p >= .05]
                print(lead, half, pr, f'{b:.4f} flat {f:.4f}', 'form', round(math.exp(form(R, me, 2025, half=half, prior=math.log(pr))[0]), 1), f'{prob(c, form(R, me, 2025, half=half, prior=math.log(pr))[0]):.1%}', f'>=5%: {len(q)} said {sum(x for x, _ in q):.1f} got {sum(y for _, y in q)}')
    S = starters(R, 3)
    for a, b in ((0, 8), (8, 14.9), (14.9, 15.1), (15.1, 99)): q = [s for s in S if a <= math.exp(s[1]) < b]; print(a, b, len(q), sum(s[3] for s in q), [s[5] for s in q if s[3]])
