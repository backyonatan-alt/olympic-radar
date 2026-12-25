"""Data for Olympic Radar, the live judo site. Reads the judo engine in ../judo and writes data.json:

  now      Israel's expected judo medals and the chance of at least one, as of the last event
  trend    the same figure after Paris and after every event an Israeli fought in since
  judoka   every Israeli in the top 40 of a weight: odds now and after each event, every fight with rating
           points won or lost, the line of the 8th best in the weight, results, rivals with head to head
  events   every event since Paris with an Israeli in it: who fought, points, odds before and after
  weights  who is in the running per weight (the 16 best chances, one per nation)

Snapshots are cached in cache.json by event, so a nightly run only simulates new events.
python3 src/la2028/radar/radar_data.py
"""
import csv, hashlib, json, os, sys
from multiprocessing import Pool
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
J = os.path.join(HERE, '..', 'judo')
sys.path.insert(0, J)
from elo import PARAMS, TIER_W, Ratings, load
from backtest import WEIGHTS, entrants
from age import LA, SETTINGS, age, play, project, shift
from attend import FIT, candidates
from odds import ACTIVE_MONTHS, SIMS

PARIS = '2653'
SINCE = date(2024, 8, 1)
HIST_SIMS = 6000
TOP = 40          # an Israeli is tracked while in the model's top 40 of a weight, or the official top 40 today
WRL = json.load(open(os.path.join(J, 'wrl.json')))          # the official IJF world ranking, from fetch.py
OFF = {w: {x['pid']: x for x in v} for w, v in WRL['weights'].items()}
ALSO = {w: sorted(x['pid'] for x in v if x['nat'] == 'ISR' and x['place'] <= TOP) for w, v in WRL['weights'].items()}
HE = {'ASHPIZ Izhak': 'יצחק אשפיז', 'PRIMO Gefen': 'גפן פרימו', 'SHEMESH Inbal': 'ענבל שמש', 'PRIMO Kerem': 'כרם פרימו',
      'SHARIR Gili': 'גילי שריר', 'GOSHEN Maya': 'מאיה גושן', 'LANIR Inbar': 'ענבר לניר', 'HERSHKO Raz': 'רז הרשקו',
      'MISHINER Yuli Alma': 'יולי עלמה מישינר', 'ELBAZ Yehonatan': 'יהונתן אלבז', 'SIMIN Iosif': 'יוסף סימין', 'PALTCHIK Peter': 'פיטר פלצ׳יק', 'SHMAILOV Baruch': 'ברוך שמאילוב',
      'BUTBUL Tohar': 'טוהר בוטבול', 'MUKI Sagi': 'שגיא מוקי', 'MALCA Tamar': 'תמר מלכה',
      'NELSON LEVY Timna': 'תמנע נלסון לוי', 'WOLCZAK Yam': 'ים וולצ׳ק', 'KOKOLAYEV Matan': 'מתן קוקולייב'}
SLUG = {'PRIMO Kerem': 'kerem-primo', 'PRIMO Gefen': 'gefen-primo', 'NELSON LEVY Timna': 'nelson-levy'}


def en_name(n):
    """IJF writes FAMILY Given. Everyday order, title case."""
    fam = [x for x in n.split() if x.isupper() and len(x) > 1]
    giv = [x for x in n.split() if x not in fam]
    return ' '.join(giv + [x.title() if '-' not in x else '-'.join(y.title() for y in x.split('-')) for x in fam]) or n


def slug(n):
    return SLUG.get(n) or ''.join(c for c in n.split()[0].lower() if c.isalpha())


def one_run(a):
    field, sims, on, n = a
    return play(field, sims, on, size=n)


def snapshot(R, on, NW, sims):
    """Israel's judo outlook on a date. Who goes is drawn in every run (attend.py). per is Israel's medal chance in a weight,
    whoever is there. Israel's best in a weight gets their own chance; any other Israeli in the top 40 gets the chance they
    would have as Israel's first choice."""
    per, indiv, jobs, info = {}, {}, [], []
    for w in WEIGHTS:
        act = sorted(((R.get(p, w, on), p) for (p, ww) in R.r if ww == w and R.months_idle((p, w), on) <= ACTIVE_MONTHS), reverse=True)
        il = [(p, r, i + 1) for i, (r, p) in enumerate(act) if R.nat[p] == 'ISR' and (i < TOP or p in ALSO[w])]
        if not il:
            continue
        il.sort(key=lambda x: -project(x[0], x[1], on))         # the entry is the Israeli expected to be best at the Games
        at = sorted(((project(p, r, on), p) for r, p in act), reverse=True); idle = lambda p: R.months_idle((p, w), on)
        for k, (p, now, rank) in enumerate(il):
            f = candidates([x for x in at if k == 0 or x[1] == p or R.nat[x[1]] != 'ISR'], R.nat, idle, (LA - on).days, p)
            jobs.append((f, sims, on, NW[w])); info.append((w, k, p, now, rank, len({R.nat[q] for rr, q in act if rr > now and R.nat[q] != 'ISR'})))
    for (w, k, p, now, rank, above), (f, *_), s in zip(info, jobs, POOL.map(one_run, jobs, 1)):
        indiv[p] = dict(w=w, medal=round(s[p][3], 4), gold=round(s[p][0], 4), rating=round(now), rank=rank, no1=k == 0, frank=above + 1, go=round(next(x[2] for x in f if x[0] == p), 3))
        if k == 0:
            per[w] = [p, round(sum(s[x[0]][3] for x in f if x[3] == 'ISR'), 4)]
    exp = sum(v[1] for v in per.values())
    none = 1.0
    for v in per.values():
        none *= 1 - v[1]
    return dict(exp=round(exp, 3), one=round(1 - none, 4), per=per, indiv=indiv)


