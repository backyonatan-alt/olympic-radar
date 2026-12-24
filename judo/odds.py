"""Current LA 2028 judo medal odds from the latest ratings.

The real LA field is not known yet. Stand-in field per weight: each nation's best active judoka
(a fight in the last 18 months), the top N by rating, N = the Paris 2024 field size in that weight.
For every Israeli near the top we also run the field with them as Israel's entry.

python3 odds.py  ->  odds.json, odds_isr.csv, prints the Israeli table
"""
import csv, json, os
from collections import defaultdict

from elo import HERE, Ratings, load
from backtest import WEIGHTS, entrants
from age import project, play

ACTIVE_MONTHS = 18
SIMS = 40000


def main():
    rows = load()
    today = rows[-1]['d']
    R = Ratings().run(rows)
    paris = entrants(rows, '2653')
    out = {'as_of': str(today), 'weights': {}}
    isr = []
    for w in WEIGHTS:
        N = len(paris[w])
        act = [(project(p, R.get(p, w, today), today), p) for (p, ww) in R.r if ww == w and R.months_idle((p, w), today) <= ACTIVE_MONTHS]
        act.sort(reverse=True)
        best = {}
        for r, p in act:
            best.setdefault(R.nat[p], (p, r))
        field = sorted(best.values(), key=lambda x: -x[1])[:N]
        sims = play(field, SIMS, today)
        now = {p: R.get(p, w, today) for _, p in act}          # the rating today; act holds the one expected at the Games
        rank = {p: i + 1 for i, p in enumerate(sorted(now, key=lambda p: -now[p]))}
        out['weights'][w] = [dict(pid=p, name=R.name[p], nat=R.nat[p], rating=round(now[p]), at_games=round(r), world_rank_in_model=rank[p],
                                  gold=round(sims[p][0], 4), medal=round(sims[p][3], 4)) for p, r in field]
        # every Israeli in the top 40 of this weight, as Israel's entry
        for r, p in act:
            if R.nat[p] != 'ISR' or rank[p] > 40:
                continue
            f2 = [x for x in field if R.nat[x[0]] != 'ISR'] + [(p, r)]
            f2 = sorted(f2, key=lambda x: -x[1])[:N] if (p, r) in sorted(f2, key=lambda x: -x[1])[:N] else sorted(f2, key=lambda x: -x[1])[:N - 1] + [(p, r)]
            s2 = sims if any(x[0] == p for x in field) else play(f2, SIMS, today)
            isr.append(dict(weight=w, name=R.name[p], pid=p, rating=round(now[p]), rank=rank[p], fights=R.n[(p, w)],
                            last=str(R.last[(p, w)]), israel_no1=any(x[0] == p for x in field),
                            gold=round(s2[p][0], 3), medal=round(s2[p][3], 3)))
    json.dump(out, open(os.path.join(HERE, 'odds.json'), 'w'), indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, 'odds_isr.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(isr[0]))
        wr.writeheader(); wr.writerows(isr)
    no1 = [x for x in isr if x['israel_no1']]
    exp = sum(x['medal'] for x in no1)
    none = 1.0
    for x in no1:
        none *= 1 - x['medal']
    out['israel'] = dict(expected_medals=round(exp, 2), at_least_one=round(1 - none, 3), athletes=isr)
    json.dump(out, open(os.path.join(HERE, 'odds.json'), 'w'), indent=1, ensure_ascii=False)
    print('as of', today, f'| Israel no. 1s: {exp:.2f} judo medals expected, {1 - none:.0%} at least one')
    for x in sorted(isr, key=lambda x: -x['medal']):
        print(f"{x['weight']:>5} {x['name']:28s} rating {x['rating']}  #{x['rank']:<3} medal {x['medal']:.0%}  gold {x['gold']:.0%}  {'' if x['israel_no1'] else '(not Israel no. 1)'}")


if __name__ == '__main__':
    main()
