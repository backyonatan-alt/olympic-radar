"""Backtest: freeze ratings before Rio 2016, Tokyo 2020 and Paris 2024, predict every entrant's medal odds,
score them, and compare with simpler forecasts.

python3 backtest.py   ->  backtest.json, prints the tables used in REPORT.md
"""
import csv, json, math, os
from collections import defaultdict
from datetime import timedelta

from elo import HERE, Ratings, d, load
from sim import simulate

GAMES = [('Rio 2016', '1339'), ('Tokyo 2020', '2035'), ('Paris 2024', '2653')]
WEIGHTS = ['-60', '-66', '-73', '-81', '-90', '-100', '+100', '-48', '-52', '-57', '-63', '-70', '-78', '+78']
WORLD = os.path.join(HERE, 'worlds_base_rates.json')  # copied from src/medals/israel/world/world.json (PR 21)
SIMS = 20000
# Form noise in the simulation (see sim.py). Tuned on Tokyo only, so Paris stays out of sample.
SIGMA = {'day_before': 80, '19_months': 140}
HORIZON_DAYS = 579  # 19 months: Dec 2026 to LA 2028


def placings():
    P = defaultdict(dict)  # event_id -> {(pid, weight): place}
    for r in csv.DictReader(open(os.path.join(HERE, 'placings.csv'))):
        P[r['event_id']][(r['person_id'], r['weight'])] = int(r['place'])
    return P


def events():
    return {e['id']: e for e in json.load(open(os.path.join(HERE, 'events.json')))}


def entrants(rows, eid):
    E = defaultdict(set)
    for r in rows:
        if r['event_id'] == eid:
            E[r['weight']].update([r['winner_id'], r['loser_id']])
    return E


def worlds_record(rows, P, EV, start, end):
    """(pid, weight) -> list of Worlds places 1-3 for Worlds held between start and end."""
    rec = defaultdict(list)
    for eid, e in EV.items():
        if e['tier'] == 'WC' and start < d(e['date']) < end:
            for (pid, w), pl in P[eid].items():
                if pl <= 3:
                    rec[(pid, w)].append(pl)
    return rec


def worlds_class(places):
    if not places: return 'none'
    if 1 in places: return 'gold'
    if len(places) > 1: return 'multi'
    return 'silver1' if places[0] == 2 else 'bronze1'


def score(preds):
    """preds: list of (p_medal, medal 0/1, p_gold, gold 0/1)."""
    n = len(preds)
    out = {}
    for name, i, j in (('medal', 0, 1), ('gold', 2, 3)):
        brier = sum((p[i] - p[j]) ** 2 for p in preds) / n
        ll = -sum(math.log(max(p[i], 1e-4)) if p[j] else math.log(max(1 - p[i], 1e-4)) for p in preds) / n
        out[name] = dict(brier=round(brier, 4), logloss=round(ll, 4))
    out['n'] = n
    return out


