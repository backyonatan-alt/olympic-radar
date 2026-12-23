"""Rhythmic group data for Olympic Radar: writes radar/rhythmic.json.

  me       Israel's odds and place among the 14 groups of the stand-in field
  board    the 14 groups by medal chance, with their place at the last Worlds
  trend    Israel's medal chance after Paris and after every competition since
  solo     the Israelis in the individual all-around (rhythmic_ind/), solo_board the leading gymnasts
  scores   Israel's group all-around scores since Paris
"""
import collections, datetime, importlib.util, json, os
from model import load, rate, field, simulate, HERE, D

KIND = (('olympiad', 'og'), ('world championships', 'wch'), ('world challenge cup', 'wcc'), ('world cup', 'awc'), ('european cup', 'ecu'), ('european', 'ech'),
        ('asian games', 'asg'), ('asian', 'asc'), ('pan american', 'pac'), ('panamerican', 'pac'), ('african', 'afc'), ('university', 'uni'),
        ('south american', 'sac'))


_s = importlib.util.spec_from_file_location('rg_solo', os.path.join(HERE, '..', 'rhythmic_ind', 'model.py')); I = importlib.util.module_from_spec(_s); _s.loader.exec_module(I)
SOLO_HE = {'80187': 'דניאלה מוניץ', '93312': 'מיטל סומקין'}          # by FIG number; the others show in Latin letters


def solo(S, day, sims):
    rat = I.rate(S, day); F = I.field(S, rat, day); return F, I.simulate(F, rat, sims, drift=I.DRIFT, final_n=I.FINAL)


def kind(t): return next((k for w, k in KIND if w in t.lower()), 'other')


def main():
    R = load(); today = datetime.date.today()
    paris = next(r for r in R if 'Olympiad' in r['title'] and r['d'].year == 2024)
    ev = collections.OrderedDict()
    for r in R:
        if r['d'] >= paris['d']: ev.setdefault(r['ev'], dict(id=r['ev'], d=r['end'], title=r['title'], city=r['city'], kind=kind(r['title'])))
    trend, S, isr = [], I.load(), {r['nat'] for r in I.load() if r['ctry'] == 'ISR'}
    for e in sorted(ev.values(), key=lambda e: e['d']):
        day = min(today, D(e['d']) + datetime.timedelta(days=1))
        rat = rate(R, day); m = simulate(field(rat), rat, 8000).get('ISR', [0])[0]
        if trend and trend[-1]['d'] == str(day): trend.pop()
        trend.append(dict(d=str(day), e=e['id'], medal=round(m, 4), exp=round(m + sum(q[0] for g, q in solo(S, day, 8000)[1].items() if g in isr), 4)))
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
    who = {r['nat']: r for r in S}; F, q = solo(S, today, 40000); top = sorted(F, key=lambda g: -q[g][0])
    wid = max((r for r in S if 'World Championships' in r['title']), key=lambda r: r['d'])['ev']; pl = {}
    for r in S:
        if r['ev'] == wid and r['rank'] and (r['round'] == 'final' or r['nat'] not in pl): pl[r['nat']] = r['rank']
    row = lambda g: dict(en=who[g]['name'].title(), he=SOLO_HE.get(g) or who[g]['name'].title(), nat=who[g]['ctry'], me=g in isr, w=pl.get(g), final=round(q[g][1], 4), medal=round(q[g][0], 4))
    sb = [row(g) for i, g in enumerate(top) if i < 10 or g in isr]; mine = [b for b in sb if b['me']]
    if len(F) < 20: raise SystemExit('rhythmic: too few gymnasts, not used')
    one = 1 - me['medal']
    for b in mine: one *= 1 - b['medal']
    last = max(ev.values(), key=lambda e: e['d'])
    json.dump(dict(as_of=str(today), last_event=last, events=ev, worlds=w['id'], now=dict(exp=round(me['medal'] + sum(b['medal'] for b in mine), 4), one=round(1 - one, 4)), solo=mine, solo_board=sb, me=me, board=L, trend=trend,
                   scores=list(sc.values()), n_scores=len(R)), open(os.path.join(HERE, '..', 'radar', 'rhythmic.json'), 'w'), indent=1, ensure_ascii=False)
    print('rhythmic.json: Israel', me['medal'], 'place', me['place'], 'trend', [t['medal'] for t in trend])


if __name__ == '__main__':
    main()
