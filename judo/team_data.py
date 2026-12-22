"""Mixed team data for Olympic Radar: writes radar/team.json. Run after radar/radar_data.py.

  me      Israel's odds, its place among the teams and who would fill the six places today
  board   the teams of the stand-in field: the 15 strongest, and Israel
  trend   Israel's odds after Paris and after every event Israelis fought in since
"""
import datetime, json, os, sys
from elo import HERE, load
from team import SIGMA, backtest, field, simulate, snapshots, strength, teams
sys.path.insert(0, os.path.join(HERE, '..', 'radar'))
from radar_data import HE, en_name

PLACES = ['w57', 'w70', 'w70p', 'm73', 'm90', 'm90p']


def odds(R, day, sims):
    b = teams(R, day); F = field(b)
    if 'ISR' not in F: F = F[:-1] + ['ISR']
    return b, F, simulate(F, b, sims, SIGMA)


def main():
    rows, D, today = load(), json.load(open(os.path.join(HERE, '..', 'radar', 'data.json'))), datetime.date.today()
    days = {}
    for t in D['trend']: days[min(today, datetime.date.fromisoformat(t['d']) + datetime.timedelta(days=1))] = t['e']
    trend = []
    for day, R in snapshots(rows, list(days) + [today]):
        if day in days:
            m = odds(R, day, 4000)[2]['ISR'][1]; trend.append(dict(d=str(day), e=days[day], medal=round(m, 4), exp=round(m, 4)))
    b, F, p = odds(R, today, 40000)
    order = sorted((n for n, T in b.items() if all(T)), key=lambda n: -strength(b[n]))
    six = [dict(place=k, en=en_name(R.name[x[1]]), he=HE.get(R.name[x[1]]), pid=x[1]) if x else dict(place=k) for k, x in zip(PLACES, b['ISR'])]
    L = sorted((dict(nat=n, gold=round(p[n][0], 4), medal=round(p[n][1], 4)) for n in F), key=lambda x: -x['medal'])
    me = dict(next(x for x in L if x['nat'] == 'ISR'), rank=order.index('ISR') + 1 if 'ISR' in order else None, six=six)
    br, flat, P = backtest(rows, 579, sigma=SIGMA)
    hi = [x for x in P if x[0] >= .5]
    json.dump(dict(as_of=str(today), now=dict(exp=me['medal'], one=me['medal']), me=me, board=L, trend=trend,
                   test=dict(events=len({x[3] for x in P}), brier=round(br, 4), flat=round(flat, 4), hi_n=len(hi), hi_medals=sum(x[1] for x in hi),
                             isr={x[3]: round(x[0], 3) for x in P if x[4] == 'ISR'})),
              open(os.path.join(HERE, '..', 'radar', 'team.json'), 'w'), indent=1, ensure_ascii=False)
    print('team.json: Israel', me['medal'], 'rank', me['rank'], [t['medal'] for t in trend][::6], [s.get('en') for s in six], 'test', br, flat, len(hi), sum(x[1] for x in hi))


if __name__ == '__main__':
    main()
