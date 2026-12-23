"""Men's beach volleyball: a rating per player from every international match since 2009, and Olympic medal odds.

Elo per player. A pair is worth the average of its two players, and both move by the same amount after a match, so a new
pair is not a blank page. Medal odds come from playing the Olympic tournament many times: 24 pairs, at most two per
country, six pools of four, then a knockout from the last 16.
"""
import collections, csv, datetime, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
D = datetime.date.fromisoformat
K, K_NEW, START, SCALE, DRIFT = 40, 80, 1500, 400, 100     # K_NEW fades to K over a player's first 30 matches
YOUTH = {'20', '21', '22', '23', '24'}


def load():
    R = []
    for r in csv.DictReader(open(os.path.join(HERE, 'matches.csv'), encoding='utf8')):
        try: d = D(r['date'][:10])
        except ValueError: continue
        if int(r['res'] or 0) not in (0,) : continue           # walkovers and injuries say nothing about strength
        R.append((d, (r['a1'], r['a2']), (r['b1'], r['b2']), int(r['sa'] > r['sb']) if len(r['sa']) == len(r['sb']) else int(int(r['sa']) > int(r['sb'])), r))
    return R


def run(R, k=K, k_new=K_NEW, until=None, keep=None):
    """Ratings after every match before `until`. keep: dates at which to store a copy."""
    E, n, last, B, snaps = collections.defaultdict(lambda: START), collections.Counter(), {}, [0.0, 0], {}
    keep = sorted(keep or [])
    for d, a, b, w, r in R:
        while keep and d >= keep[0]: snaps[keep.pop(0)] = E.copy()
        if until and d >= until: break
        ra, rb = (E[a[0]] + E[a[1]]) / 2, (E[b[0]] + E[b[1]]) / 2; p = 1 / (1 + 10 ** ((rb - ra) / SCALE))
        if d.year >= 2014: B[0] += (p - w) ** 2; B[1] += 1
        for pl, s in ((a, 1), (b, -1)):
            for x in pl:
                kk = k + (k_new - k) * max(0, 1 - n[x] / 30); E[x] += s * kk * (w - p); n[x] += 1; last[x] = d
    for q in keep: snaps[q] = E.copy()
    return E, n, last, B[0] / max(1, B[1]), snaps


def pairs(R, rat, day, months=8, least=8, top=70):
    """The pairs that play together now, best first: at least 8 matches in the last 8 months, youth events left out."""
    n, nm = collections.Counter(), {}
    for d, a, b, w, r in R:
        if (day - d).days > months * 30.4 or d >= day or r['type'] in YOUTH: continue
        for p, x, f in ((a, r['na'], r['fa']), (b, r['nb'], r['fb'])): k = tuple(sorted(p)); n[k] += 1; nm[k] = (x.strip(), f)
    L = [(k, (rat[k[0]] + rat[k[1]]) / 2, nm[k][1]) for k in n if n[k] >= least]
    return sorted(L, key=lambda x: -x[1])[:top], nm


def field(L, size=24):
    """The best 24 pairs, at most two per country, nobody twice."""
    used, use, F = set(), collections.Counter(), []
    for k, e, c in sorted(L, key=lambda x: -x[1]):
        if k[0] in used or k[1] in used or use[c] >= 2: continue
        used |= set(k); use[c] += 1; F.append((k, e))
        if len(F) == size: break
    return F


def odds(L, sims=8000, drift=None, seed=1):
    """pair -> (at the Olympics, medal, gold). Every round moves all ratings a little (two years are left), then picks the 24 and plays."""
    rnd = random.Random(seed); out = collections.defaultdict(lambda: [0, 0, 0]); drift = DRIFT if drift is None else drift
    for _ in range(sims):
        F = field([(k, e + rnd.gauss(0, drift), c) for k, e, c in L]); g, m = play(F, rnd)
        for k, _ in F: out[k][0] += 1
        for k in m: out[k][1] += 1
        out[g][2] += 1
    return {k: [x / sims for x in v] for k, v in out.items()}


def play(L, rnd):
    """One Olympic tournament. L: [(pair, rating)], best first. Returns the winner and the three medal pairs."""
    win = lambda x, y: rnd.random() < 1 / (1 + 10 ** ((y[1] - x[1]) / SCALE)); pools = [[] for _ in range(6)]
    for i in range(0, len(L), 6):
        q = L[i:i + 6]
        if i: rnd.shuffle(q)
        for g, t in zip(pools, q): g.append(t)
    rows = []
    for g in pools:
        W = {t[0]: 0 for t in g}
        for i in range(len(g)):
            for j in range(i): W[(g[i] if win(g[i], g[j]) else g[j])[0]] += 1
        rows.append(sorted(g, key=lambda t: (-W[t[0]], rnd.random())))
    first, second, third = ([r[i] for r in rows] for i in range(3))
    for x in (first, second, third): rnd.shuffle(x)
    Q = first + second + third[:4]; Z = [Q[i] for i in (0, 15, 7, 8, 3, 12, 4, 11, 1, 14, 6, 9, 2, 13, 5, 10)]       # pool winners meet the lower ones
    while len(Z) > 4: Z = [Z[i] if win(Z[i], Z[i + 1]) else Z[i + 1] for i in range(0, len(Z), 2)]
    a, b = (Z[0], Z[1]) if win(Z[0], Z[1]) else (Z[1], Z[0]); c, d = (Z[2], Z[3]) if win(Z[2], Z[3]) else (Z[3], Z[2])
    g, s = (a, c) if win(a, c) else (c, a); br = b if win(b, d) else d
    return g[0], (g[0], s[0], br[0])


def simulate(F, sims=20000, drift=0.0, seed=1):
    """A known list of pairs, for the backtest: pair -> (medal, gold)."""
    rnd = random.Random(seed); out = {k: [0, 0] for k, _ in F}
    for _ in range(sims):
        g, m = play(sorted(((k, e + rnd.gauss(0, drift)) for k, e in F), key=lambda x: -x[1]) if drift else F, rnd); out[g][1] += 1
        for k in m: out[k][0] += 1
    return {k: (m / sims, g / sims) for k, (m, g) in out.items()}
