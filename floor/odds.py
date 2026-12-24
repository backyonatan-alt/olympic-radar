"""Floor odds for an Olympic final, from today's ratings.

The Los Angeles field is not known yet, so it is everyone with a floor score in the last
18 months, at most 3 per country (how many a team usually puts up on floor), the best 40
by rating. Prints the top of the table and writes odds.json."""
import datetime, json, os, sys, collections
from age import project
from model import load, Rater, simulate, D

HERE = os.path.dirname(os.path.abspath(__file__))

def field_for(rat, info, day, per_nat=3, size=40, active_days=548):
    c = collections.Counter(); F = []
    for g, x in sorted(rat.items(), key=lambda kv: -kv[1]['mu']):
        if (day - x['last']).days > active_days: continue
        nat = info[g][1]
        if c[nat] >= per_nat: continue
        c[nat] += 1; F.append((g, nat))
        if len(F) == size: break
    return F

def main(day=None):
    R = load(); rt = Rater(R)
    day = day or datetime.date.today()
    rat = project(rt.at(day), day)
    F = field_for(rat, rt.info, day)
    p = simulate(F, rat, sims=40000, pm=rt.pm, sd0=rt.sd0)
    rows = sorted(({'gid': g, 'name': rt.info[g][0], 'nat': n, 'medal': p[g][0], 'final': p[g][1], 'gold': p[g][2],
                    'rating': round(rat[g]['mu'], 3), 'n': rat[g]['n'], 'last': str(rat[g]['last'])} for g, n in F), key=lambda r: -r['medal'])
    json.dump({'asof': str(day), 'rows': rows}, open(os.path.join(HERE, 'odds.json'), 'w'), indent=1)
    for r in rows[:12]:
        print(f"{r['name']:28} {r['nat']}  medal {r['medal']:5.1%}  final {r['final']:5.1%}  gold {r['gold']:5.1%}  rating {r['rating']:.2f}  scores {r['n']}")

if __name__ == '__main__':
    main(D(sys.argv[1]) if len(sys.argv) > 1 else None)
