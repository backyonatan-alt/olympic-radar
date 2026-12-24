"""Judo mixed team: how strong each country's team is, from the ratings of its judoka, and medal odds.

A match is six fights: women up to 57, up to 70 and over 70 kg, men up to 73, up to 90 and over 90 kg. First to four wins;
at 3-3 one of the six, drawn at random, is fought again. A place can be filled from the weights in FEED, so every team
sends the best rated judoka it has there. The bracket is the IJF's: eight seeds, a repechage, two bronzes.

python3 team.py   ->  the backtest on every mixed team event since 2017 (team_matches.csv, team_medals.csv, from Wikipedia)
"""
import collections, csv, datetime, itertools, math, os, random
from age import FORM, LA, project, walk
from elo import HERE, Ratings, load

FEED = [('-48', '-52', '-57'), ('-57', '-63', '-70'), ('-70', '-78', '+78'), ('-60', '-66', '-73'), ('-73', '-81', '-90'), ('-90', '-100', '+100')]
LIGHT = 100         # points a judoka gives away for each weight below the top one of the place
NONE = 1250         # nobody to send
ACTIVE = 14         # months since the last fight
FIELD = 16


def spread(day, games=LA):
    """How far a judoka can be from the expected rating at the Games, as in the individual odds."""
    return math.hypot(FORM, walk(day, games))


def teams(R, day, light=None, active=None, games=LA):
    """nation -> six (rating expected at the Games, judoka)."""
    light = LIGHT if light is None else light
    cand = {}
    for (p, w) in R.r:
        if R.months_idle((p, w), day) > (active or ACTIVE): continue
        r = project(p, R.get(p, w, day), day, games)
        for i, f in enumerate(FEED):
            if w in f:
                c = cand.setdefault(R.nat[p], [{} for _ in FEED])[i]
                c[p] = max(c.get(p, 0), r - light * (2 - f.index(w)))
    out = {}
    for n, C in cand.items():
        T = []
        for part in (C[:3], C[3:]):         # a judoka fills one place only: the three that add up to the most
            L = [sorted(((r, p) for p, r in c.items()), reverse=True)[:3] + [None] for c in part]
            T += max((t for t in itertools.product(*L) if len({x[1] for x in t if x}) == sum(map(bool, t))),
                     key=lambda t: sum(x[0] if x else NONE for x in t))
        out[n] = list(T)
    return out


def strength(T):
    """Chance-like strength of a team: the average edge of its six over a good judoka, each fight capped at certain."""
    return sum(1 / (1 + 10 ** ((1750 - (x[0] if x else NONE)) / 400)) for x in T)


def field(best, size=None):
    """Stand-in for the Olympic field: the strongest teams with a judoka for every place."""
    full = [n for n, T in best.items() if all(T) and n not in ('AIN', 'IJF', 'EOR', 'IRT', 'RJF')]
    return sorted(full, key=lambda n: -strength(best[n]))[:size or FIELD]


def simulate(F, best, sims=10000, sigma=0.0, seed=1):
    """nation -> [gold, medal]."""
    rnd = random.Random(seed); g, u = rnd.gauss, rnd.random
    F = sorted(F, key=lambda n: -strength(best.get(n) or [None] * 6)); N = len(F)
    base = [[x[0] if x else NONE for x in (best.get(n) or [None] * 6)] for n in F]
    size = 8
    while size < N: size *= 2
    out = [[0, 0] for _ in F]; c = math.log(10) / 400; order8 = [0, 7, 4, 3, 2, 5, 6, 1]       # seeds 1-8 by quarter, two per pool
    seat = [k * size // 8 + (0 if k % 2 == 0 else size // 8 - 1) for k in range(8)]
    for _ in range(sims):
        s = [[r + g(0, sigma) for r in b] if sigma else b for b in base]
        def win(a, b):
            if a is None: return b, a
            if b is None: return a, b
            A, B, w, l = s[a], s[b], 0, 0
            p = [1 / (1 + math.exp(c * (y - x))) for x, y in zip(A, B)]
            for q in p:
                if u() < q: w += 1
                else: l += 1
            if w == 3: w += u() < p[int(u() * 6)]
            return (a, b) if w > 3 else (b, a)
        slot = [None] * size
        for k, i in enumerate(order8):
            if i < N: slot[seat[k]] = i
        rest = list(range(8, N)); rnd.shuffle(rest)
        free = [i for i in range(size) if slot[i] is None]
        # no match without a team: one unseeded team per first round pair before a second one
        rnd.shuffle(free); free.sort(key=lambda i: slot[i ^ 1] is None)
        for i, t in zip(free, rest): slot[i] = t
        L = slot
        while len(L) > 8: L = [win(L[i], L[i + 1])[0] for i in range(0, len(L), 2)]
        qf = [win(L[i], L[i + 1]) for i in range(0, 8, 2)]
        sf = [win(qf[0][0], qf[1][0]), win(qf[2][0], qf[3][0])]
        rep = [win(qf[0][1], qf[1][1])[0], win(qf[2][1], qf[3][1])[0]]
        gold, silver = win(sf[0][0], sf[1][0])
        for t in (gold, silver, win(rep[0], sf[1][1])[0], win(rep[1], sf[0][1])[0]):
            if t is not None: out[t][1] += 1
        out[gold][0] += 1
    return {n: [x / sims for x in o] for n, o in zip(F, out)}


def past():
    ev = collections.OrderedDict()
    for r in csv.DictReader(open(os.path.join(HERE, 'team_matches.csv'))):
        e = ev.setdefault(r['event'], dict(d=datetime.date.fromisoformat(r['date']), teams=set())); e['teams'] |= {r['team1'], r['team2']}
    for r in csv.DictReader(open(os.path.join(HERE, 'team_medals.csv'))):
        ev[r['event']]['medals'] = {r[k] for k in ('gold', 'silver', 'bronze', 'bronze2')}
    return ev


def snapshots(rows, days):
    """Ratings frozen at each day, in one pass over all fights: yields (day, Ratings)."""
    R, i = Ratings(), 0
    for day in sorted(set(days)):
        while i < len(rows) and rows[i]['d'] < day: R.fight(rows[i]); i += 1
        yield day, R


def backtest(rows, lead=0, light=None, sims=1500, active=None):
    ev = past(); by = collections.defaultdict(list)
    for k, e in ev.items(): by[e['d'] - datetime.timedelta(days=lead)].append((k, e))
    P = []
    for day, R in snapshots(rows, by):
        for k, e in by[day]:
            b = teams(R, day, light, active, e['d']); p = simulate(e['teams'], b, sims, spread(day, e['d']))
            P += [(p[n][1], n in e['medals'], 4 / len(e['teams']), k, n) for n in e['teams']]
    return sum((x[0] - x[1]) ** 2 for x in P) / len(P), sum((x[2] - x[1]) ** 2 for x in P) / len(P), P


if __name__ == '__main__':
    rows = load()
    for lead in (0, 579):
        b, f, P = backtest(rows, lead)
        print(f'lead {lead}: {b:.4f}, equal guess {f:.4f}', [(x[3], f'{x[0]:.0%}', x[1]) for x in P if x[4] == 'ISR'])
    for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .75), (.75, 1.01)):
        q = [x for x in P if lo <= x[0] < hi]
        if q: print(f'  {lo}-{hi} n={len(q)} said {sum(x[0] for x in q) / len(q):.0%} happened {sum(x[1] for x in q) / len(q):.0%}')
