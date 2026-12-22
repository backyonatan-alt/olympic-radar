"""Rhythmic gymnastics, group all-around: how strong each country's group is, from every FIG score, and medal odds.

Judges' scores drift a lot between competitions and years, so a raw score says little. The model splits every score into
the competition (how high everyone scored there) and the group (how much better than the rest):
log(score) = group + competition + luck. Newer competitions count more. A group with few scores is pulled to the average.
"""
import collections, csv, datetime, math, os, random, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
D = datetime.date.fromisoformat
SAME = {'ROC': 'RUS', 'RGF': 'RUS', 'RPC': 'RUS'}
HALF, RIDGE, SD_N = 400, 0.5, 4.0           # half-life in days, pull to the average, weight of everyone's spread in a group's own


def load():
    R, seen = [], set()
    for r in csv.DictReader(open(os.path.join(HERE, 'scores.csv'), encoding='utf8')):
        s = float(r['score']); s = s / 1000 if s > 1000 else s
        k = (r['event'], r['round'], r['nat'])
        if s < 5 or r['nat'] == 'AIN' or 'Junior' in r['event_name'] or k in seen: continue
        seen.add(k)
        R.append(dict(ev=r['event'], comp=(r['event'], r['round']), title=r['event_name'].strip(), d=D(r['start']), end=r['end'], city=r['city'].title(),
                      round=r['round'], rank=int(r['rank']) if r['rank'] else None, score=s, nat=SAME.get(r['nat'], r['nat'])))
    n = collections.Counter(r['comp'] for r in R)
    return sorted((r for r in R if n[r['comp']] >= 4), key=lambda r: r['d'])


def rate(R, day, half=None, ridge=None):
    """Strength from scores before `day`: nation -> dict(mu, sd, n in 18 months). mu is in log points, 0.01 is about 1%."""
    half, ridge = half or HALF, ridge or RIDGE
    L = [(r, 0.5 ** ((day - r['d']).days / half)) for r in R if r['d'] < day and (day - r['d']).days < 5 * half]
    mu, comp = collections.defaultdict(float), {}
    for _ in range(40):
        a = collections.defaultdict(lambda: [0.0, 0.0])
        for r, w in L: x = a[r['comp']]; x[0] += math.log(r['score']) - mu[r['nat']]; x[1] += 1
        comp = {c: s / n for c, (s, n) in a.items()}
        a = collections.defaultdict(lambda: [0.0, ridge])
        for r, w in L: x = a[r['nat']]; x[0] += w * (math.log(r['score']) - comp[r['comp']]); x[1] += w
        mu = collections.defaultdict(float, {c: s / n for c, (s, n) in a.items()})
    res = collections.defaultdict(lambda: [0.0, 0.0, 0])
    for r, w in L:
        x = res[r['nat']]; e = math.log(r['score']) - comp[r['comp']] - mu[r['nat']]
        x[0] += w * e * e; x[1] += w; x[2] += (day - r['d']).days < 548
    top = sorted(mu, key=lambda c: -mu[c])[:16]
    v0 = sum(res[c][0] for c in top) / max(1e-9, sum(res[c][1] for c in top))          # spread among the good groups
    return {c: dict(mu=mu[c], sd=math.sqrt((s + SD_N * v0) / (w + SD_N)), n=n) for c, (s, w, n) in res.items()}


def field(rat, size=14, scores=2):
    """Stand-in for the 14 Olympic groups: the strongest countries that competed in the last 18 months."""
    return sorted((c for c, x in rat.items() if x['n'] >= scores), key=lambda c: -rat[c]['mu'])[:size]


def simulate(F, rat, sims=20000, drift=0.0, seed=1, final_n=8):
    rnd = random.Random(seed); out = {c: [0, 0, 0] for c in F}
    P = [(c, rat[c]['mu'], rat[c]['sd']) if c in rat else (c, -0.3, 0.12) for c in F]
    for _ in range(sims):
        L = [(c, m + (rnd.gauss(0, drift) if drift else 0), s) for c, m, s in P]
        if final_n and len(L) > final_n: L = sorted(L, key=lambda x: -rnd.gauss(x[1], x[2]))[:final_n]
        o = sorted(((rnd.gauss(m, s), c) for c, m, s in L), reverse=True)
        for _, c in o: out[c][1] += 1
        for _, c in o[:3]: out[c][0] += 1
        out[o[0][1]][2] += 1
    return {c: [x / sims for x in v] for c, v in out.items()}
