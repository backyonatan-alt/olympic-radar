"""Every men's senior international beach volleyball match since 2009, from the FIVB's public VIS web service
(https://www.fivb.org/VisSDK/VisWebService/: "enables third party applications to access all public data").

Writes matches.csv: one row per match with the four player numbers and the winner. Finished tournaments are asked for once
(done.json), the ones of the last 40 days every time. Only tournaments of the types below.
"""
import csv, datetime, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import unescape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, DONE = os.path.join(HERE, 'matches.csv'), os.path.join(HERE, 'done.json')
UA = {'User-Agent': 'olympic-radar-data/1.0 (https://israelolympicsradar.yonatanback.com) python-urllib'}
SKIP = {'14', '15', '35', '43', '44', '49'}     # youth, national tours, tests
COLS = ['tid', 'code', 'tname', 'type', 'end', 'date', 'round', 'a1', 'a2', 'b1', 'b2', 'na', 'nb', 'fa', 'fb', 'sa', 'sb', 'res']


def ask(x):
    u = 'https://www.fivb.org/vis2009/XmlRequest.asmx?' + urllib.parse.urlencode({'Request': x})
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r: return r.read().decode('utf8')
        except Exception:
            if i == 3: raise
            time.sleep(4 * (i + 1))


def items(tag, x): return [dict((k, unescape(v)) for k, v in re.findall(r'(\w+)="([^"]*)"', m)) for m in re.findall(rf'<{tag} ([^>]*?)/?>', x)]


def tournaments(a, b):
    return items('BeachTournament', ask(f"<Request Type='GetBeachTournamentList' Fields='No Code Name Gender Type StartDateMainDraw EndDateMainDraw Status'><Filter FirstDate='{a}' LastDate='{b}'/></Request>"))


def matches(t):
    f = 'NoInTournament LocalDate TeamAName TeamBName TeamAFederationCode TeamBFederationCode NoPlayerA1 NoPlayerA2 NoPlayerB1 NoPlayerB2 MatchPointsA MatchPointsB ResultType RoundName'
    out = []
    for m in items('BeachMatch', ask(f"<Request Type='GetBeachMatchList' Fields='{f}'><Filter NoTournament='{t['No']}'/></Request>")):
        if not all(m.get(k, '0') not in ('', '0') for k in ('NoPlayerA1', 'NoPlayerA2', 'NoPlayerB1', 'NoPlayerB2')): continue
        if m.get('MatchPointsA', '') == m.get('MatchPointsB', ''): continue
        out.append(dict(zip(COLS, [t['No'], t['Code'], t['Name'], t['Type'], t['EndDateMainDraw'], m['LocalDate'], m.get('RoundName', ''), m['NoPlayerA1'], m['NoPlayerA2'], m['NoPlayerB1'], m['NoPlayerB2'],
                                   m['TeamAName'], m['TeamBName'], m['TeamAFederationCode'], m['TeamBFederationCode'], m['MatchPointsA'], m['MatchPointsB'], m.get('ResultType', '')])))
    return out


def main():
    today = datetime.date.today()
    done = set(json.load(open(DONE))) if os.path.exists(DONE) else set()
    have = list(csv.DictReader(open(OUT, encoding='utf8'))) if os.path.exists(OUT) else []
    T = []
    for y in range(2009 if not done else today.year - 1, today.year + 1): T += tournaments(f'{y}-01-01', f'{y}-12-31')
    T = [t for t in T if t.get('Gender') == '0' and t['Type'] not in SKIP and t.get('EndDateMainDraw', '') and t['EndDateMainDraw'] <= str(today) and t['No'] not in done]
    with ThreadPoolExecutor(3) as ex: new = list(ex.map(matches, T))
    got = {t['No'] for t in T}
    rows = [r for r in have if r['tid'] not in got] + [r for m in new for r in m]
    rows.sort(key=lambda r: (r['date'], int(r['tid'])))
    old = str(today - datetime.timedelta(days=40))
    done |= {t['No'] for t in T if t['EndDateMainDraw'] < old}
    with open(OUT, 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    json.dump(sorted(done, key=int), open(DONE, 'w'))
    print('beach matches:', len(rows), 'tournaments asked:', len(T))


if __name__ == '__main__': main()
