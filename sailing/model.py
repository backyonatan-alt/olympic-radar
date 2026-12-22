"""Windsurfing form and Olympic medal odds, from final places at the Worlds and the Olympics.

Form of a sailor on a day = average of log(place) over the last years, newer results counting more, pulled a little
toward a weak "unknown" place when there are few results. The odds are a logistic curve fitted on every Olympic
windsurfer since 2012 whose form was measured the same number of years before the Games.
"""
import csv, math, os, re, unicodedata
from difflib import SequenceMatcher as SM

HERE = os.path.dirname(os.path.abspath(__file__))
GAMES = [2012, 2016, 2021, 2024]
HALF, PRIOR_N, PRIOR = 1.5, 0.5, math.log(40)      # half-life in years, weight and place of the "unknown" result
ALIAS = {'Alexander Chabner': 'Alex Chabner', 'Baz Bell': 'Baz-Shlomo Bel', 'Shahar Tzuberi': 'Shahar Zubari', 'Shachar Reshef': 'Shahar Reshef',
         'Shachar Tibi': 'Shahar Tibi', 'Maya Moris': 'Maya Morris'}
WORDS = {'byron': 'vyron', 'olga': 'olha', 'jp': 'jon', 'mashiach': 'mashiah', 'rijsselberge': 'rijsselberghe', 'piccon': 'picon', 'elfutina': 'yelfutina'}


def key(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().replace('-', ' ')
    return tuple(sorted(WORDS.get(t, t) for t in re.sub(r'[^a-z ]', ' ', s).split() if len(t) > 1))


def same(a, b):
    """The same person under two spellings: one long word alike, and the other names start alike."""
    if a == b:
        return True
    for x in a:
        for y in b:
            if len(x) >= 4 and len(y) >= 4 and SM(None, x, y).ratio() >= .85:
                ra, rb = [t for t in a if t != x], [t for t in b if t != y]
                if not ra or not rb or any(p[0] == q[0] for p in ra for q in rb):
                    return True
    return False


def rd(f): return list(csv.DictReader(open(os.path.join(HERE, 'data', f), encoding='utf8')))


def tidy(n): return ' '.join(w if any(c.islower() for c in w[1:]) and w[0].isupper() else '-'.join(x.capitalize() for x in w.split('-')) for w in n.split())


def feed():
    """The results that sailing/fetch.py keeps from World Sailing, names in one style: (year, date, kind, gender, place, nation, name)."""
    p = os.path.join(HERE, 'data', 'ws_results.csv')
    return [(int(r['date'][:4]), r['date'], r['kind'], r['gender'], int(r['rank']), r['nation'], ALIAS.get(tidy(r['name']), tidy(r['name']))) for r in (rd('ws_results.csv') if os.path.exists(p) else [])]


def load():
    """All results: (year, kind, gender, place, key, nation, name). From 2025 on they come from World Sailing. The Israeli table
    fills 2022 and anyone the feed leaves out."""
    R = []
    for f in ('worlds_windsurf_M', 'worlds_windsurf_W', 'olympics'):
        for r in rd(f + '.csv'):
            if r['rank'].strip().isdigit():
                R.append((int(r['year']), 'og' if r['event'] == 'olympics' else 'wch', r['gender'], int(r['rank']), key(r['name']), r['nation'], r['name']))
    have = {(r[0], r[2]) for r in R if r[1] == 'wch'}
    R += [(y, k, g, p, key(n), nat, n) for y, _, k, g, p, nat, n in feed() if k in ('wch', 'og') and (y, g) not in have and y > 2024]
    fed = {(r[0], r[2], r[4]) for r in R if r[1] == 'wch' and r[0] > 2024}
    for r in rd('isr_worlds.csv'):
        y = int(r['year'])
        # 2021 had two Worlds: RS:X (the Olympic board then) is in the full tables, iQFOiL (the new board) is only here
        if y >= 2008 and r['position'].strip().isdigit() and ((y, r['gender']) not in have or (y == 2021 and r['class'] == 'iQFOiL')):
            n = ALIAS.get(r['athlete'].strip(), r['athlete'].strip())
            if (y, r['gender'], key(n)) not in fed: R.append((y, 'wch', r['gender'], int(r['position']), key(n), 'ISR', n))
    return R


def form(R, k, nat, g, last, half=HALF, pn=PRIOR_N, prior=PRIOR, window=4, now=None):
    """Average log(place) up to and including the year `last`. Returns (form, number of results)."""
    now = last if now is None else now
    sw, s, n = pn, pn * prior, 0
    for y, kind, gg, p, kk, nn, _ in R:
        if gg == g and last - window < y <= last and (nn == nat or {nn, nat} <= {'RUS', 'ROC', 'RPC', 'AIN'}) and same(kk, k):
            w = 0.5 ** ((now - y) / half); sw += w; s += w * math.log(p); n += 1
    return s / sw, n


def starters(R, lead, games=GAMES, **kw):
    """Every Olympic windsurfer with the form they had `lead` years before the Games: (games, gender, form, results, medal, place, name, nation)."""
    out = []
    for G in games:
        for g in 'MW':
            for y, kind, gg, p, k, nat, name in R:
                if kind == 'og' and y == G and gg == g:
                    before = [r for r in R if r[0] < G or r[1] == 'wch']
                    f, n = form(before, k, nat, g, G - lead, **kw)
                    out.append((G, g, f, n, int(p <= 3), p, name, nat))
    return out


def fit(X, Y, l2=0.02):
    """Logistic curve, Newton's method, with a light pull on the slope."""
    a = b = 0.0
    for _ in range(60):
        g0 = g1 = h00 = h01 = h11 = 0.0
        for x, y in zip(X, Y):
            p = 1 / (1 + math.exp(-(a + b * x))); w = p * (1 - p)
            g0 += y - p; g1 += (y - p) * x; h00 += w; h01 += w * x; h11 += w * x * x
        g1 -= l2 * b; h11 += l2
        d = h00 * h11 - h01 * h01
        da, db = (h11 * g0 - h01 * g1) / d, (h00 * g1 - h01 * g0) / d
        a += da; b += db
        if abs(da) + abs(db) < 1e-9:
            break
    return a, b


def prob(c, f): return 1 / (1 + math.exp(-(c[0] + c[1] * f)))
