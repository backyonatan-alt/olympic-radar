"""The coming competitions of every sport, for the "Next up" box: writes radar/fixtures.json.

Judo (with the entry lists), floor, rhythmic, windsurfing and beach volleyball come from the federations' own calendars. Cycling, swimming,
athletics and lacrosse have no calendar a script can read, so theirs are typed in fixtures.csv, a source per row: add new ones there.
Only competitions that the sport's model counts are kept.
"""
import csv, datetime, importlib.util, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
AHEAD = 60          # entry lists are read this many days before a competition


def mod(folder, name='fetch'):
    sys.modules.pop('model', None); sys.path.insert(0, os.path.join(HERE, '..', folder))
    s = importlib.util.spec_from_file_location(f'{folder}_{name}', os.path.join(HERE, '..', folder, name + '.py'))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def judo(today):
    J, out = mod('judo'), []
    for y in (today.year, today.year + 1):
        for c in json.loads(J.get({'action': 'competition.get_list', 'year': y})):
            end = (c.get('date_to') or c['date_from']).replace('/', '-')
            if (c['rank_name'] in J.TIERS and c['is_teams'] == '0' and 'sen' in (c['ages'] or []) and end >= str(today)
                    and not any(w in c['name'].lower() for w in J.SKIP_WORDS)):
                out.append(dict(id=c['id_competition'], start=c['date_from'].replace('/', '-'), d=end, name=c['name'].strip(), rank=c['rank_name'],
                                tier=J.TIERS[c['rank_name']], city=(c.get('city') or '').strip()))
        time.sleep(J.PAUSE)
    out.sort(key=lambda e: (e['start'], e['id']))
    for e in out:
        if (datetime.date.fromisoformat(e['start']) - today).days > AHEAD: break
        L = json.loads(J.get({'action': 'competition.competitors', 'id_competition': e['id']})) or {}
        people = [p for g in (L.get('categories') or L).values() for w in g.values() for p in (w.get('persons') or {}).values()] if L else []
        e['entries'] = len(people)
        e['isr'] = sorted(p['id_person'] for p in people if p['country_short'] == 'ISR')
        time.sleep(J.PAUSE)
    return out


def gym(today, code, kinds):
    K, out = mod('floor'), []
    kind = (('world championships', 'wch'), ('world challenge cup', 'wcc'), ('world cup', 'awc'), ('european cup', 'ecu'), ('european championships', 'ech'))
    for e in K.get(f'/sportevents/?from={today}&to={today.year + 1}-12-31')['data']:
        t = e['title'].lower(); k = next((k for w, k in kind if w in t), None)
        if k in kinds and 'junior' not in t and any(x['code'] == code for x in e['disciplines']):
            out.append(dict(id=str(e['id']), start=e['startevent'][:10], d=e['endevent'][:10], kind=k, city=e['city']['name'].title(), title=e['title'].strip()))
    return out


def windsurf(today):
    S, out, n = mod('sailing'), [], 1
    while True:
        L = S.get('regatta', **{'include': 'venue.country,events', 'sort[startDate]': 'desc', 'paginate': 100, 'page': n})['data']
        for x in L:
            if x['endDate'][:10] >= str(today) and S.kind(x['name']) in ('wch', 'og') and any((e.get('boatClass') or {}).get('id') == S.IQFOIL for e in x['events']):
                out.append(dict(id=x['id'], start=x['startDate'][:10], d=x['endDate'][:10], kind=S.kind(x['name']), city=re.split(',|/', (x.get('venue') or {}).get('name') or '')[0].strip(), title=x['name']))
        if not L or L[-1]['startDate'][:10] < str(today - datetime.timedelta(days=20)): return out
        n += 1


def beach(today):
    B, out = mod('beach'), []
    kinds = {'4': 'wch', '7': 'ech', '51': 'elite'}; name = {'4': ('אליפות העולם {y}', 'World Championships {y}'), '7': ('אליפות אירופה {y}', 'European Championships {y}')}
    lab = mod('beach', 'beach_data').label
    for t in B.tournaments(str(today), f'{today.year + 1}-12-31'):
        k, end = kinds.get(t['Type']), t.get('EndDateMainDraw') or ''
        if t.get('Gender') == '0' and k and end >= str(today):
            c = t['Name'].replace(' - ', ' ').strip()
            out.append(dict(id=t['No'], start=t['StartDateMainDraw'], d=end, kind=k, city='', title=c, label=dict(zip(('he', 'en'), (x.format(y=end[:4]) for x in name[t['Type']]))) if t['Type'] in name else lab(c, 'elite', end)))
    return out


def main():
    t = datetime.date.today()
    out = dict(judo=judo(t), floor=gym(t, 'MAG', ('awc', 'wcc', 'ech', 'wch')), rhythmic=gym(t, 'RGG', ('awc', 'wcc', 'ecu', 'ech', 'wch')), windsurfing=windsurf(t), beach=beach(t))
    for r in csv.DictReader(open(os.path.join(HERE, 'fixtures.csv'), encoding='utf8')):
        if r['end'] >= str(t): out.setdefault(r['sport'], []).append(dict(id=r['kind'] + r['start'], start=r['start'], d=r['end'], kind=r['kind'], city=r['city'], title=''))
    for L in out.values(): L.sort(key=lambda e: (e['start'], e['id']))
    if not out['judo'] or not out['floor']: raise SystemExit('the calendars came back empty, not used')
    json.dump(out, open(os.path.join(HERE, 'fixtures.json'), 'w'), indent=1, ensure_ascii=False)
    print('fixtures.json', {k: len(v) for k, v in out.items()}, [(e['name'], e.get('entries'), e.get('isr')) for e in out['judo'] if 'entries' in e])


if __name__ == '__main__':
    main()
