"""Men's floor: form rating from every FIG score, odds by simulating qualifying and final.

Rating: a gymnast's expected floor score, a time-weighted average of his past scores
(after shifting each Code of Points cycle to today's scale), pulled toward a typical
international score when he has few scores. Spread: how much his own scores vary
(falls included), pulled toward everyone's spread.

Odds: simulate the competition many times: a qualifying score for everyone, the top 8
go to the final (at most 2 per country), a final score, top 3 win medals.
"""
import csv, collections, datetime, math, os, random, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
D = datetime.date.fromisoformat

# Code of Points cycles. Each change moved floor scores; the offset puts every cycle on one scale.
CYCLES = [('2009-01-01', '2016-12-31'), ('2017-01-01', '2021-12-31'), ('2022-01-01', '2024-12-31'), ('2025-01-01', '2028-12-31')]

def cycle(d):
    for i, (a, b) in enumerate(CYCLES):
        if a <= d <= b: return i
    return len(CYCLES) - 1


def load():
    R = []
    for r in csv.DictReader(open(os.path.join(HERE, 'scores.csv'), encoding='utf-8')):
        if 'Junior' in r['event_name'] or not r['gid']: continue
        s = float(r['score'])
        if s > 1000: s /= 1000          # a few rows lost the decimal point (13350 for 13.350)
        if s < 6: continue              # aborted routines (injury, walk-off): not a floor score
        r['score'] = s; r['d'] = D(r['start']); r['cy'] = cycle(r['start'])
        R.append(r)
    # a "final" with far more than 9 rows is not a real final (seen once: all-around scores)
    n = collections.Counter((r['event'], r['round']) for r in R)
    for r in R:
        if r['round'] == 'final' and n[(r['event'], 'final')] > 12: r['round'] = 'qualif'
    return R


def offsets(R):
    """Shift of each cycle against the last one, from gymnasts scored in the last year
    of one cycle and the first year of the next (median of their personal differences)."""
    off = [0.0] * len(CYCLES)
    for i in range(len(CYCLES) - 1, 0, -1):
        end = D(CYCLES[i - 1][1]); start = D(CYCLES[i][0])
        a = collections.defaultdict(list); b = collections.defaultdict(list)
        for r in R:
            if r['cy'] == i - 1 and (end - r['d']).days < 400: a[r['gid']].append(r['score'])
            if r['cy'] == i and (r['d'] - start).days < 400: b[r['gid']].append(r['score'])
        diffs = [st.median(b[g]) - st.median(a[g]) for g in a if g in b]
        off[i - 1] = off[i] + st.median(diffs)
    return off


class Rater:
    def __init__(self, R, half_life=800, prior_n=1.0, prior_mean=None, sd_n=2.0, window=1200):
        self.off = offsets(R)
        self.R = sorted(R, key=lambda r: r['d'])
        for r in self.R: r['adj'] = r['score'] + self.off[r['cy']]
        self.h, self.pn, self.sdn, self.win = half_life, prior_n, sd_n, window
        self.pm = prior_mean if prior_mean is not None else st.median(r['adj'] for r in self.R)
        res = []
        by = collections.defaultdict(list)
        for r in self.R: by[r['gid']].append(r['adj'])
        for v in by.values():
            if len(v) >= 4:
                m = st.median(v); res += [x - m for x in v]
        self.sd0 = st.pstdev(res)
        self.info = {}
        for r in self.R: self.info[r['gid']] = (r['name'], r['nat'])

    def at(self, day, before_event=None):
        """Ratings using only scores from before `day` (and not from `before_event`)."""
        acc = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0, None])
        for r in self.R:
            if r['d'] >= day: break
            if r['event'] == before_event: continue
            age = (day - r['d']).days
            if age > self.win: continue
            w = 0.5 ** (age / self.h)
            a = acc[r['gid']]; a[0] += w; a[1] += w * r['adj']; a[2] += w * r['adj'] ** 2; a[3] += 1; a[4] = r['d']
        out = {}
        for g, (w, s, s2, n, last) in acc.items():
            mu = (s + self.pn * self.pm) / (w + self.pn)
            var = max(s2 / w - (s / w) ** 2, 0) if w else 0
            sd = math.sqrt((var * w + self.sdn * self.sd0 ** 2) / (w + self.sdn))
            out[g] = dict(mu=mu, sd=sd, n=n, last=last)
        return out


def simulate(field, rat, sims=20000, final_n=8, per_nat=2, seed=1, pm=None, sd0=None, drift=0.0):
    """field: list of (gid, nat). Returns medal, final, gold chance per gid.
    drift: extra spread of each gymnast's level when the competition is far away (form changes)."""
    rnd = random.Random(seed)
    P = []
    for g, nat in field:
        x = rat.get(g)
        P.append((g, nat, x['mu'] if x else pm, x['sd'] if x else sd0))
    med = collections.Counter(); fin = collections.Counter(); gold = collections.Counter()
    for _ in range(sims):
        L = [(g, nat, mu + (rnd.gauss(0, drift) if drift else 0), sd) for g, nat, mu, sd in P]
        q = sorted(((rnd.gauss(mu, sd), g, nat, mu, sd) for g, nat, mu, sd in L), reverse=True)
        cnt = collections.Counter(); F = []
        for s, g, nat, mu, sd in q:
            if cnt[nat] >= per_nat: continue
            cnt[nat] += 1; F.append((g, mu, sd))
            if len(F) == final_n: break
        f = sorted(((rnd.gauss(mu, sd), g) for g, mu, sd in F), reverse=True)
        for i, (s, g) in enumerate(f):
            fin[g] += 1
            if i < 3: med[g] += 1
            if i == 0: gold[g] += 1
    return {g: (med[g] / sims, fin[g] / sims, gold[g] / sims) for g, _ in field}
