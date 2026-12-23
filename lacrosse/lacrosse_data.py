"""Women's lacrosse for the radar: writes radar/lacrosse.json. New games go into games.csv, from World Lacrosse's result pages."""
import datetime, json, os
from model import D, HERE, load, rate, simulate

EVENTS = {'World Games': ('משחקי העולם', 'World Games'), 'Worlds (field)': ('אליפות העולם, 10 על 10', 'Worlds, 10-a-side'), 'Pan-American Sixes': ('אליפות אמריקה', 'Pan-American Sixes'),
          'Asia-Pacific Sixes': ('אליפות אסיה-פסיפיק', 'Asia-Pacific Sixes'), 'European Sixes': ('אליפות אירופה', 'European Sixes')}
LAST_RES = ('זהב', 'Gold')          # how the last competition in games.csv ended for Israel: change it with the games
DRIFT = 0.3          # two years are left: every team's strength moves by about this much


def main():
    G = load(); last = max(G, key=lambda g: g['d']); isr = [g for g in G if 'Israel' in (g['a'], g['b'])]
    days = {}
    for g in G: days[g['ev'] + str(g['d'].year)] = max(g['d'], days.get(g['ev'] + str(g['d'].year), g['d']))
    trend = []
    for ev, d in sorted(days.items(), key=lambda x: x[1]):
        if d < D('2025-08-01'): continue                  # before the 2025 World Games there are too few sixes games
        s, sd, _ = rate(G, d + datetime.timedelta(days=1)); trend.append(dict(d=str(d), ev=ev[:-4], medal=round(simulate(s, sd, 8000, DRIFT)['Israel'][1], 4)))
    lab = lambda ev, d: dict(zip(('he', 'en'), (f'{n} {d[:4]}' for n in EVENTS.get(ev, (ev, ev)))))
    before = trend[-2]['medal']
    trend = [dict(t, exp=t['medal'], label=lab(t['ev'], t['d'])) for t in trend[-1:]]           # one point: before all three continents had played, half the rivals had no rating
    s, sd, _ = rate(G, datetime.date.today()); o = simulate(s, sd, 40000, DRIFT)
    L = sorted(o, key=lambda t: -o[t][1])[:9]
    board = [dict(name=t, me=t == 'Israel', los=round(o[t][0], 4), medal=round(o[t][1], 4), gold=round(o[t][2], 4)) for t in L]
    me = next(b for b in board if b['me'])
    res = [dict(d=str(g['d']), ev=g['ev'], label=lab(g['ev'], str(g['d'])), opp=g['b'] if g['a'] == 'Israel' else g['a'], us=g['x'] if g['a'] == 'Israel' else g['y'], them=g['y'] if g['a'] == 'Israel' else g['x']) for g in isr if g['d'].year >= 2026]
    end = max(res, key=lambda r: r['d'])
    json.dump(dict(as_of=str(datetime.date.today()), last_event=dict(d=end['d'], label=end['label']), people=[dict(he='נבחרת הנשים', en="Israel's women", medal=me['medal'])],
                   news=dict(d=end['d'], label=end['label'], res=dict(he=LAST_RES[0], en=LAST_RES[1]), m0=before, m1=me['medal']), now=dict(exp=me['medal'], one=me['medal']), me=me, board=board, trend=trend, results=res, n=len(G)),
              open(os.path.join(HERE, '..', 'radar', 'lacrosse.json'), 'w'), indent=1, ensure_ascii=False)
    print('lacrosse.json', me, trend)


if __name__ == '__main__': main()
