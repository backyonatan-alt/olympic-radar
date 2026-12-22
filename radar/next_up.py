"""The "Next up" box: writes radar/next.json. Local only, the calendars come from fixtures.py.

For the next competition of each sport: who from Israel, their medal odds now, and their odds if they win it. The win goes
through the same model as a real one would, as if it happened today:
  judo         the fights an average winner of that kind of event had in the last two years (how many, and against how strong
               rivals), all won, then the Olympic bracket is run again
  floor        the median qualifying and final score of the winners of that kind of event in the last two years
  rhythmic     the median margin over the field of the winning groups, the same way
  cycling      the races of the winner of the last such event, with Yakovlev first in each
  windsurfing, marathon   a first place at the Worlds of that year
  swimming     none: the model reads the season's times, not places
"""
import collections, datetime, json, math, os, statistics as st, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
TWO = datetime.timedelta(days=730)
today = datetime.date.today()
D = datetime.date.fromisoformat
rd = lambda f: json.load(open(os.path.join(HERE, f)))


def judo(ev):
    sys.path.insert(0, os.path.join(ROOT, 'judo'))
    from radar_data import ACTIVE_MONTHS, PARIS, SIMS, Ratings, entrants, load, snapshot
    from elo import TIER_W, p_win
    rows = load(); on = rows[-1]['d']
    NW = {w: len(v) for w, v in entrants(rows, PARIS).items()}
    R, run, runs = Ratings(), collections.defaultdict(list), []
    tier = ev['tier'] if ev['tier'] != 'OG' else 'WC'
    for r in rows:
        w = r['weight']; k = (r['event_id'], w)
        if r['tier'] == tier and on - r['d'] < TWO:
            run[k, r['winner_id']].append(R.get(r['loser_id'], w, r['d']))
            if r['round'] == 'Final':
                act = sorted((R.get(p, w, r['d']) for (p, ww) in R.r if ww == w and R.months_idle((p, w), r['d']) <= ACTIVE_MONTHS), reverse=True)
                runs.append([x - act[7] for x in run[k, r['winner_id']]])
        R.fight(r)
    n = round(st.mean(len(x) for x in runs))
    full = [x for x in runs if len(x) >= n]
    path = [st.mean(x[i - n] for x in full) for i in range(n)]               # rivals against the 8th best of the weight, first fight to final
    print('judo: a', tier, 'win is', n, 'fights, rivals', [round(x) for x in path], 'from', len(runs), 'winners', file=sys.stderr)
    J = rd('data.json')['judoka']; ent = set(ev.get('isr') or [])
    who = [j for j in J if j['pid'] in ent] if ent else [j for j in J if j['no1']]
    out = []
    for j in who[:8]:
        w, pid = j['w'], j['pid']; key = (pid, w); keep = R.r[key]
        act = sorted((R.get(p, w, on) for (p, ww) in R.r if ww == w and R.months_idle((p, w), on) <= ACTIVE_MONTHS), reverse=True)
        a = keep
        for x in path: a += R.p['k'] * TIER_W[ev['tier']] * (1 - p_win(a, act[7] + x))
        R.r[key] = a
        out.append(dict(pid=pid, slug=j['slug'], en=j['en'], he=j['he'], w=w, now=j['medal'], win=snapshot(R, on, NW, SIMS, [w])['indiv'][pid]['medal']))
        R.r[key] = keep
    return out


def floor(ev):
    sys.path.insert(0, os.path.join(ROOT, 'floor'))
    from floor_data import DOLG, SIMS, field_for, kind
    from model import Rater, load, simulate
    R = load(); base = Rater(R)
    top = [r for r in base.R if r['rank'] == '1' and kind(r['event_name']) == ev['kind'] and today - r['d'] < TWO]
    s = {q: st.median(r['score'] for r in top if (r['round'] == 'final') == q) for q in (False, True)}
    print('floor: a win is', s, 'from', len(top), file=sys.stderr)
    me = next(r for r in R if r['gid'] == DOLG)
    R += [dict(me, event='next', event_name='next', d=today - datetime.timedelta(days=1), cy=base.R[-1]['cy'], round='final' if q else 'qualif', score=x) for q, x in s.items()]
    rt = Rater(R); rat = rt.at(today); F = field_for(rat, rt.info, today)
    return [dict(now=rd('floor.json')['me']['medal'], win=round(simulate(F, rat, sims=SIMS, pm=rt.pm, sd0=rt.sd0)[DOLG][0], 4))]


