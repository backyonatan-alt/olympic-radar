"""Download senior individual IJF results from 2012 to today from data.ijf.org.

python3 fetch.py            # event lists + contests, skips events already saved
Raw files go to raw/ (gitignored): raw/lists/YYYY.json, raw/events/ID.json.gz (every contest),
raw/results/ID.json.gz (top 8 per weight). Run it again to fill gaps or add new events.
"""
import datetime, gzip, json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw')
API = 'https://data.ijf.org/api/get_json'
PAUSE = 1.5  # seconds between requests

# rank_name -> tier code. Anything else is skipped.
TIERS = {
    'Olympic Games': 'OG', 'World Championships': 'WC', 'Masters': 'MS',
    'Grand Slam': 'GS', 'Grand Prix': 'GP',
    'European Championships': 'CC', 'Asian Championships': 'CC', 'African Championships': 'CC',
    'Panamerica Championships': 'CC', 'Oceanian Championships': 'CC',
    'European Open': 'CO', 'Asian Open': 'CO', 'African Open': 'CO', 'Panamerica Open': 'CO',
    'Oceanian Open': 'CO', 'World Cup': 'CO',
}
SKIP_WORDS = ('congress', 'test event', 'small states', 'ibsa', 'kata', 'team', 'east asian', 'military', 'cadet', 'junior')


def get(params):
    q = urllib.parse.urlencode({f'params[{k}]': v for k, v in params.items()})
    for attempt in range(5):
        try:
            req = urllib.request.Request(f'{API}?{q}', headers={'User-Agent': 'Mozilla/5.0 (data-stories research)', 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except Exception as e:  # network hiccup, back off
            print('  retry', attempt, e, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(params)


def save(p, data):
    """Writes a download gzipped, and only when it changed. No timestamp in the gzip, so the same content
    is the same file and a nightly run that finds nothing new changes nothing."""
    if os.path.exists(p) and gzip.open(p).read() == data:
        return
    with open(p, 'wb') as f, gzip.GzipFile(fileobj=f, mode='wb', mtime=0) as g:
        g.write(data)


def events():
    out = []
    this = datetime.date.today().year
    for y in range(2012, this + 1):
        p = os.path.join(RAW, 'lists', f'{y}.json')
        if not os.path.exists(p) or y >= this - 1:      # this year's list and last year's are read again every run
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(get({'action': 'competition.get_list', 'year': y}))
            time.sleep(PAUSE)
        for c in json.load(open(p)):
            name = c['name'].lower()
            if (c['rank_name'] in TIERS and c['is_teams'] == '0' and 'sen' in (c['ages'] or [])
                    and c['has_results'] != '0' and not any(w in name for w in SKIP_WORDS)):
                out.append(dict(id=c['id_competition'], date=c['date_from'].replace('/', '-'), end=(c.get('date_to') or c['date_from']).replace('/', '-'),
                                name=c['name'].strip(), tier=TIERS[c['rank_name']], rank=c['rank_name'],
                                country=c['country_short'], city=(c.get('city') or '').strip()))
    return out


def main():
    evs = events()
    json.dump(evs, open(os.path.join(HERE, 'events.json'), 'w'), indent=0, ensure_ascii=False)
    print(len(evs), 'events')
    os.makedirs(os.path.join(RAW, 'events'), exist_ok=True)
    # an event of the last three weeks is downloaded again on every run: it may have been fetched while
    # still running, and the IJF corrects results for some days after
    fresh = str(datetime.date.today() - datetime.timedelta(days=21))
    for i, e in enumerate(evs):
        p = os.path.join(RAW, 'events', e['id'] + '.json.gz')
        if os.path.exists(p) and e['date'] < fresh:
            continue
        data = get({'action': 'contest.find', 'id_competition': e['id'], 'id_weight': 0,
                    'order_by': 'cnum', 'limit': 0})
        save(p, data)
        print(i, e['date'], e['tier'], e['name'], len(data) // 1024, 'KB', flush=True)
        time.sleep(PAUSE)
    # final placings (top 8 per weight) for each event
    os.makedirs(os.path.join(RAW, 'results'), exist_ok=True)
    for e in evs:
        p = os.path.join(RAW, 'results', e['id'] + '.json.gz')
        if os.path.exists(p) and e['date'] < fresh:
            continue
        save(p, get({'action': 'competition.results', 'id_competition': e['id']}))
        time.sleep(PAUSE)
    wrl()


def wrl():
    """The official IJF world ranking as it stands today, every weight: wrl.json. Shown on the site next to the
    model's own rating. The API serves only the current list here, so the file is rewritten on every run."""
    d = json.loads(get({'action': 'wrl.by_category', 'category_limit': 400}))
    out = {}
    for c in d['categories'].values():
        for x in c['competitors']:
            out.setdefault(x['weight_name'], []).append(dict(pid=x['id_person'], place=int(x['place']), points=int(x['points']),
                                                             name=f"{x['family_name']} {x['given_name']}", nat=x['country_short']))
    for v in out.values():
        v.sort(key=lambda x: x['place'])
    json.dump(dict(fetched=str(datetime.date.today()), weights=out), open(os.path.join(HERE, 'wrl.json'), 'w'), ensure_ascii=False)
    print('world ranking:', {w: len(v) for w, v in out.items()})


if __name__ == '__main__':
    main()
