"""Checks our copy of the data against the IJF, judoka by judoka. For every Israeli on the site:
  fights   the IJF's own list of the judoka's fights (contest.find by person) against contests.csv, since Paris
  results  the places the official world ranking counts for them against placings.csv
  rank     the official world ranking place and points
Prints one line per judoka and every mismatch. python3 src/la2028/judo/audit.py
"""
import csv, json, os, time
from fetch import get, PAUSE

HERE = os.path.dirname(os.path.abspath(__file__))
SINCE = '2024-07-27'


def main():
    radar = json.load(open(os.path.join(HERE, '..', 'radar', 'data.json')))
    evs = {e['id']: e for e in json.load(open(os.path.join(HERE, 'events.json')))}
    ours = {}
    for r in csv.DictReader(open(os.path.join(HERE, 'contests.csv'))):
        if r['date'] >= SINCE:
            for s in ('winner', 'loser'):
                ours.setdefault(r[s + '_id'], {})[r['fight_id']] = (r['event_id'], s == 'winner')
    plc = {}
    for r in csv.DictReader(open(os.path.join(HERE, 'placings.csv'))):
        plc[(r['person_id'], r['event_id'])] = int(r['place'])
    full = json.loads(get({'action': 'wrl.by_category', 'category_limit': 400}))
    comp = {(x['id_person'], x['weight_name']): x for c in full['categories'].values() for x in c['competitors']}
    bad = 0
    for j in radar['judoka']:
        pid = j['pid']
        feed = json.loads(get({'action': 'contest.find', 'id_person': pid, 'order_by': 'cnum', 'limit': 0}))['contests']
        time.sleep(PAUSE)
        theirs = {}
        for c in feed:
            e = evs.get(c['id_competition'])
            if not e:
                continue
            if e['date'] < SINCE or c['is_finished'] != '1' or not c['id_winner'] or c['id_winner'] == '0':
                continue
            if c.get('id_fight_team'):
                continue
            theirs[c['id_fight']] = (c['id_competition'], c['id_winner'] == pid)
        mine = ours.get(pid, {})
        miss = [k for k in theirs if k not in mine]
        extra = [k for k in mine if k not in theirs]
        diff = [k for k in theirs if k in mine and theirs[k] != mine[k]]
        w = comp.get((pid, j['w']))
        pm = []
        if w:
            for v in (w.get('all_points_comp') or {}).values():
                if v and v.get('place') and v['id_competition'] in evs:
                    got = plc.get((pid, v['id_competition']))
                    if got != int(v['place']) and int(v['place']) <= 7:
                        pm.append((v['name'], v['place'], got))
        ok = not (miss or extra or diff or pm)
        bad += not ok
        print(f"{'OK ' if ok else 'BAD'} {j['en']:22s} {j['w']:5s} fights since Paris: IJF {len(theirs)}, ours {len(mine)}"
              f" | official rank {w['place'] if w else 'not ranked'}, {w['points'] if w else 0} pts | in the model: no. {j['frank']} by country")
        for k in miss: print('    missing from ours:', k, theirs[k], [c['competition_name'] for c in feed if c['id_fight'] == k])
        for k in extra: print('    only in ours:', k, mine[k])
        for k in diff: print('    winner differs:', k)
        for x in pm: print('    place differs:', x)
    print('judoka with a mismatch:', bad)
    return bad


if __name__ == '__main__':
    raise SystemExit(1 if main() else 0)
