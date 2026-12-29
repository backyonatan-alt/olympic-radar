"""Download every senior rhythmic group all-around score from the FIG results database. Same source and rules as floor/fetch.py.
Writes scores.csv: one row per country per round."""
import collections, csv, datetime, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'floor'))
from fetch import get

RAW = os.path.join(HERE, 'raw')


NEUTRAL = 'AIN'
# Neutral groups of spring 2026 whose gymnasts appear nowhere else under a country, by the federation's result id.
# Checked 29 Dec 2026 against Wikipedia's 2026 World Cup series and European Cup pages (AIN1 Belarus, AIN2 Russia) and the Sofia entry list.
PLACED = {394107: 'RUS', 395660: 'RUS', 395191: 'RUS', 399656: 'RUS', 399659: 'BLR'}


def main():
    today, rows, home = datetime.date.today(), [], {}
    for y in range(2013, today.year + 1):
        recent = y >= today.year - 1
        for e in get(f'/sporteventswithresult/?from={y}-01-01&to={y}-12-31&discipline=4', os.path.join(RAW, f'events_{y}.json.gz'), fresh=recent)['data']:
            if not e.get('digitalresult'): continue
            eid, start = e['id'], (e.get('startevent') or f'{y}-01-01')[:10]
            try: fresh = (today - datetime.date.fromisoformat(start)).days < 21
            except ValueError: fresh = recent
            d = os.path.join(RAW, str(eid))
            for a in get(f'/sportevents/{eid}/agecategories/', os.path.join(d, 'ac.json.gz'), fresh)['data'] or []:
                if a['name'] != 'Rhythmic Group Senior': continue
                for c in get(f'/sportevents/{eid}/categories/?idDiscipline={a["iddiscipline"]}', os.path.join(d, 'cat.json.gz'), fresh)['data'] or []:
                    if c['name'].strip() != 'Group All-Around': continue
                    for r in get(f'/sportevents/{eid}/results/?ageCategory={a["id"]}&category={c["id"]}', os.path.join(d, 'aa.json.gz'), fresh)['data'] or []:
                        team = {g['id'] for g in r.get('gymnasts') or []}
                        if r.get('country') != NEUTRAL: home.update(dict.fromkeys(team, r.get('country')))
                        for rnd in ('qualif', 'final'):
                            if r.get('score' + rnd) is not None:
                                rows.append(dict(event=eid, event_name=e.get('title'), start=start, end=(e.get('endevent') or start)[:10], city=(e.get('city') or {}).get('name', ''),
                                                 round=rnd, rank=r.get('rank' + rnd), score=r['score' + rnd], nat=PLACED.get(r.get('id'), r.get('country')), team=team))
        print(y, len(rows), file=sys.stderr, flush=True)
    # groups that competed as neutrals: the country is the one most of the same gymnasts are listed under elsewhere
    for r in rows:
        team = r.pop('team')
        if r['nat'] == NEUTRAL:
            c = collections.Counter(home[g] for g in team if g in home).most_common(1)
            if c and c[0][1] >= 3: r['nat'] = c[0][0]
    with open(os.path.join(HERE, 'scores.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print('rhythmic scores:', len(rows))


if __name__ == '__main__':
    main()