def main():
    rows = load()
    P, EV = placings(), events()
    world = json.load(open(WORLD))['judo']
    games_dates = {eid: d(EV[eid]['date']) for _, eid in GAMES}
    res = {'games': {}, 'calibration': {}}
    pooled = defaultdict(list)
    cal = defaultdict(list)
    prev = None
    out_rates = defaultdict(lambda: [0, 0, 0])  # Worlds class -> [n, medals, golds] from earlier Games only
    for label, eid in GAMES:
        g_date = games_dates[eid]
        E = entrants(rows, eid)
        start = prev or d('2012-08-13')
        rec = worlds_record(rows, P, EV, start, g_date)
        rec19 = worlds_record(rows, P, EV, start, g_date - timedelta(days=HORIZON_DAYS))
        models = {}
        for horizon, before in (('day_before', g_date), ('19_months', g_date - timedelta(days=HORIZON_DAYS))):
            R = Ratings().run(rows, before=before)
            models[horizon] = R
        per = []
        for w in WEIGHTS:
            field = sorted(E[w])
            if not field:
                continue
            sims = {h: simulate([(p, R.get(p, w, g_date)) for p in field], SIMS, seed=WEIGHTS.index(w) + int(eid), sigma=SIGMA[h])
                    for h, R in models.items()}
            N = len(field)
            # Worlds base rates: medalists get the world.json rate; everyone else shares what is left
            cls = {p: worlds_class(rec.get((p, w))) for p in field}

            def base(rates, cls=cls):
                pm, pg = {}, {}
                for p in field:
                    c = cls[p]
                    if c != 'none' and rates.get(c) and rates[c][0]:
                        pm[p], pg[p] = rates[c][1] / rates[c][0], rates[c][2] / rates[c][0]
                rest = [p for p in field if p not in pm]
                lm, lg = max(4 - sum(pm.values()), 0.2), max(1 - sum(pg.values()), 0.05)
                for p in rest:
                    pm[p], pg[p] = lm / len(rest), lg / len(rest)
                return pm, pg

            wr = {k: (v['n'], v['m'], v['g']) for k, v in world.items()}
            bm, bg = base(wr)
            b19m, b19g = base(wr, {p: worlds_class(rec19.get((p, w))) for p in field})
            om, og = base(dict(out_rates)) if out_rates else ({p: 4 / N for p in field}, {p: 1 / N for p in field})
            for p in field:
                pl = P[eid].get((p, w), 99)
                med, gold = int(pl <= 3), int(pl == 1)
                row = dict(games=label, weight=w, pid=p, name=models['day_before'].name.get(p, p),
                           nat=models['day_before'].nat.get(p, ''), place=pl if pl < 99 else '',
                           rating=round(models['day_before'].get(p, w, g_date)), worlds=cls[p],
                           elo=[round(x, 4) for x in sims['day_before'][p]],
                           elo19=[round(x, 4) for x in sims['19_months'][p]],
                           base=[round(bm[p], 4), round(bg[p], 4)], base19=[round(b19m[p], 4), round(b19g[p], 4)], base_oos=[round(om[p], 4), round(og[p], 4)],
                           flat=[4 / N, 1 / N], medal=med, gold=gold)
                per.append(row)
        # update the out-of-sample Worlds rates with this Games, for the next one
        for r in per:
            c = r['worlds']
            out_rates[c][0] += 1; out_rates[c][1] += r['medal']; out_rates[c][2] += r['gold']
        gs = {}
        for m, f in (('Elo, day before', lambda r: (r['elo'][3], r['elo'][0])),
                     ('Elo, 19 months before', lambda r: (r['elo19'][3], r['elo19'][0])),
                     ('Worlds base rates (world.json)', lambda r: tuple(r['base'])),
                     ('Worlds base rates (earlier Games only)', lambda r: tuple(r['base_oos'])),
                     ('Worlds base rates, 19 months before', lambda r: tuple(r['base19'])),
                     ('Flat 4 in N', lambda r: tuple(r['flat']))):
            preds = [(f(r)[0], r['medal'], f(r)[1], r['gold']) for r in per]
            gs[m] = score(preds)
            if label != 'Rio 2016':
                pooled[m] += preds
        for r in per:
            if label != 'Rio 2016':
                cal['elo'].append((r['elo'][3], r['medal']))
                cal['elo19'].append((r['elo19'][3], r['medal']))
                cal['base'].append((r['base'][0], r['medal']))
        res['games'][label] = dict(scores=gs, entrants=per)
        prev = g_date
        print(f'\n{label}: {len(per)} entrants')
        for m, s in gs.items():
            print(f"  {m:42s} medal Brier {s['medal']['brier']:.4f} LL {s['medal']['logloss']:.4f}   gold Brier {s['gold']['brier']:.4f} LL {s['gold']['logloss']:.4f}")
    res['pooled'] = {m: score(p) for m, p in pooled.items()}
    print('\nTokyo + Paris pooled')
    for m, s in res['pooled'].items():
        print(f"  {m:42s} medal Brier {s['medal']['brier']:.4f} LL {s['medal']['logloss']:.4f}   gold Brier {s['gold']['brier']:.4f} LL {s['gold']['logloss']:.4f}")
    bins = [0, .05, .1, .2, .3, .45, .6, 1.01]
    for k, pts in cal.items():
        tab = []
        for lo, hi in zip(bins, bins[1:]):
            b = [(p, y) for p, y in pts if lo <= p < hi]
            if b:
                tab.append(dict(range=f'{lo:.2f}-{min(hi, 1):.2f}', n=len(b), predicted=round(sum(p for p, _ in b) / len(b), 3),
                                actual=round(sum(y for _, y in b) / len(b), 3)))
        res['calibration'][k] = tab
        print('\ncalibration', k)
        for t in tab:
            print(f"  {t['range']}  n={t['n']:3d}  predicted {t['predicted']:.2f}  actual {t['actual']:.2f}")
    json.dump(res, open(os.path.join(HERE, 'backtest.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