def rhythmic(ev):
    sys.path.insert(0, os.path.join(ROOT, 'rhythmic'))
    from model import HALF, RIDGE, SD_N, field, load, rate, simulate
    from rhythmic_data import kind
    R = load(); rat = rate(R, today); by = collections.defaultdict(list)
    for r in R:
        if kind(r['title']) == ev['kind'] and today - r['d'] < TWO: by[r['comp']].append(r)
    # how strong the winning performance was: its margin over the field, on the scale of the ratings
    x = st.median(math.log(max(r['score'] for r in L)) - st.mean(math.log(r['score']) - rat[r['nat']]['mu'] for r in L) for L in by.values())
    w = sum(0.5 ** ((today - r['d']).days / HALF) for r in R if r['nat'] == 'ISR' and (today - r['d']).days < 5 * HALF)
    me = rat['ISR']; mu = (me['mu'] * (w + RIDGE) + x) / (w + RIDGE + 1)
    print('rhythmic: a win is', round(x, 3), 'Israel', round(me['mu'], 3), '->', round(mu, 3), 'from', len(by), file=sys.stderr)
    rat['ISR'] = dict(me, mu=mu, sd=math.sqrt((me['sd'] ** 2 * (w + SD_N) + (x - mu) ** 2) / (w + SD_N + 1)))
    return [dict(now=rd('rhythmic.json')['me']['medal'], win=round(simulate(field(rat), rat, 40000)['ISR'][0], 4))]


def cycling(ev):
    sys.path.insert(0, os.path.join(ROOT, 'keirin'))
    from keirin_data import DRIFT, ME, kind
    from model import field, load, rate, simulate
    R = [r for r in load() if r['d'] <= today]
    last = [r for r in R if kind(r['ev']) == ev['kind'] and r['round'] == 'final'][-1]
    champ = last['ok'][0][0]; add = []
    for r in R:
        if r['ev'] == last['ev'] and any(n == champ for n, _ in r['ok']):
            rest = [x for x in r['ok'] if x[0] not in (champ, ME)]
            add.append(dict(r, d=today - datetime.timedelta(days=1), ok=[(ME, 'ISR')] + rest, bad=[], q={n for n, _ in rest}))     # q: the order behind him says nothing
    print('cycling: a win is', len(add), 'races from', last['ev'], file=sys.stderr)
    R += add; rat = rate(R, today); F = field(R, rat, today)
    return [dict(now=rd('keirin.json')['me']['medal'], win=round(simulate(F, rat, 40000, DRIFT)[ME][0], 4))]


def windsurfing(ev):
    sys.path.insert(0, os.path.join(ROOT, 'sailing'))
    from model import fit, form, key, load, prob, starters
    y = int(ev['d'][:4]); R = load(); S = starters(R, max(1, 2028 - y)); c = fit([s[2] for s in S], [s[4] for s in S])
    return [dict(en=s['en'], he=s['he'], g=s['g'], now=s['medal'],
                 win=round(prob(c, form(R + [(y, 'wch', s['g'], 1, key(s['en']), 'ISR', s['en'])], key(s['en']), 'ISR', s['g'], y)[0]), 4)) for s in rd('sail.json')['sailors']]


def marathon(ev):
    sys.path.insert(0, os.path.join(ROOT, 'marathon'))
    from model import fit, form, key, load, prob, starters
    y = int(ev['d'][:4]); R = load(); S = starters(R, max(1, 2028 - y)); c = fit([s[1] for s in S], [s[3] for s in S])
    return [dict(en=s['en'], he=s['he'], now=s['medal'], win=round(prob(c, form(R + [(y, 'wch', 1, key(s['en']), s['en'], True)], key(s['en']), y)[0]), 4)) for s in rd('marathon.json')['people']]


def swimming(ev): return []


def pick(sport, L):
    """The next one. In judo a small Open only counts when Israelis are entered in it."""
    L = [e for e in L if e['d'] >= str(today)]
    return next((e for e in L if sport != 'judo' or e.get('isr') or e['tier'] != 'CO'), None)


if __name__ == '__main__':
    if len(sys.argv) > 1:                      # one sport, in its own process: every sport has its own model.py
        ev = json.loads(sys.argv[2]); print(json.dumps(globals()[sys.argv[1]](ev), ensure_ascii=False)); sys.exit()
    out = {}
    for k, L in rd('fixtures.json').items():
        e = pick(k, L)
        if e: out[k] = dict(e, people=json.loads(subprocess.run([sys.executable, os.path.abspath(__file__), k, json.dumps(e)], check=True, stdout=subprocess.PIPE, text=True).stdout.strip().split('\n')[-1]))
    json.dump(out, open(os.path.join(HERE, 'next.json'), 'w'), indent=1, ensure_ascii=False)
    for k, e in out.items(): print(k, e['start'], e['city'], [(p.get('en', ''), p['now'], p['win']) for p in e['people']])
