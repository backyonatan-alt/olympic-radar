"""Rhythmic gymnastics, individual all-around: how strong each gymnast is, from every FIG score, and medal odds.

The same model as the group event (rhythmic/model.py), with a gymnast in place of a country:
log(score) = gymnast + competition + luck, newer competitions counting more, few scores pulled to the average.
A championship qualification adds up a different number of routines than a final, so each round is its own competition.
Olympic field: 24 gymnasts, at most two per country, and a final of ten.
"""
import collections, csv, datetime, importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('rg_group', os.path.join(HERE, '..', 'rhythmic', 'model.py')); G = importlib.util.module_from_spec(_s); _s.loader.exec_module(G)
D, SAME = datetime.date.fromisoformat, G.SAME
SPREAD, DRIFT, FINAL = 0.4, 0.03, 10       # tuned on every Worlds and Olympics since 2015: single scores swing more than medal races do
simulate = G.simulate


def rate(R, day, half=None, ridge=None, spread=None):
    return {g: dict(x, sd=x['sd'] * (spread or SPREAD)) for g, x in G.rate(R, day, half, ridge).items()}


def load():
    R, seen, n = [], set(), collections.Counter()
    for r in csv.DictReader(open(os.path.join(HERE, 'scores.csv'), encoding='utf8')):
        s = float(r['score']); s = s / 1000 if s > 1000 else s
        k = (r['event'], r['round'], r['gid'])
        if s < 5 or 'Junior' in r['event_name'] or k in seen: continue
        seen.add(k); n[k[:2]] += 1
        R.append(dict(ev=r['event'], comp=k[:2], title=r['event_name'].strip(), d=D(r['start']), end=r['end'], city=r['city'].title(), round=r['round'],
                      rank=int(r['rank']) if r['rank'] else None, score=s, nat=r['gid'], name=r['name'], ctry=SAME.get(r['nat'], r['nat'])))
    return sorted((r for r in R if n[r['comp']] >= 6), key=lambda r: r['d'])


def field(R, rat, day, size=24, months=14):
    """Stand-in for the 24 Olympic gymnasts: the strongest who competed in the last 14 months, two per country."""
    last = {}
    for r in R:
        if r['d'] < day: last[r['nat']] = (r['d'], r['ctry'])
    use, F = collections.Counter(), []
    for g in sorted(rat, key=lambda g: -rat[g]['mu']):
        d, c = last[g]
        if (day - d).days > months * 30.4 or rat[g]['n'] < 2 or use[c] >= 2: continue
        use[c] += 1; F.append(g)
        if len(F) == size: break
    return F
