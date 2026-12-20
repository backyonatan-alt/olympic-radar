"""Elo-like judo rating, one rating per judoka per weight, from every IJF fight in contests.csv.

Import it (backtest.py, odds.py use it) or run it to print the current top 10 per weight.
"""
import csv, math, os
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
START = 1500.0

# How much a fight moves ratings, by event tier. Bigger stage, stronger signal.
# tune.py tried flat, this mild step, a 1.5x and a 2x step; the mild one scored best (by a hair over flat).
TIER_W = {'OG': 1.2, 'WC': 1.2, 'MS': 1.1, 'GS': 1.0, 'GP': 0.95, 'CC': 0.95, 'CO': 0.85}

# Tuned by tune.py on Olympic, Worlds, Masters and Grand Slam fights from Aug 2016 to the eve of Tokyo.
# Paris 2024 is out of sample. new_k: newcomers move faster for their first new_n fights. carry: share of a
# judoka's edge over 1500 they keep when moving weight. idle_keep 1.0: no decay for long breaks (it did not help).
PARAMS = dict(k=56.0, new_k=4.5, new_n=6, carry=0.8, idle_months=9, idle_keep=1.0)


def d(s):
    y, m, dd = s.split('-')
    return date(int(y), int(m), int(dd))


def load(path=None):
    rows = list(csv.DictReader(open(path or os.path.join(HERE, 'contests.csv'))))
    # file is already in event-date order and bout order inside each event
    for r in rows:
        r['d'] = d(r['date'])
    return rows


def p_win(ra, rb):
    return 1.0 / (1.0 + 10 ** ((rb - ra) / 400.0))


class Ratings:
    def __init__(self, **params):
        self.p = dict(PARAMS, **params)
        self.r = {}                      # (pid, weight) -> rating
        self.n = defaultdict(int)        # fights in that weight
        self.last = {}                   # (pid, weight) -> last fight date
        self.by_pid = defaultdict(set)   # pid -> weights fought in
        self.name, self.nat, self.sex = {}, {}, {}
        self.ll = 0.0; self.nll = 0      # fight-level log loss accumulator
        self.track_from = None
        self.track_tiers = None

    def months_idle(self, key, on):
        last = self.last.get(key)
        return 0 if last is None else (on - last).days / 30.44

    def get(self, pid, w, on=None):
        """Rating of pid in weight w as of date `on` (with idle decay)."""
        key = (pid, w)
        if key in self.r:
            r = self.r[key]
            if on is not None:
                idle = self.months_idle(key, on) - self.p['idle_months']
                if idle > 0:  # pull long-idle judoka back toward the start value
                    r = START + (r - START) * self.p['idle_keep'] ** (idle / 12.0)
            return r
        # first fight at this weight: start from their best other weight, shrunk
        other = [self.get(pid, w2, on) for w2 in self.by_pid.get(pid, ()) if w2 != w]
        if other:
            return START + self.p['carry'] * (max(other) - START)
        return START

    def fight(self, row):
        w, a, b, on = row['weight'], row['winner_id'], row['loser_id'], row['d']
        ra, rb = self.get(a, w, on), self.get(b, w, on)
        pa = p_win(ra, rb)
        if self.track_from and on >= self.track_from and (not self.track_tiers or row['tier'] in self.track_tiers):
            self.ll -= math.log(max(pa, 1e-9)); self.nll += 1
        kt = self.p['k'] * TIER_W[row['tier']]
        ka = kt * (self.p['new_k'] if self.n[(a, w)] < self.p['new_n'] else 1)
        kb = kt * (self.p['new_k'] if self.n[(b, w)] < self.p['new_n'] else 1)
        self.r[(a, w)] = ra + ka * (1 - pa)
        self.r[(b, w)] = rb - kb * (1 - pa)
        for pid, nm, nat in ((a, row['winner'], row['winner_nat']), (b, row['loser'], row['loser_nat'])):
            self.n[(pid, w)] += 1
            self.last[(pid, w)] = on
            self.by_pid[pid].add(w)
            self.name[pid], self.nat[pid], self.sex[pid] = nm, nat, row['sex']

    def run(self, rows, before=None):
        for row in rows:
            if before and row['d'] >= before:
                break
            self.fight(row)
        return self


def top(R, w, on, n=10, active_months=18):
    out = []
    for (pid, ww), _ in R.r.items():
        if ww == w and R.months_idle((pid, w), on) <= active_months:
            out.append((R.get(pid, w, on), pid))
    out.sort(reverse=True)
    return out[:n]


if __name__ == '__main__':
    rows = load()
    R = Ratings().run(rows)
    today = rows[-1]['d']
    for w in ['-60', '-66', '-73', '-81', '-90', '-100', '+100', '-48', '-52', '-57', '-63', '-70', '-78', '+78']:
        print(w, ' | '.join(f"{R.name[p]} {R.nat[p]} {r:.0f}" for r, p in top(R, w, today, 5)))
