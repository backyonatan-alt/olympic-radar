"""Floor data for Olympic Radar: writes radar/floor.json.

  now      Israel's expected floor medals (every Israeli in the stand-in field) and Dolgopyat's odds
  board    the stand-in Los Angeles field, best 12 by medal chance
  trend    Dolgopyat's medal chance after Paris and after every floor event since
  scores   Dolgopyat's floor scores since Paris, event by event
"""
import collections, datetime, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from age import age, project, shift
from model import load, Rater, simulate, D
from odds import field_for

OUT = os.path.join(HERE, '..', 'radar', 'floor.json')
PARIS = '17041'
DOLG = '37118'
SIMS, HIST_SIMS = 40000, 8000


def kind(title):
    t = title.lower()
    for k, key in (('olympiad', 'og'), ('world championships', 'wch'), ('apparatus world cup', 'awc'), ('world cup', 'awc'),
                   ('challenge cup', 'wcc'), ('european', 'ech'), ('asian games', 'asg'), ('asian', 'asc'), ('pan american', 'pac'),
                   ('panamerican', 'pac'), ('african', 'afc'), ('university', 'uni'), ('south american', 'sac'), ('suramericanos', 'sag')):
        if k in t: return key
    return 'other'


def main():
    R = load(); rt = Rater(R)
    paris = min(r['d'] for r in R if r['event'] == PARIS)
    evs = {}
    for r in R:
        if r['d'] >= paris: evs.setdefault(r['event'], dict(id=r['event'], d=str(r['d']), title=r['event_name'].strip(), city=r['city'].title(), kind=kind(r['event_name'])))
    order = sorted(evs.values(), key=lambda e: (e['d'], e['id']))
    today = datetime.date.today()

    def odds(day, sims):
        rat = rt.at(day); at_games = project(rat, day)          # rat: today, at_games: with age
        F = field_for(at_games, rt.info, day)
        p = simulate(F, at_games, sims=sims, pm=rt.pm, sd0=rt.sd0)
        return rat, F, p

    # history: the day after Paris, then the day after each event since (all events of one day together)
    trend, seen = [], set()
    days = [(paris + datetime.timedelta(days=4), PARIS)] + [(D(e['d']) + datetime.timedelta(days=4), e['id']) for e in order if e['id'] != PARIS]
    for day, eid in days:
        if day > today: day = today
        if day in seen: trend[-1]['e'] = eid; continue
        seen.add(day)
        rat, F, p = odds(day, HIST_SIMS)
        isr = sum(p[g][0] for g, n in F if n == 'ISR')
        trend.append(dict(d=str(day), e=eid, medal=round(p.get(DOLG, (0,))[0], 4), exp=round(isr, 4)))

    rat, F, p = odds(today, SIMS)
    board = sorted(({'gid': g, 'name': rt.info[g][0], 'nat': n, 'medal': round(p[g][0], 4), 'final': round(p[g][1], 4),
                     'gold': round(p[g][2], 4), 'score': round(rat[g]['mu'], 2), 'n': rat[g]['n']} for g, n in F), key=lambda r: -r['medal'])
    me = next(b for b in board if b['gid'] == DOLG)
    me['place'] = board.index(me) + 1; me['age'] = int(age(DOLG, today)); me['age_pts'] = round(shift(DOLG, today), 3)
    missing = [b['name'] for b in board[:20] if age(b['gid'], today) is None]
    if missing: print('  no birth date in births.csv:', missing)
    exp = sum(b['medal'] for b in board if b['nat'] == 'ISR')
    # one at least: independent enough for one or two Israelis
    none = 1.0
    for b in board:
        if b['nat'] == 'ISR': none *= 1 - b['medal']

    scores = collections.OrderedDict()
    for r in sorted(R, key=lambda r: (r['d'], r['event'])):
        if r['gid'] != DOLG or r['d'] < paris: continue
        s = scores.setdefault(r['event'], dict(e=r['event'], d=str(r['d']), q=None, qr=None, f=None, fr=None))
        if r['round'] == 'qualif': s['q'], s['qr'] = r['score'], int(r['rank']) if r['rank'] else None
        if r['round'] == 'final': s['f'], s['fr'] = r['score'], int(r['rank']) if r['rank'] else None
    last = order[-1]
    json.dump(dict(as_of=str(today), last_event=last, events={e['id']: e for e in order},
                   now=dict(exp=round(exp, 4), one=round(1 - none, 4)), me=me, board=board[:12],
                   trend=trend, scores=list(scores.values()), n_scores=len(R), n_events=len({r['event'] for r in R})),
              open(OUT, 'w'), indent=1, ensure_ascii=False)
    print('floor.json: Israel', round(exp, 2), 'Dolgopyat', me['medal'], 'place', me['place'], 'trend points', len(trend))


if __name__ == '__main__':
    main()
