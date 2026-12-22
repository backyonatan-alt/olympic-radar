"""Keirin data for Olympic Radar: writes radar/keirin.json.

  me       Mikhail Yakovlev's odds and place among the riders in the stand-in field
  board    the best 12 by medal chance, and Yakovlev
  trend    his medal chance after every big championship since the 2025 Worlds (the source starts in August 2024,
           and with less than a year of races the odds jump around)
  results  how far he got at every championship since Paris
"""
import collections, datetime, json, os
from model import load, rate, field, simulate, HERE

ME = 'Mikhail Yakovlev'
KINDS = (('Olympics', 'og'), ('Track World Championships', 'wch'), ('Track Elite European', 'ech'), ('Track Nations Cup', 'nc'),
         ('Track World Cup', 'awc'), ('Asian Track', 'asc'), ('Campeonato Panamericano', 'pac'))
START = 'UCI/Track World Championships/2025'
DRIFT = 0.5         # two years are left: ratings will move by about this much (backtest.py)


def kind(ev): return next((k for w, k in KINDS if any(w in x for x in ev)), None)


def reached(rounds):
    """The last stage he rode, and his place in the race where that gives a real final place."""
    r, p = rounds[-1]
    if r == 'final': return dict(stage='final', place=p)
    if r == 'final-minor': return dict(stage='minor', place=6 + p)
    return dict(stage='qf' if r.startswith('qf') else 'sf' if r.startswith('sf') else 'r2' if 'rep' in r else 'r1')


def main():
    R = [r for r in load() if r['d'] <= datetime.date.today()]
    order = ['r1', 'r1-rep', 'qf', 'sf', 'final-minor', 'final']
    ev = collections.OrderedDict()
    for r in sorted(R, key=lambda r: r['d']):
        k = kind(r['ev'])
        if not k: continue
        e = ev.setdefault('/'.join(r['ev']), dict(id='/'.join(r['ev']), d=str(r['d']), kind=k, city=r['city'], title=' '.join(r['ev']), rounds=[], top={}))
        e['d'] = max(e['d'], str(r['d']))
        for i, (n, nat) in enumerate(r['ok'] + r['bad']):
            if n == ME: e['rounds'].append((r['round'], i + 1))
            if r['round'] in ('final', 'final-minor'): e['top'][n] = i + (1 if r['round'] == 'final' else 7)
    key = lambda x: max((i for i, o in enumerate(order) if x[0].startswith(o)), default=1.5)
    results = [dict(e=e['id'], d=e['d'], **reached(sorted(e['rounds'], key=key))) for e in ev.values() if e['rounds']]

    trend = []
    for e in ev.values():
        if e['kind'] == 'og': continue
        day = datetime.date.fromisoformat(e['d']) + datetime.timedelta(days=1)
        rat = rate(R, day); F = field(R, rat, day)
        m = simulate(F, rat, 40000, DRIFT).get(ME, [0])[0]
        trend.append(dict(d=str(day), e=e['id'], medal=round(m, 4), exp=round(m, 4)))
        if e['id'] == START: trend = trend[-1:]
    today = datetime.date.today()
    rat = rate(R, today); F = field(R, rat, today); p = simulate(F, rat, 40000, DRIFT)
    worlds = [e for e in ev.values() if e['kind'] == 'wch'][-1]
    L = sorted((dict(name=n, nat=c, medal=round(p[n][0], 4), final=round(p[n][1], 4), gold=round(p[n][2], 4), n=rat[n][1], w=worlds['top'].get(n))
                for n, c in F), key=lambda x: -x['medal'])
    i = next(i for i, x in enumerate(L) if x['name'] == ME); me = dict(L[i], place=i + 1)
    for e in ev.values(): e.pop('rounds'); e.pop('top')
    last = list(ev.values())[-1]
    json.dump(dict(as_of=str(today), last_event=last, events=ev, worlds=worlds['id'], now=dict(exp=me['medal'], one=me['medal']), me=me,
                   board=[dict(x, place=j + 1) for j, x in enumerate(L) if j < 12 or x['name'] == ME], trend=trend, results=results,
                   n_races=len(R)), open(os.path.join(HERE, '..', 'radar', 'keirin.json'), 'w'), indent=1, ensure_ascii=False)
    print('keirin.json: Yakovlev', me['medal'], 'place', me['place'], 'trend', [t['medal'] for t in trend])


if __name__ == '__main__':
    main()
