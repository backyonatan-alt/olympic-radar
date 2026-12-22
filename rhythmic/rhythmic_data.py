"""Rhythmic group data for Olympic Radar: writes radar/rhythmic.json.

  me       Israel's odds and place among the 14 groups of the stand-in field
  board    the 14 groups by medal chance, with their place at the last Worlds
  trend    Israel's medal chance after Paris and after every competition since
  scores   Israel's group all-around scores since Paris
"""
import collections, datetime, json, os
from model import load, rate, field, simulate, HERE, D

KIND = (('olympiad', 'og'), ('world championships', 'wch'), ('world challenge cup', 'wcc'), ('world cup', 'awc'), ('european cup', 'ecu'), ('european', 'ech'),
        ('asian games', 'asg'), ('asian', 'asc'), ('pan american', 'pac'), ('panamerican', 'pac'), ('african', 'afc'), ('university', 'uni'),
        ('south american', 'sac'))


def kind(t): return next((k for w, k in KIND if w in t.lower()), 'other')


def main():
    R = load(); today = datetime.date.today()
    paris = next(r for r in R if 'Olympiad' in r['title'] and r['d'].year == 2024)
    ev = collections.OrderedDict()
    for r in R:
        if r['d'] >= paris['d']: ev.setdefault(r['ev'], dict(id=r['ev'], d=r['end'], title=r['title'], city=r['city'], kind=kind(r['title'])))
    trend = []
    for e in sorted(ev.values(), key=lambda e: e['d']):
        day = min(today, D(e['d']) + datetime.timedelta(days=1))
        rat = rate(R, day); m = simulate(field(rat), rat, 8000).get('ISR', [0])[0]
        if trend and trend[-1]['d'] == str(day): trend.pop()
        trend.append(dict(d=str(day), e=e['id'], medal=round(m, 4), exp=round(m, 4)))
    rat = rate(R, today); F = field(rat); p = simulate(F, rat, 40000)
    w = [e for e in ev.values() if e['kind'] == 'wch'][-1]
    wp = {r['nat']: r['rank'] for r in R if r['ev'] == w['id'] and r['round'] == 'final'}
    L = sorted((dict(nat=c, medal=round(p[c][0], 4), final=round(p[c][1], 4), gold=round(p[c][2], 4), n=rat[c]['n'], w=wp.get(c)) for c in F), key=lambda x: -x['medal'])
    i = next(i for i, x in enumerate(L) if x['nat'] == 'ISR'); me = dict(L[i], place=i + 1)
    sc = collections.OrderedDict()
    for r in R:
        if r['nat'] == 'ISR' and r['d'] >= paris['d']:
            s = sc.setdefault(r['ev'], dict(e=r['ev'], d=r['end'], q=None, qr=None, f=None, fr=None))
            k = 'q' if r['round'] == 'qualif' else 'f'; s[k], s[k + 'r'] = r['score'], r['rank']
    last = max(ev.values(), key=lambda e: e['d'])
    json.dump(dict(as_of=str(today), last_event=last, events=ev, worlds=w['id'], now=dict(exp=me['medal'], one=me['medal']), me=me, board=L, trend=trend,
                   scores=list(sc.values()), n_scores=len(R)), open(os.path.join(HERE, '..', 'radar', 'rhythmic.json'), 'w'), indent=1, ensure_ascii=False)
    print('rhythmic.json: Israel', me['medal'], 'place', me['place'], 'trend', [t['medal'] for t in trend])


if __name__ == '__main__':
    main()
