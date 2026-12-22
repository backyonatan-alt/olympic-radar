"""Olympic swimming medal odds from the world ranking two years before the Games.

Rank = place in the season's best times (50 m pool), counting two swimmers per country as the Olympics do. The odds are a
logistic curve on log(rank), fitted on everyone who was in the world's top 50 two years before London, Rio, Tokyo and Paris.
"""
import collections, csv, importlib.util, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('sail_model', os.path.join(HERE, '..', 'sailing', 'model.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
fit, prob = _m.fit, _m.prob
BEFORE = {2012: 2010, 2016: 2014, 2021: 2019, 2024: 2022}
MAXR = 50


def rd(f): return list(csv.DictReader(open(os.path.join(HERE, f), encoding='utf8')))


NEUTRAL = {'NAA': 'BLR', 'NAB': 'RUS'}       # neutral athletes still take one of their country's two places


def ranks():
    """(year, event) -> [(rank with two per country, row)]."""
    by, R = collections.OrderedDict(), rd('rankings.csv')
    for r in R: r['nat'] = NEUTRAL.get(r['nat'], r['nat'])
    real = {r['pid']: r['nat'] for r in R if r['nat'] not in ('CLB', '')}
    for r in R: r['nat'] = real.get(r['pid'], r['nat']); by.setdefault((int(r['year']), (r['sex'], r['stroke'], int(r['dist']))), []).append(r)
    out = {}
    for k, L in by.items():
        c = collections.Counter(); out[k] = []; n = 0
        for r in sorted(L, key=lambda r: int(r['rank'])):
            c[r['nat']] += 1
            if c[r['nat']] > 2: continue
            n += 1
            if n <= MAXR: out[k].append((n, r))
    return out


def sample(Q):
    med = {(int(r['games']), r['event'], r['pid']) for r in rd('olympics.csv') if r['rank'] and int(r['rank']) <= 3}
    held = {(g, e) for g, e, _ in med}
    out = []
    for G, y in BEFORE.items():
        for (yy, (s, st, d)), L in Q.items():
            name = f"{'Women' if s == 'F' else 'Men'}'s {d}m {st.title()}"
            if yy == y and (G, name) in held: out += [(G, math.log(n), int((G, name, r['pid']) in med), n) for n, r in L]
    return out


def test(S):
    P = []
    for G in BEFORE:
        tr = [s for s in S if s[0] != G]; c = fit([s[1] for s in tr], [s[2] for s in tr])
        P += [(prob(c, s[1]), s[2]) for s in S if s[0] == G]
    m = sum(y for _, y in P) / len(P)
    return P, sum((p - y) ** 2 for p, y in P) / len(P), sum((m - y) ** 2 for _, y in P) / len(P)
