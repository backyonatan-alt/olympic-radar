"""Results of the top show jumping competitions since 2014, from the timing company's public result pages (results.hippodata.de, behind
longinestiming.com; robots.txt allows everything).

Keeps five star shows, championships and World Cup finals, and in them only the big classes: fences of 1.50 m and up, Grand Prix, Nations Cups and
championship rounds. Writes results.csv: one row per rider per class. A finished event is read once (done.json); the last 20 days are read again.
"""
import csv, datetime, html, json, os, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, DONE = os.path.join(HERE, 'results.csv'), os.path.join(HERE, 'done.json')
UA = {'User-Agent': 'olympic-radar-data/1.0 (https://israelolympicsradar.yonatanback.com) python-urllib'}
COLS = ['eid', 'event', 'date', 'cls', 'title', 'n', 'place', 'rid', 'name', 'nat', 'hid', 'horse', 'lr']
BIG = re.compile(r'CSI5\*|CSIO5\*|CH-M-S\b|CH-EU-S\b|CSI-W Final|CSIO\b|WEG-S')
SKIP = re.compile(r'young|yh|children|junior|amateur|pony|ponies|dressage|driving|vaulting|eventing|cross|U25|para|endurance|reining', re.I)


def get(u):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r: return r.read().decode('utf8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return ''
            if i == 3: raise
        except Exception:
            if i == 3: raise
        time.sleep(3 * (i + 1))


def txt(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


def classes(idx):
    """(class code, title, is jumping) of every class with a result list."""
    for b in re.split(r'(?=<DIV CLASS="hd_cl_numbers)', idx)[1:]:
        m = re.search(r'resultlist_([^".]+)\.html', b)
        if m: yield m[1], txt(re.split(r'hd_cl_icons', b)[0].split('>', 1)[1].rsplit('<', 1)[0]), b


def wanted(t):
    if SKIP.search(t) or re.search(r'standing|overall|\bteam\b.*(final|classif)', t, re.I): return False
    h = [float(x.replace(',', '.')) for x in re.findall(r'1[.,][2-7]\d?', t)]
    if h: return max(h) >= 1.5
    return bool(re.search(r'grand prix|nations cup|championship|world cup|olympic|qualifier', t, re.I))


def rows(p, eid, ev, day, cls, title):
    L, seen = [], set()
    for m in re.finditer(r'<TD CLASS="hd_startnr[^"]*">(.*?)</TD>(.*?)</TR>', p, re.S):
        r = re.search(r'hd_ridername[^>]*?data-rider-fei-id="(\d+)"[^>]*>(.*?)</TD>', m[2], re.S)
        if not r: continue
        h = re.search(r'hd_horsename[^>]*?data-horse-fei-id="(\w*)"[^>]*>(.*?)</TD>', m[2], re.S); f = re.search(r'hd_flag "?>\s*(\w+)', m[2])
        if (r[1], h[1] if h else '') in seen: continue
        seen.add((r[1], h[1] if h else ''))
        nm = txt(r[2]); lr = re.search(r'LR Rank: (\d+)', nm); pl = re.match(r'\s*(\d+)', txt(m[1]))
        L.append([eid, ev, day, cls, title[:120], 0, pl[1] if pl else '', r[1], re.sub(r'\s*\(LR.*', '', nm), (f[1] if f else '').upper(), h[1] if h else '', txt(h[2]) if h else '', lr[1] if lr else ''])
    for r in L: r[5] = len(L)
    return L if len(L) >= 15 and sum(r[6] != '' for r in L) >= 5 else []


def event(e):
    """All big classes of one show; a show that cannot be read is left for the next run."""
    try: return _event(e)
    except Exception as x: print('jumping: skipped', e['id'], x, file=sys.stderr); return None


def _event(e):
    u = e['event_url'].split('index.html')[0].replace('http://', 'https://'); idx = get(u) or get(u + 'index.html'); out = []
    end = datetime.datetime.strptime(e['end_date'], '%d.%m.%Y').date()
    for c, t, b in classes(idx):
        if wanted(t) and 'ico_dressage' not in b: out += rows(get(f'{u}resultlist_{c}.html'), e['id'], e['name'], str(end), c, t)
    return out


def main(first=2014):
    today = datetime.date.today()
    done = set(json.load(open(DONE))) if os.path.exists(DONE) else set()
    have = list(csv.reader(open(OUT, encoding='utf8')))[1:] if os.path.exists(OUT) else []
    E = []
    for y in range(first if not done else today.year - (today.month < 3), today.year + 1):
        for e in json.loads(get(f'https://results.hippo-server.net/api/jsonGetCalendar.php?year={y}&tz=UTC') or '[]'):
            end = datetime.datetime.strptime(e['end_date'], '%d.%m.%Y').date()
            if e['id'] in done or e.get('canceled') or not e.get('event_url') or datetime.datetime.strptime(e['start_date'], '%d.%m.%Y').date() > today: continue
            if BIG.search(e.get('description') or '') or re.search(r'Global Champions|Nations League|League of Nations', e['name'], re.I): E.append((e, end))
    with ThreadPoolExecutor(6) as ex:
        got = {}
        for (e, end), r in zip(E, ex.map(lambda x: event(x[0]), E)):
            if r is None: continue
            got[str(e['id'])] = r
            if len(got) % 40 == 0: print(len(got), '/', len(E), e['name'], sum(map(len, got.values())), file=sys.stderr, flush=True)
    R = [r for r in have if r[0] not in got] + [r for L in got.values() for r in L]
    R.sort(key=lambda r: (r[2], int(r[0]), r[3], int(r[6] or 999)))
    done |= {e['id'] for e, end in E if (today - end).days > 20 and str(e['id']) in got}
    with open(OUT, 'w', newline='', encoding='utf8') as f: w = csv.writer(f); w.writerow(COLS); w.writerows(R)
    json.dump(sorted(done), open(DONE, 'w'))
    print('jumping rows:', len(R), 'events read:', len(E))


if __name__ == '__main__': main()
