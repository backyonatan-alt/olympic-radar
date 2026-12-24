"""Where the age numbers in age.py come from (needs numpy, not part of the nightly run).

For every fight: both ratings some days earlier, both ages, and who won. A logistic fit gives the points one year of age is
worth, by how far ahead we look. Then age.py's LAG and PER_YEAR are the straight line through them.
python3 agetest.py [year]   with a year, only fights before it are used, to see that the line held in the past.
The backtest is backtest.py. 24 Dec 2026: medal Brier 19 months before Tokyo and Paris 0.0861 without age, 0.0835 with half
of it, 0.0820 with all, 0.0819 with one and a quarter; nine Worlds 0.0580, 0.0569, 0.0564, 0.0565.
"""
import math, sys
from datetime import timedelta
import numpy as np
from age import OLD, PIVOT, YOUNG, age
from elo import Ratings, load


def fit(X):
    th = np.zeros(2)
    for _ in range(15):
        p = 1 / (1 + np.exp(-X @ th)); th += np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + 1e-6 * np.eye(2), X.T @ (1 - p))
    return th[1] / th[0] * 400 / math.log(10)


def main():
    rows = load(); R = Ratings(); snaps = {}; last = None; stop = int(sys.argv[1]) if len(sys.argv) > 1 else 9999
    for r in rows:
        k = r['d'].year * 12 + r['d'].month
        if k != last: snaps[k] = dict(R.r), dict(R.n); last = k
        R.fight(r)
    pts = []
    for days in (31, 120, 240, 365, 579, 800):
        X = []
        for r in rows:
            s = r['d'] - timedelta(days=days); a, b = (r['winner_id'], r['weight']), (r['loser_id'], r['weight'])
            if r['d'].year >= stop or s.year * 12 + s.month not in snaps: continue
            q, n = snaps[s.year * 12 + s.month]; x, y = age(a[0], s), age(b[0], s)
            if min(n.get(a, 0), n.get(b, 0)) < 8 or x is None or y is None: continue
            cut = lambda v: min(max(v, YOUNG), OLD) - PIVOT
            X.append(((q[a] - q[b]) / 400 * math.log(10), cut(x) - cut(y)))
        c = fit(np.array(X)); pts.append((days / 365.25, -c)); print(f'{days:4d} days ahead, {len(X):6d} fights: {c:.1f} points per year of age')
    m, c = np.polyfit(*zip(*pts), 1); print(f'LAG {c:.1f}, PER_YEAR {m:.1f}')


if __name__ == '__main__':
    main()
