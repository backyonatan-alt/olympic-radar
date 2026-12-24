"""Backtest: medal odds for every gymnast in qualifying at the Worlds and Olympics 2014-2026,
using only scores from before the event (the day before, and 19 months before for the Olympics).
Brier score on 'won a floor medal' against simple baselines."""
import collections, datetime, statistics as st, sys
CAL = []
from age import project
from model import load, Rater, simulate

R = load()
big = {}
for r in R:
    n = r['event_name']
    if ('World Championships' in n and 'FIG Artistic' in n or 'Artistic Gymnastics World Championships' in n or 'Olympiad' in n) and r['d'].year >= 2014:
        big[r['event']] = (r['d'], n)

def run(h=800, pn=1.0, sdn=2.0, lead=1, only=None, show=False, drift=0.0):
    rt = Rater(R, half_life=h, prior_n=pn, sd_n=sdn)
    tot = collections.defaultdict(float); N = 0
    for ev, (d, name) in sorted(big.items(), key=lambda x: x[1][0]):
        if only and only not in name: continue
        rows = [r for r in R if r['event'] == ev]
        field = sorted({(r['gid'], r['nat']) for r in rows if r['round'] == 'qualif'})
        if len(field) < 20: continue
        medal = {r['gid'] for r in rows if r['round'] == 'final' and r['rank'] and int(r['rank']) <= 3}
        day = d - datetime.timedelta(days=lead)
        rat = project(rt.at(day, before_event=ev), day, d)
        p = simulate(field, rat, sims=4000, pm=rt.pm, sd0=rt.sd0, drift=drift)
        flat = 3 / len(field)
        for g, _ in field:
            y = 1.0 if g in medal else 0.0
            tot['model'] += (p[g][0] - y) ** 2; tot['flat'] += (flat - y) ** 2; N += 1
            CAL.append((p[g][0], y))
        if show:
            top = sorted(field, key=lambda x: -p[x[0]][0])[:5]
            print(d, name[:40], 'medals:', ', '.join(rt.info[g][0] for g in medal), '| top odds:', ', '.join(f"{rt.info[g][0].split()[-1]} {p[g][0]:.0%}" for g, _ in top))
    return {k: v / N for k, v in tot.items()}, N

if __name__ == '__main__':
    print(run(show=True)); print('19 months before', run(lead=579, show=True))
