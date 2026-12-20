"""Turn the raw IJF downloads into tidy CSVs.

python3 tidy.py  ->  contests.csv (one row per finished fight), placings.csv (top 8 per weight)
"""
import csv, gzip, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw')
WOMEN = {'-48', '-52', '-57', '-63', '-70', '-78', '+78'}
MEN = {'-60', '-66', '-73', '-81', '-90', '-100', '+100'}


def load(kind, eid):
    p = os.path.join(RAW, kind, eid + '.json.gz')
    if not os.path.exists(p):
        return None
    b = gzip.open(p).read()
    return json.loads(b) if b.strip() else None


def sex(w):
    return 'W' if w in WOMEN else 'M' if w in MEN else ''


def main():
    evs = json.load(open(os.path.join(HERE, 'events.json')))
    evs.sort(key=lambda e: (e['date'], e['id']))
    cols = ['date', 'event_id', 'event', 'tier', 'sex', 'weight', 'round', 'fight_id', 'golden_score',
            'winner_id', 'winner', 'winner_nat', 'loser_id', 'loser', 'loser_nat']
    n = skipped = 0
    with open(os.path.join(HERE, 'contests.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(cols)
        for e in evs:
            d = load('events', e['id'])
            if not d:
                continue
            for c in d.get('contests') or []:
                wt = (c.get('weight') or '').strip()
                b, wh, win = c['id_person_blue'], c['id_person_white'], c['id_winner']
                if (c.get('is_finished') != '1' or c.get('bye') not in ('0', None) or not sex(wt)
                        or not b or not wh or b == '0' or wh == '0' or win not in (b, wh)):
                    skipped += 1
                    continue
                side = 'blue' if win == b else 'white'
                other = 'white' if side == 'blue' else 'blue'
                w.writerow([e['date'], e['id'], e['name'], e['tier'], sex(wt), wt, c.get('round_name') or '',
                            c['id_fight'], c.get('gs') or '0',
                            win, c['person_' + side], c['country_short_' + side],
                            c['id_person_' + other], c['person_' + other], c['country_short_' + other]])
                n += 1
    print(n, 'fights,', skipped, 'skipped (unfinished, byes, no winner, odd weights)')

    m = 0
    with open(os.path.join(HERE, 'placings.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['date', 'event_id', 'event', 'tier', 'sex', 'weight', 'place', 'person_id', 'name', 'nat'])
        for e in evs:
            d = load('results', e['id'])
            if not d or not isinstance(d.get('by_categories'), dict):
                continue
            for g in d['by_categories'].values():
                for cat in g.values():
                    wt = cat['category']
                    for p in cat['persons']:
                        w.writerow([e['date'], e['id'], e['name'], e['tier'], sex(wt), wt, p['place'], p['id_person'],
                                    f"{p['family_name']} {p['given_name']}", p['country_short']])
                        m += 1
    print(m, 'placings')


if __name__ == '__main__':
    main()
