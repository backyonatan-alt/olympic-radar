"""The men's marathon at each new World Championships, from the race's Wikipedia page (built on the World Athletics results).

Only asks for a Worlds that has happened and is not in results.csv, or ended in the last 30 days (late corrections, bans).
A page is used only when it has a full, ordered table: at least 40 finishers with times that never go down.
"""
import csv, datetime, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, RACES = os.path.join(HERE, 'results.csv'), os.path.join(HERE, 'races.csv')
UA = {'User-Agent': 'olympic-radar-data/1.0 (https://israelolympicsradar.yonatanback.com) python-urllib'}


def page(title):
    q = urllib.parse.urlencode(dict(action='parse', page=title, prop='text', redirects=1, format='json', formatversion=2, maxlag=5))
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers=UA), timeout=60) as r: return json.load(r).get('parse')
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 5: raise
            time.sleep(min(90, int(e.headers.get('retry-after') or 10) + 5))      # it says how long to wait


def text(c): return re.sub(r'\s+', ' ', re.sub(r'\[ ?[a-z-]+ ?\]', '', html.unescape(re.sub(r'<style.*?</style>|<sup.*?</sup>|<[^>]+>', ' ', c, flags=re.S)))).strip()      # drops the "[ja]" links


def read(p, year):
    """(date, [(name, nation)]) in finishing order, or None when the page has no full result yet."""
    if not p or str(year) not in p['title'] or 'marathon' not in p['title'].lower(): return None
    d = re.search(r'Dates?</th>.*?(\d{1,2}) ([A-Z][a-z]+)', p['text'], flags=re.S)
    for tb in re.findall(r'<table.*?</table>', p['text'], flags=re.S):
        rows = [[text(c) for c in re.findall(r'<t[hd].*?</t[hd]>', r, flags=re.S)] for r in re.findall(r'<tr.*?</tr>', tb, flags=re.S)]
        rows = [r for r in rows if r]
        head = [h.lower() for h in rows[0]] if rows else []
        if 'athlete' not in head or 'time' not in head: continue
        ia, it, i_n = head.index('athlete'), head.index('time'), next((i for i, h in enumerate(head) if h.startswith('nation')), None)
        fin = [r for r in rows[1:] if len(r) > it and re.match(r'\d:\d\d:\d\d', r[it])]
        T = [r[it][:7] for r in fin]
        if i_n is not None and len(fin) >= 40 and T == sorted(T) and d:
            day = datetime.datetime.strptime(f'{d[1]} {d[2]} {year}', '%d %B %Y').date()
            return day, [(r[ia], r[i_n]) for r in fin]
    return None


def main():
    today = datetime.date.today()
    R, D = list(csv.DictReader(open(OUT, encoding='utf8'))), list(csv.DictReader(open(RACES, encoding='utf8')))
    day = {int(r['year']): datetime.date.fromisoformat(r['date']) for r in D}
    for y in range(2027, today.year + 1, 2):
        if y in day and (today - day[y]).days > 30: continue
        got = read(page(f"{y} World Athletics Championships – Men's marathon"), y)
        if not got or got[0] >= today: print(f'marathon: no full result for {y} yet'); continue
        R = [r for r in R if not (int(r['year']) == y and r['kind'] == 'wc')] + [dict(year=y, kind='wc', place=i + 1, name=n, isr=int(nat == 'Israel')) for i, (n, nat) in enumerate(got[1])]
        D = [r for r in D if int(r['year']) != y] + [dict(year=y, kind='wch', date=got[0], city='')]
        for p, L in ((OUT, R), (RACES, D)):
            with open(p, 'w', newline='', encoding='utf8') as f:
                w = csv.DictWriter(f, list(L[0])); w.writeheader(); w.writerows(L)
        print(f'marathon: {y} added, {len(got[1])} finishers')
    print('marathon results:', len(R))


if __name__ == '__main__':
    main()
