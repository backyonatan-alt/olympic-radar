"""World swimming rankings (50 m pool, best time per swimmer per year) and Olympic finals, from the World Aquatics API.

Writes rankings.csv (top 60 per event and year) and olympics.csv (every Olympic swimmer with a place in the final).
The past does not change, so only this year and last year are read again. Two requests at a time: the API fails under more.
"""
import csv, datetime, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
API = 'https://api.worldaquatics.com/fina/'
FREE, DIST = 'FREESTYLE', {'BACKSTROKE': (50, 100, 200), 'BREASTSTROKE': (50, 100, 200), 'BUTTERFLY': (50, 100, 200), 'MEDLEY': (200, 400)}
EVENTS = [(FREE, d) for d in (50, 100, 200, 400, 800, 1500)] + [(s, d) for s, L in DIST.items() for d in L]
GAMES = {2012: 468, 2016: 262, 2021: 5, 2024: 2943}
YEARS = [2010, 2014, 2019, 2022, 2024, 2025]       # two years before each Games, and every year since Paris
TOP = 60


def get(path, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(API + path, headers={'User-Agent': 'Mozilla/5.0 (compatible; olympic-radar)', 'Accept': 'application/json'}), timeout=90) as r:
                return json.load(r)
        except Exception as e:
            if i == tries - 1: raise
            print('  retry', path[:80], e, file=sys.stderr); time.sleep(4 * (i + 1))


def secs(t): return sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(':'))))


def rankings():
    """Saved after every event. An event that fails keeps its last copy and is tried again on the next run."""
    p, today = os.path.join(HERE, 'rankings.csv'), datetime.date.today()
    T, failed = {}, []
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding='utf8')):
            T.setdefault((int(r['year']), r['sex'], r['stroke'], int(r['dist'])), []).append(r)
    fresh = {today.year, today.year - 1} if today.month == 1 else {today.year}          # the years that still change
    todo = [k for y in YEARS + list(range(2026, today.year + 1)) for g in 'FM' for s, d in EVENTS for k in [(y, g, s, d)] if k not in T or (y in fresh and '--missing' not in sys.argv)]
    def one(k):
        y, g, s, d = k
        q = lambda when, n: get(f'rankings/swimming?gender={g}&distance={d}&stroke={s}&poolConfiguration=LCM&{when}&timesMode=BEST_TIMES&pageSize={TOP}', n)['swimmingWorldRankings']
        try:
            return k, q(f'year={y}&startDate=&endDate=', 2)
        except Exception:
            pass
        try:                                                                            # the big events time out for a whole year: ask by quarter and join
            L = [x for a, b in (('01-01', '03-31'), ('04-01', '06-30'), ('07-01', '09-30'), ('10-01', '12-31')) for x in q(f'year=&startDate={y}-{a}&endDate={y}-{b}', 5)]
        except Exception:
            return k, None
        best = {}
        for x in sorted(L, key=lambda x: secs(x['time'])): best.setdefault(x['personId'], x)
        L = list(best.values())[:TOP]
        for x in L: x['rank'] = 1 + sum(secs(o['time']) < secs(x['time']) for o in L)
        return k, L
    with ThreadPoolExecutor(2) as pool:
        for k, L in pool.map(one, todo):
            if L is None: failed.append(k); continue
            seen, rows = set(), []
            for x in L:
                if x['personId'] in seen: continue
                seen.add(x['personId'])
                rows.append(dict(year=k[0], sex=k[1], stroke=k[2], dist=k[3], rank=x['rank'], pid=x['personId'], name=x['fullName'], nat=x.get('participantCountryCode') or '',
                                 time=x['time'], date=x['resultDate'][:10], meet=(x.get('eventName') or '').strip()))
            if not rows: continue
            T[k] = rows
            with open(p + '.new', 'w', newline='', encoding='utf8') as f:
                w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(r for q in sorted(T) for r in T[q])
            os.replace(p + '.new', p); print(*k, len(rows), file=sys.stderr, flush=True)
    print(f'swimming rankings: {len(todo) - len(failed)} events read, {len(failed)} failed')
    if failed: sys.exit(1)


def olympics():
    p = os.path.join(HERE, 'olympics.csv')
    if os.path.exists(p): return
    rows = []
    for y, cid in GAMES.items():
        for sp in get(f'competitions/{cid}/events')['Sports']:
            if sp['Code'] != 'SW': continue
            for e in sp['DisciplineList']:
                if 'Relay' in e['DisciplineName'] or 'elay' in e['Name']: continue
                for h in get('events/' + e['Id'])['Heats']:
                    if h.get('PhaseName') not in ('Finals', 'Final'): continue
                    for r in h['Results']:
                        rows.append(dict(games=y, event=e['DisciplineName'], rank=r.get('Rank'), pid=r.get('PersonId'), name=r.get('FullName'), nat=r.get('NAT')))
        print(y, len(rows), file=sys.stderr, flush=True)
    with open(p, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
    print('olympic finalists:', len(rows))


if __name__ == '__main__':
    olympics(); rankings()
