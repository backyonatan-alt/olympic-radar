"""Download every men's floor score from the FIG results database (gymnastics.sport).

For each men's artistic event with digital results: the event, then for the senior men's
age category the "Floor Exercise" results (qualifying, semifinal where held, final) per gymnast.
Raw answers are kept gzipped in raw/ so a rerun only asks for what is new.
Writes scores.csv: one row per gymnast per round.
"""
import csv, datetime, gzip, json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw')
API = 'https://www.gymnastics.sport/api'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; olympic-radar)'}


def get(path, cache=None, fresh=False):
    if cache and os.path.exists(cache) and not fresh:
        return json.load(gzip.open(cache, 'rt'))
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(API + path, headers=UA), timeout=60) as r:
                d = json.load(r)
            break
        except Exception as e:
            if i == 3: raise
            time.sleep(3 * (i + 1))
    if cache:
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        json.dump(d, gzip.open(cache, 'wt'))
    time.sleep(0.3)
    return d


def main():
    today = datetime.date.today()
    rows = []
    for y in range(2012, today.year + 1):
        recent = y >= today.year - 1
        evs = get(f'/sporteventswithresult/?from={y}-01-01&to={y}-12-31&discipline=2',
                  os.path.join(RAW, f'events_{y}.json.gz'), fresh=recent)['data']
        for e in evs:
            if not e.get('digitalresult') or not any(x['code'] == 'MAG' for x in e.get('disciplines', [])):
                continue
            eid = e['id']
            # events of the last 3 weeks are fetched again, results can arrive late
            start = (e.get('startevent') or f'{y}-01-01')[:10]
            try: fresh = (today - datetime.date.fromisoformat(start)).days < 21
            except ValueError: fresh = recent
            d = os.path.join(RAW, str(eid))
            ac = get(f'/sportevents/{eid}/agecategories/', os.path.join(d, 'ac.json.gz'), fresh)['data']
            for a in ac:
                if a['iddiscipline'] != 2 or 'Senior' not in a['name']:
                    continue
                cats = get(f'/sportevents/{eid}/categories/?idDiscipline=2', os.path.join(d, f'cat{a["id"]}.json.gz'), fresh)['data']
                for c in cats:
                    if c['name'].strip().lower() != 'floor exercise':
                        continue
                    res = get(f'/sportevents/{eid}/results/?ageCategory={a["id"]}&category={c["id"]}',
                              os.path.join(d, f'fx{a["id"]}_{c["id"]}.json.gz'), fresh)['data']
                    for r in res:
                        g = r['gymnasts'][0] if r.get('gymnasts') else {}
                        for rnd in ('qualif', 'semifinal', 'final'):
                            s = r.get('score' + rnd)
                            if s is None: continue
                            rows.append(dict(event=eid, event_name=e.get('title'), start=start,
                                             city=(e.get('city') or {}).get('name', ''),
                                             round=rnd, rank=r.get('rank' + rnd), score=s, gid=g.get('id'),
                                             name=f"{g.get('firstname','')} {g.get('lastname','')}".strip(), nat=r.get('country')))
        print(y, len(rows), file=sys.stderr)
    with open(os.path.join(HERE, 'scores.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print('scores.csv:', len(rows), 'rows')


if __name__ == '__main__':
    main()
