"""Download every men's keirin race from Global Keirin's public databank (globalkeirin.com, WordPress API and race pages).

keirin/races.json keeps every race already read (event, round, finishing order), so a rerun only asks for races
that are new or were changed since. One request at a time, with a pause.
"""
import html, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://globalkeirin.com'
UA = {'User-Agent': 'olympic-radar-data/1.0 (+https://israelolympicsradar.yonatanback.com)'}
MEN = 329                                     # the site's id for men's races
OUT = os.path.join(HERE, 'races.json')


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read().decode('utf8')
            time.sleep(0.35)
            return b
        except Exception:
            if i == 3: raise
            time.sleep(4 * (i + 1))


def pages(kind, extra=''):
    out, n = [], 1
    while True:
        d = json.loads(get(f'{SITE}/wp-json/wp/v2/{kind}?per_page=100&page={n}{extra}'))
        out += d; n += 1
        if len(d) < 100: return out


def read(page):
    """Finishing order of one race page: [place, nation, rider, mark]. The table is in finishing order. Some pages have a
    start number between the place and the nation, so the place is taken from the order, never from that column."""
    rows = []
    for tr in re.findall(r'<tr.*?</tr>', page, flags=re.S):
        c = [html.unescape(re.sub(r'<[^>]+>', ' ', x)).strip() for x in re.findall(r'<td.*?</td>', tr, flags=re.S)]
        c = [re.sub(r'\s+', ' ', x) for x in c]
        nat = next((i for i, x in enumerate(c) if re.fullmatch(r'[A-Z]{3}', x) and i <= 2), None)
        if nat is None or nat + 1 >= len(c): continue
        mark = ' '.join(x for x in c[nat + 2:] if x) or (c[0] if nat and not c[0].isdigit() else '')
        rows.append([len(rows) + 1, c[nat], c[nat + 1], mark])
    return rows


def main():
    have = {r['id']: r for r in json.load(open(OUT))} if os.path.exists(OUT) else {}
    ev = {e['id']: e for e in pages('event')}
    rounds = {r['id']: r['slug'] for r in pages('race_round')}      # r1-2 = first round, race 2
    new = 0
    for r in pages('race', f'&gender={MEN}&_fields=id,modified,link,title,event,race_round'):
        if r['id'] in have and have[r['id']]['modified'] == r['modified'] and have[r['id']]['rows']:
            have[r['id']]['round'] = rounds.get(r['race_round'][0], '') if r['race_round'] else ''
            continue
        path, e = [], ev.get(r['event'][0]) if r['event'] else None
        while e:
            path.insert(0, e['name']); e = ev.get(e['parent'])
        t = html.unescape(r['title']['rendered'])
        d = re.match(r'(\d{4})(\d\d)(\d\d) (.*?) [MF] ', t)
        have[r['id']] = dict(id=r['id'], modified=r['modified'], date='-'.join(d.groups()[:3]) if d else '', city=d.group(4) if d else '', title=t,
                             event=path, round=rounds.get(r['race_round'][0], '') if r['race_round'] else '', rows=read(get(r['link'])))
        new += 1
        if new % 50 == 0: print(new, file=sys.stderr, flush=True)
    R = sorted(have.values(), key=lambda r: (r['date'], r['id']))
    with open(OUT, 'w') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in R) + '\n]\n')
    print('keirin races:', len(R), 'new:', new)


if __name__ == '__main__':
    main()
