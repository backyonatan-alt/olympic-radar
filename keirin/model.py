"""Men's keirin: a form rating from every race, medal odds by riding the Olympic tournament many times.

Rating (Bradley-Terry): every race is a set of "A finished ahead of B" results. The rating is the set of numbers that
explains them best, newer races counting more, pulled toward the average for riders with few races.
A keirin is close to a lottery even for the best, and the rating carries that: the spread of the numbers is small.
"""
import collections, datetime, json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
D = datetime.date.fromisoformat
HALF, RIDGE = 400, 0.6                       # half-life in days, strength of the pull toward the average
IN = 0.0                                     # the order inside the group that went through (or did not) is not counted: riders ease up once they are safe


def load():
    R = []
    for r in json.load(open(os.path.join(HERE, 'races.json'), encoding='utf8')):
        if not r['date'] or r['round'] == 'overall': continue
        rows = [(n, nat, m) for p, nat, n, m in r['rows'] if m != 'DNS']
        through = {n for n, nat, m in rows if m == 'Q'}
        ok = [(n, nat) for n, nat, m in rows if m not in ('DNF', 'DSQ', 'REL')]
        bad = [(n, nat) for n, nat, m in rows if m in ('DNF', 'DSQ', 'REL')]
        if len(ok) >= 2: R.append(dict(d=D(r['date']), ev=tuple(r['event']), city=r['city'], round=r['round'], ok=ok, bad=bad, q=through))
    return R


def rate(R, day, half=None, ridge=None, inside=None):
    """Ratings from races before `day`: name -> (rating, races in the last 18 months, last race)."""
    half, ridge = half or HALF, ridge or RIDGE
    inside = IN if inside is None else inside
    pair = collections.defaultdict(float); n = collections.Counter(); last = {}
    for r in R:
        if r['d'] >= day: continue
        w = 0.5 ** ((day - r['d']).days / half)
        L = [x[0] for x in r['ok']]; w /= max(1, len(L) + len(r['bad']) - 1) / 2       # one race weighs about the same, small or full
        for i, a in enumerate(L):
            for b in L[i + 1:] + [x[0] for x in r['bad']]: pair[a, b] += w * (inside if r['q'] and (a in r['q']) == (b in r['q']) else 1)
        for x, _ in r['ok'] + r['bad']:
            last[x] = r['d']; n[x] += (day - r['d']).days < 548
    by = collections.defaultdict(list)
    for (a, b), w in pair.items(): by[a].append((b, w, 1)); by[b].append((a, w, 0))
    th = dict.fromkeys(by, 0.0)
    for _ in range(60):                                                                # Newton steps, one rider at a time
        move = 0
        for a, L in by.items():
            g, h = -ridge * th[a], ridge
            for b, w, won in L:
                p = 1 / (1 + math.exp(th[b] - th[a])); g += w * (won - p); h += w * p * (1 - p)
            s = g / h; th[a] += s; move = max(move, abs(s))
        if move < 1e-4: break
    return {a: (th[a], n[a], last[a]) for a in th}


def field(R, rat, day, size=30, per_nat=2, races=4):
    """Stand-in for the Olympic start list: the best rated riders active in the last 18 months, at most two per country."""
    nat = {x: c for r in R if r['d'] < day for x, c in r['ok'] + r['bad']}
    F, c = [], collections.Counter()
    for a, (t, n, last) in sorted(rat.items(), key=lambda x: -x[1][0]):
        if n >= races and c[nat[a]] < per_nat and len(F) < size:
            F.append((a, nat[a])); c[nat[a]] += 1
    return F


def simulate(F, rat, sims=20000, drift=0.0, seed=1):
    """Olympic format: first round, second chance, quarterfinals, semifinals, final. Returns name -> [medal, final, gold]."""
    rnd = random.Random(seed); out = {a: [0, 0, 0] for a, _ in F}
    exp = rnd.expovariate
    base = {a: rat[a][0] if a in rat else -0.5 for a, _ in F}
    names = sorted(base, key=lambda a: -base[a])
    def snake(L, k):
        H = [[] for _ in range(k)]
        for i, a in enumerate(L): H[i % (2 * k) if i % (2 * k) < k else 2 * k - 1 - i % (2 * k)].append(a)
        return H
    for _ in range(sims):
        s = {a: math.exp(-(base[a] + (rnd.gauss(0, drift) if drift else 0))) for a in names}
        ride = lambda L: sorted(L, key=lambda a: exp(1) * s[a])                         # race order: the chance to beat a rival follows the ratings
        n = len(names)
        if n > 18:
            k = max(2, round(n / 6)); q, rest = [], []
            direct = 12 // k
            for h in snake(names, k): o = ride(h); q += o[:direct]; rest += o[direct:]
            rest.sort(key=lambda a: s[a]); need = 18 - len(q); k2 = max(1, round(len(rest) / 6))
            second = [ride(h) for h in snake(rest, k2)]
            order = [o[i] for i in range(max(map(len, second))) for o in second if i < len(o)]
            q += order[:need]
        else: q = names[:]
        q.sort(key=lambda a: s[a])
        if len(q) > 12: q = [a for h in snake(q, 3) for a in ride(h)[:4]]
        fin = [a for h in snake(sorted(q, key=lambda a: s[a]), 2) for a in ride(h)[:3]] if len(q) > 6 else q
        o = ride(fin)
        for a in fin: out[a][1] += 1
        for a in o[:3]: out[a][0] += 1
        out[o[0]][2] += 1
    return {a: [x / sims for x in v] for a, v in out.items()}
