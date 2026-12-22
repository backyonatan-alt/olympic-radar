"""New windsurfing results, from the World Sailing ranking feed that sailing.org shows (datafeed.sailing.org, open to robots).

Every ranking lists each sailor's results of the last two years. This keeps the places at the iQFOiL Worlds, the Europeans and
the Olympics in data/ws_results.csv. Results stay there after they leave the ranking. A ranking already read is not read again.
Only the name, the country and the place are kept.
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
API = 'https://datafeed.sailing.org/stats/api/'
UA = {'User-Agent': 'olympic-radar-data/1.0 (+https://israelolympicsradar.yonatanback.com)'}
IQFOIL = '97f58788-3109-408a-a3c3-9addf8a145a1'
OUT, SEEN = os.path.join(HERE, 'data', 'ws_results.csv'), os.path.join(HERE, 'data', 'ws_seen.json')
COLS = ['date', 'kind', 'gender', 'rank', 'fleet', 'nation', 'name', 'regatta']


def get(url, **q):
    url = url if url.startswith('http') else API + url + '?' + urllib.parse.urlencode(q)
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r: return json.load(r)
        except Exception:
            if i == 3: raise
            time.sleep(4 * (i + 1))


def kind(name):
    n = name.lower()
    if re.search(r'youth|junior|u ?\d\d|under|master|open|game|cup|qualif', n) and 'olympic games' not in n: return None
    return 'og' if 'olympic games' in n else 'ech' if 'european champ' in n else 'wch' if 'world' in n and 'champ' in n else None


def main(every=False):
    rows = {(r['date'], r['kind'], r['gender'], r['nation'], r['name']): r for r in csv.DictReader(open(OUT, encoding='utf8'))} if os.path.exists(OUT) else {}
    seen = json.load(open(SEEN)) if os.path.exists(SEEN) else []
    refs = get('rankingReference', **{'include': 'boatClass,type', 'filter[boatClass.id]': IQFOIL, 'filter[status]': 'final', 'sort[rankDate]': 'desc', 'paginate': 60})['data']
    last = {}
    for r in sorted(refs, key=lambda r: r['rankDate']): last.setdefault(r['type']['name'], []).append(r)
    for sex, g in (('Women', 'W'), ('Men', 'M')):
        for ref in last[sex] if every else last[sex][-1:]:
            if ref['id'] in seen: continue
            L, n = [], 1
            while True:
                d = get('ranking', **{'filter[rankingReference.id]': ref['id'], 'sort[rankPosition]': 'asc', 'paginate': 100, 'page': n})
                L += [x['rankEventsS3Key'] for x in d['data'] if x['rankEventsS3Key']]
                if n >= d['meta']['last_page']: break
                n += 1
            if len(L) < 40: raise SystemExit(f'windsurfing: the {ref["rankDate"]} ranking has only {len(L)} sailors, not used')
            with ThreadPoolExecutor(4) as pool:
                for s in pool.map(get, L):
                    p = s['skipper']; name = f'{p["first_name"]} {p["last_name"]}'.strip(); nat = (p['world_sailing_id'] or '')[:3]
                    for e in s['events']:
                        k = kind(e['regatta'])
                        if k and e['position']:
                            r = dict(date=e['date'][:10], kind=k, gender=g, rank=e['position'], fleet=e['competitors'], nation=nat, name=name, regatta=e['regatta'])
                            rows[r['date'], k, g, nat, name] = r
            seen.append(ref['id']); print('read', sex, ref['rankDate'], len(L), file=sys.stderr, flush=True)
    R = sorted(rows.values(), key=lambda r: (r['date'], r['kind'], r['gender'], int(r['rank']), r['name']))
    with open(OUT, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(R)
    json.dump(seen, open(SEEN, 'w'))
    print('windsurfing results:', len(R))


if __name__ == '__main__':
    main('--all' in sys.argv)
