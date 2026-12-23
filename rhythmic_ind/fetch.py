"""Every senior individual all-around score in rhythmic gymnastics from the FIG results database. Same source and rules as
rhythmic/fetch.py, and its cached event lists. Writes scores.csv: one row per gymnast per round."""
import csv, datetime, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'floor'))
from fetch import get

RAW, SHARED = os.path.join(HERE, 'raw'), os.path.join(HERE, '..', 'rhythmic', 'raw')


def main():
    today, rows = datetime.date.today(), []
    for y in range(2013, today.year + 1):
        recent = y >= today.year - 1
        for e in get(f'/sporteventswithresult/?from={y}-01-01&to={y}-12-31&discipline=4', os.path.join(SHARED, f'events_{y}.json.gz'), fresh=recent)['data']:
            if not e.get('digitalresult') or 'junior' in (e.get('title') or '').lower(): continue
            eid, start = e['id'], (e.get('startevent') or f'{y}-01-01')[:10]
            try: fresh = (today - datetime.date.fromisoformat(start)).days < 21
            except ValueError: fresh = recent
            d = os.path.join(RAW, str(eid)); s = os.path.join(SHARED, str(eid))
            for a in get(f'/sportevents/{eid}/agecategories/', os.path.join(s, 'ac.json.gz'), fresh)['data'] or []:
                if a['name'] != 'Rhythmic Individual Senior': continue
                for c in get(f'/sportevents/{eid}/categories/?idDiscipline={a["iddiscipline"]}', os.path.join(d, 'cat.json.gz'), fresh)['data'] or []:
                    if c['name'].strip() != 'Individual All-Around': continue
                    for r in get(f'/sportevents/{eid}/results/?ageCategory={a["id"]}&category={c["id"]}', os.path.join(d, 'aa.json.gz'), fresh)['data'] or []:
                        g = (r.get('gymnasts') or [{}])[0]
                        if not g.get('id'): continue
                        for rnd in ('qualif', 'final'):
                            if r.get('score' + rnd) is not None:
                                rows.append(dict(event=eid, event_name=e.get('title'), start=start, end=(e.get('endevent') or start)[:10], city=(e.get('city') or {}).get('name', ''), round=rnd, rank=r.get('rank' + rnd),
                                                 score=r['score' + rnd], gid=g['id'], name=f"{g.get('firstname', '')} {g.get('lastname', '')}".strip(), nat=r.get('country')))
        print(y, len(rows), file=sys.stderr, flush=True)
    with open(os.path.join(HERE, 'scores.csv'), 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print('rhythmic individual scores:', len(rows))


if __name__ == '__main__': main()