def main():
    global POOL
    POOL = Pool()
    rows = load()
    today = rows[-1]['d']
    EV = {e['id']: e for e in json.load(open(os.path.join(J, 'events.json')))}
    NW = {w: len(v) for w, v in entrants(rows, PARIS).items()}
    key = hashlib.md5(json.dumps([PARAMS, TIER_W, SETTINGS, sorted(FIT.items()), HIST_SIMS, SIMS, TOP, NW, ALSO], sort_keys=True).encode()).hexdigest()[:10]
    cpath = os.path.join(HERE, 'cache.json')
    cache = json.load(open(cpath)) if os.path.exists(cpath) else {}
    if cache.get('key') != key:
        cache = {'key': key, 'snaps': {}}

    # event blocks in order
    blocks, cur = [], None
    for r in rows:
        if cur is None or cur[0] != r['event_id']:
            cur = [r['event_id'], []]; blocks.append(cur)
        cur[1].append(r)
    last_isr = max(i for i, (eid, rs) in enumerate(blocks) if any('ISR' in (r['winner_nat'], r['loser_nat']) for r in rs))

    R = Ratings()
    name_of = {}
    fights = defaultdict(list)     # pid -> every fight with rating before and after
    seed8 = defaultdict(dict)      # weight -> {month: rating of the 8th best}
    events, trend = [], []
    month = None

    def snap(tag, on, sims):
        if tag not in cache['snaps']:
            cache['snaps'][tag] = snapshot(R, on, NW, sims)
        return cache['snaps'][tag]

    for bi, (eid, rs) in enumerate(blocks):
        on = rs[0]['d']
        if on >= date(2021, 1, 1) and (on.year, on.month) != month:
            month = (on.year, on.month)
            for w in WEIGHTS:
                act = sorted((R.get(p, w, on) for (p, ww) in R.r if ww == w and R.months_idle((p, w), on) <= ACTIVE_MONTHS), reverse=True)
                if len(act) >= 8:
                    seed8[w][f'{on.year}-{on.month:02d}'] = round(act[7])
        has_isr = any('ISR' in (r['winner_nat'], r['loser_nat']) for r in rs)
        track = has_isr and on >= SINCE
        before = snap('b' + eid, on, HIST_SIMS) if track else None
        for r in rs:
            w = r['weight']
            isr = [s for s in ('winner', 'loser') if r[s + '_nat'] == 'ISR']
            pre = {s: R.get(r[s + '_id'], w, on) for s in isr}
            R.fight(r)
            for s in isr:
                o = 'loser' if s == 'winner' else 'winner'
                pid = r[s + '_id']
                name_of[pid] = r[s]
                fights[pid].append(dict(d=r['date'], e=eid, w=w, rd=r['round'], opp=r[o], nat=r[o + '_nat'], oid=r[o + '_id'],
                                        won=int(s == 'winner'), r0=round(pre[s]), r1=round(R.r[(pid, w)])))
        if eid == PARIS:
            s = snap('paris', on, HIST_SIMS)
            trend.append(dict(d=EV[eid].get('end') or r['date'], e=eid, exp=s['exp'], one=s['one']))
        if track:
            after = snap('a' + eid + ('!' if bi == last_isr else ''), on, SIMS if bi == last_isr else HIST_SIMS)
            events.append(dict(id=eid, before=before, after=after))
            trend.append(dict(d=EV[eid].get('end') or rs[0]['date'], e=eid, exp=after['exp'], one=after['one']))
    json.dump(cache, open(cpath, 'w'))

    now = events[-1]['after']
    odds = json.load(open(os.path.join(J, 'odds.json')))
    plc = defaultdict(list)
    place_at = {}
    for r in csv.DictReader(open(os.path.join(J, 'placings.csv'))):
        if r['nat'] == 'ISR':
            plc[r['person_id']].append([r['date'], r['event_id'], r['weight'], int(r['place'])])
            place_at[(r['person_id'], r['event_id'])] = int(r['place'])

    def ev_meta(eid):
        e = EV[eid]
        return dict(id=eid, d=e.get('end') or e['date'], start=e['date'], name=e['name'], tier=e['tier'], rank=e['rank'], city=e.get('city', ''))

    # judoka pages: everyone tracked now
    judoka = []
    for pid, a in sorted(now['indiv'].items(), key=lambda kv: -kv[1]['medal']):
        n = name_of[pid]; w = a['w']
        fl = fights[pid]
        field = sorted(odds['weights'][w], key=lambda x: -x['medal'])
        top = field[:12]
        if all(x['pid'] != pid for x in top):
            top = top[:11] + [dict(pid=pid, name=n, nat='ISR', rating=a['rating'], medal=a['medal'], gold=a['gold'])]
            top.sort(key=lambda x: -x['medal'])
        h2h = {}
        for f in fl:
            h = h2h.setdefault(f['oid'], [0, 0]); h[0 if f['won'] else 1] += 1
        par = cache['snaps']['paris']['indiv'].get(pid)
        oh = ([dict(d=trend[0]['d'], e=PARIS, medal=par['medal'], gold=par['gold'])] if par and par['w'] == w else []) + [dict(d=EV[e['id']].get('end') or EV[e['id']]['date'], e=e['id'], medal=e['after']['indiv'][pid]['medal'], gold=e['after']['indiv'][pid]['gold'])
              for e in events if pid in e['after']['indiv'] and e['after']['indiv'][pid]['w'] == w]
        since = [f for f in fl if f['d'] >= '2024-08-15']
        off = OFF[w].get(pid)
        judoka.append(dict(pid=pid, slug=slug(n), name=n, en=en_name(n), he=HE.get(n, en_name(n)), sex=R.sex[pid], w=w,
                           rating=a['rating'], rank=a['rank'], frank=a['frank'], age=int(age(pid, today) or 0) or None, age_pts=round(shift(pid, today)), wrl=off['place'] if off else None,
                           wrl_points=off['points'] if off else None, no1=a['no1'], go=a['go'], medal=a['medal'], gold=a['gold'],
                           record=[sum(f['won'] for f in since), len(since)],
                           odds_hist=oh, fights=[f for f in fl if f['w'] == w][-60:],
                           seed8=[[m, v] for m, v in sorted(seed8[w].items())],
                           placings=sorted(plc[pid], reverse=True)[:30],
                           rivals=[dict(name=en_name(x['name']), nat=x['nat'], rating=x['rating'], medal=x['medal'],
                                        wrl=OFF[w].get(x['pid'], {}).get('place'), me=x['pid'] == pid, h2h=h2h.get(x['pid'])) for x in top]))
    tracked = {j['pid'] for j in judoka}

    # event pages
    ev_out = []
    for e in events:
        eid = e['id']
        people = defaultdict(list)
        for pid, fl in fights.items():
            for f in fl:
                if f['e'] == eid:
                    people[pid].append(f)
        ppl = []
        for pid, fl in people.items():
            b, a = e['before']['indiv'].get(pid), e['after']['indiv'].get(pid)
            n = name_of[pid]
            ppl.append(dict(pid=pid, slug=slug(n) if pid in tracked else None, en=en_name(n), he=HE.get(n, en_name(n)), w=fl[0]['w'],
                            place=place_at.get((pid, eid)), r0=fl[0]['r0'], r1=fl[-1]['r1'],
                            m0=b['medal'] if b else None, m1=a['medal'] if a else None,
                            fights=[dict(rd=f['rd'], opp=en_name(f['opp']), nat=f['nat'], won=f['won'], pts=f['r1'] - f['r0']) for f in fl]))
        ppl.sort(key=lambda p: (-(p['m1'] or 0), p['place'] or 99, -p['r1']))
        ev_out.append(dict(ev_meta(eid), exp0=e['before']['exp'], exp1=e['after']['exp'], one0=e['before']['one'],
                           one1=e['after']['one'], people=ppl))

    weights = {w: [dict(name=en_name(x['name']), nat=x['nat'], rating=x['rating'], medal=x['medal'], gold=x['gold'],
                        wrl=OFF[w].get(x['pid'], {}).get('place'), slug=slug(x['name']) if x['pid'] in tracked else None, he=HE.get(x['name']))
                   for x in sorted(odds['weights'][w], key=lambda x: -x['medal'])[:16]] for w in WEIGHTS}
    out = dict(as_of=max(str(today), EV[events[-1]['id']].get('end') or ''), wrl_date=WRL['fetched'], n_fights=len(rows), n_events=len(blocks), k=PARAMS['k'], sims=SIMS, last_event=ev_meta(events[-1]['id']),
               now=dict(exp=now['exp'], one=now['one'], ps=[v[1] for v in now['per'].values()]), paris=dict(exp=trend[0]['exp'], one=trend[0]['one']),
               trend=trend, judoka=judoka, events=ev_out, weights=weights,
               event_names={e['id']: ev_meta(e['id']) for e in events} | {PARIS: ev_meta(PARIS)},
               all_events={eid: ev_meta(eid) for j in judoka for eid in {f['e'] for f in j['fights']} | {p[1] for p in j['placings']} if eid in EV})
    json.dump(out, open(os.path.join(HERE, 'data.json'), 'w'), ensure_ascii=False)
    print('as of', today, '| now', now['exp'], now['one'], '| paris', trend[0]['exp'], '| events', len(ev_out), '| judoka',
          [(j['en'], j['medal']) for j in judoka])


if __name__ == '__main__':
    main()
