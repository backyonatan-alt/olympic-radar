"""Show jumping: a strength for every rider from the big classes at five star shows, championships and World Cup finals since 2014.

A place says little on its own: a class can be full of the world's best or not. So every place is turned into a normal score within its
class, and split into the rider and the class: score = rider - level of the class + luck. The same idea as rhythmic/model.py.
"""
import collections, csv, datetime, math, os, random, re
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
D, Z = datetime.date.fromisoformat, NormalDist().inv_cdf
OWN, RANK = 0.77, 0.146
HALF, RIDGE, LUCK = 730, 12.0, 0.7          # tuned on the championships since 2019 and on Paris: medal classes are a bit less random than an ordinary one


def load():
    C = collections.OrderedDict()
    for r in csv.DictReader(open(os.path.join(HERE, 'results.csv'), encoding='utf8')):
        C.setdefault((r['eid'], r['cls']), []).append(r)
    out = []
    for (eid, cls), L in C.items():
        best = {}
        for i, r in enumerate(L):                                            # one start per rider: his best horse
            p = int(r['place']) if r['place'] else None
            if r['rid'] not in best or (p or 999) < (best[r['rid']][0] or 999): best[r['rid']] = (p, r)
        n = len(best); q = {}
        rank = sorted(best, key=lambda k: best[k][0] or 999); np = sum(best[k][0] is not None for k in best)
        for i, k in enumerate(rank): q[k] = -Z(((i if best[k][0] else (np + n - 1) / 2) + 0.5) / n)
        if n >= 12: out.append(dict(eid=eid, cls=cls, d=D(L[0]['date']), ev=L[0]['event'], title=L[0]['title'], q=q, place={k: best[k][0] for k in best}, info={k: best[k][1] for k in best}))
    return sorted(out, key=lambda c: c['d'])


def rate(C, day, half=None, ridge=None, iters=25):
    """rider -> strength, weight of evidence; and the luck in one class."""
    half, ridge = half or HALF, ridge or RIDGE
    L = [(c, 0.5 ** ((day - c['d']).days / half)) for c in C if c['d'] < day and (day - c['d']).days < 4 * half]
    s = collections.defaultdict(float)
    for _ in range(iters):
        a = collections.defaultdict(lambda: [0.0, ridge])
        for c, w in L:
            m = sum(s[k] for k in c['q']) / len(c['q'])
            for k, v in c['q'].items(): x = a[k]; x[0] += w * (v + m); x[1] += w
        s = collections.defaultdict(float, {k: n / d for k, (n, d) in a.items()})
    e = n = 0
    for c, w in L:
        m = sum(s[k] for k in c['q']) / len(c['q'])
        for k, v in c['q'].items(): e += w * (v + m - s[k]) ** 2; n += w
    return dict(s), {k: d - ridge for k, (_, d) in a.items()}, LUCK * math.sqrt(e / n)


def strength(C, day, **kw):
    """The model's own strength joined with the official world ranking, which counts many shows our source does not time.
    The two weights were fitted on 164 big classes since June 2025: each adds something the other does not know."""
    s, w, sd = rate(C, day, **kw); lr = {}
    for c in C:
        if c['d'] < day and (day - c['d']).days < 270:
            for k, r in c['info'].items():
                if r['lr']: lr[k] = int(r['lr'])
    if len(lr) < 100: return s, w, sd, {}
    return {k: OWN * v - RANK * math.log(lr.get(k, 400)) for k, v in s.items()}, w, sd, lr


def nations(C, day):
    N, last = {}, {}
    for c in C:
        if c['d'] < day:
            for k, r in c['info'].items(): N[k] = (r['name'], r['nat']); last[k] = c['d']
    return N, last


def field(s, N, last, day, size=60, months=14):
    """Stand-in for the Olympic individual: the strongest 60 riders of the last 14 months, three per country."""
    use, F = collections.Counter(), []
    for k in sorted(s, key=lambda k: -s[k]):
        if k not in N or (day - last[k]).days > months * 30.4 or use[N[k][1]] >= 3: continue
        use[N[k][1]] += 1; F.append(k)
        if len(F) == size: break
    return F


def simulate(F, s, sd, sims=10000, drift=0.0, seed=1, cut=30):
    """A qualifier, the best 30 to the final, a new start there."""
    rnd = random.Random(seed); out = {k: [0, 0, 0] for k in F}
    for _ in range(sims):
        L = [(k, s.get(k, 0) + (rnd.gauss(0, drift) if drift else 0)) for k in F]
        L = sorted(L, key=lambda x: -rnd.gauss(x[1], sd))[:cut]; o = sorted(L, key=lambda x: -rnd.gauss(x[1], sd))
        for k, _ in o: out[k][0] += 1
        for k, _ in o[:3]: out[k][1] += 1
        out[o[0][0]][2] += 1
    return {k: [x / sims for x in v] for k, v in out.items()}
