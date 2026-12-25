"""Fits and tests attend.py (needs numpy, not part of the nightly run). python3 attendtest.py

Freeze the ratings some days before each Worlds and Olympics, and see which judoka were there. The test: 19 months before each
event since 2017 the numbers are fitted only on events that were over by then, and every active judoka gets a medal chance,
whether or not they came. Compared with the old way, where each country's best was sure to go.
"""
import json, math, sys
from datetime import date, timedelta
from multiprocessing import Pool
import numpy as np
import attend
from age import play, project
from backtest import WEIGHTS, entrants, events, placings
from elo import Ratings, d, load

LEADS = (60, 180, 365, 579, 900, 1400); H = 579; IDLE = 18
rows = load(); P, EV = placings(), events()
T = sorted((d(e['date']), i, e['tier']) for i, e in EV.items() if e['tier'] in ('OG', 'WC') and d(e['date']) >= date(2014, 1, 1))
ENT = {i: entrants(rows, i) for _, i, _ in T}; T = [t for t in T if len(ENT[t[1]]) >= 14]


def freeze():
    R = Ratings(); todo = sorted((t - timedelta(days=L), L, i, t) for t, i, _ in T for L in LEADS if t - timedelta(days=L) >= date(2013, 9, 1)); out = {}
    for r in rows + [None]:
        while todo and (r is None or todo[0][0] <= r['d']):
            on, L, i, t = todo.pop(0); by = {w: [] for w in WEIGHTS}
            for (p, w) in R.r:
                if R.months_idle((p, w), on) <= IDLE: by[w].append((project(p, R.get(p, w, on), on, t), p, R.months_idle((p, w), on), R.nat[p]))
            out[i, L] = {w: sorted(v, reverse=True) for w, v in by.items()}
        if r: R.fight(r)
    return out


S = freeze()


def fit(L, before):
    X, y = [], []
    for t, i, _ in T:
        if t >= before or (i, L) not in S: continue
        for w, act in S[i, L].items():
            seen, gone = set(), set()
            for k, (r, p, idle, nat) in enumerate(act[:attend.DEEP]):
                if nat in gone: continue
                X.append(attend.feats(k, idle, nat in seen)); y.append(p in ENT[i][w]); seen.add(nat)
                if y[-1]: gone.add(nat)
    X, y = np.array(X), np.array(y, float); th = np.zeros(4)
    for _ in range(25):
        q = 1 / (1 + np.exp(-X @ th)); pr = .5 * np.array([0, 1, 1, 1]); th += np.linalg.solve((X * (q * (1 - q))[:, None]).T @ X + np.diag(pr), X.T @ (y - q) - pr * th)
    return tuple(round(float(v), 3) for v in th), len(y)


def job(z):
    t, i, w, th = z; on = t - timedelta(days=H); act = S[i, H][w]; N = len(ENT[i][w]); N = min(N, 32); attend.FIT = {H: th}
    nat = {a[1]: a[3] for a in act}; idle = {a[1]: a[2] for a in act}; best = {}
    for r, p, _, n in act: best.setdefault(n, (p, r))
    old = play(sorted(best.values(), key=lambda x: -x[1])[:N], 4000, on, t)
    c = attend.candidates([(r, p) for r, p, _, _ in act], nat, idle.get, H); new = play(c, 4000, on, t, size=N); go = {x[0]: x[2] for x in c}
    return [(i, old.get(p, (0,) * 4)[3], new.get(p, (0,) * 4)[3], p in ENT[i][w] and P[i].get((p, w), 99) <= 3, go.get(p, 0), p in ENT[i][w]) for p, _ in best.values()]


def main():
    print('FIT = {' + ', '.join(f'{L}: {fit(L, date(2100, 1, 1))[0]}' for L in LEADS) + '}')
    J = [(t, i, w, fit(H, t - timedelta(days=H))[0]) for t, i, _ in T if t.year >= 2017 for w in WEIGHTS]
    with Pool(4) as pool: Z = [x for z in pool.map(job, J, 2) for x in z]
    og = {i for _, i, k in T if k == 'OG'}
    for nm, z in (('Tokyo + Paris', [x for x in Z if x[0] in og]), ('all since 2017', Z)):
        a = np.array([x[1:] for x in z], float); ev = np.array([x[0] for x in z]); e = lambda j, k=slice(None): ((a[k, j] - a[k, 2]) ** 2).mean()
        print(f'{nm}: each country\'s best, n {len(a)}, Brier {e(0):.5f} sure to go, {e(1):.5f} with a chance to go; better in {sum(e(1, ev == i) < e(0, ev == i) for i in set(ev))} of {len(set(ev))}')
        for lo, hi in ((.05, .15), (.15, .35), (.35, .5), (.5, 1)):
            for j, s in ((0, 'old'), (1, 'new')):
                k = (a[:, j] >= lo) & (a[:, j] < hi)
                if k.sum(): print(f'   {s} {lo:.2f}-{hi:.2f}: n {k.sum():4d} said {a[k, j].mean():.1%} won {a[k, 2].mean():.1%} | went {a[k, 4].mean():.0%}, expected {a[k, 3].mean():.0%}')


if __name__ == '__main__':
    main()
