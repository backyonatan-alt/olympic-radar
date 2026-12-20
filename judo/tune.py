"""Pick Elo settings by fight-level log loss on fights from Rio 2016 to the eve of Tokyo.
Paris 2024 is never looked at. python3 tune.py prints the best settings; copy them into PARAMS in elo.py."""
import itertools
import elo
from elo import Ratings, d, load

FROM, TO = d('2016-08-13'), d('2021-07-24')
TOP = {'OG', 'WC', 'MS', 'GS'}  # score only the fights that look like the Olympics
TIERS = {
    'flat': {t: 1.0 for t in elo.TIER_W},
    'default': dict(elo.TIER_W),
    'steep': {'OG': 2.0, 'WC': 2.0, 'MS': 1.5, 'GS': 1.0, 'GP': 0.8, 'CC': 0.8, 'CO': 0.4},
    'mild': {'OG': 1.2, 'WC': 1.2, 'MS': 1.1, 'GS': 1.0, 'GP': 0.95, 'CC': 0.95, 'CO': 0.85},
}


def main():
    rows = load()
    res = []
    grid = dict(k=[40, 56, 72, 96], new_k=[2.0, 3.0, 4.5], carry=[0.8, 1.0], idle_keep=[0.85, 1.0])
    for tname, tw in TIERS.items():
        elo.TIER_W.clear(); elo.TIER_W.update(tw)
        for vals in itertools.product(*grid.values()):
            p = dict(zip(grid, vals))
            R = Ratings(**p)
            R.track_from = FROM
            R.track_tiers = TOP
            R.run(rows, before=TO)
            res.append((R.ll / R.nll, tname, p))
    res.sort(key=lambda x: x[0])
    for r in res[:10]:
        print(f'{r[0]:.5f}', r[1], r[2])
    print('worst', f'{res[-1][0]:.5f}', res[-1][1], res[-1][2], ' fights scored:', R.nll)


if __name__ == '__main__':
    main()
