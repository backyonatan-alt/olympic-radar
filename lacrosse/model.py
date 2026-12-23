"""Women's lacrosse sixes: team strength from every international score we have, and Olympic medal odds.

England, Scotland and Wales play as Great Britain at the Olympics, so England's field results count for Great Britain.
Strength: the share of goals in a game, on a log-odds scale, is the difference between two teams. Sixes games count fully, games of the
full-field version half. Newer games count more, and teams with few games are pulled to the average.
"""
import collections, csv, datetime, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
D = datetime.date.fromisoformat
FIELD_W, HALF, RIDGE = 0.5, 540, 0.25
UK = {'England': 'Great Britain'}
EUROPE = {'Israel', 'Great Britain', 'Italy', 'Czech Republic', 'Germany', 'Ireland', 'Netherlands', 'Poland'}
PAN, ASIA = {'United States', 'Canada', 'Puerto Rico', 'Argentina', 'Haudenosaunee'}, {'Japan', 'Australia', 'Korea', 'New Zealand', 'Philippines'}
WORLDS = ['United States', 'Canada', 'Puerto Rico', 'Argentina', 'Japan', 'Australia', 'Korea', 'Philippines', 'New Zealand', 'Israel', 'Great Britain', 'Italy', 'Czech Republic', 'Germany']


def load():
    return [dict(d=D(r['date']), ev=r['event'], f=r['format'], a=UK.get(r['a'], r['a']), b=UK.get(r['b'], r['b']), x=int(r['ga']), y=int(r['gb'])) for r in csv.DictReader(open(os.path.join(HERE, 'games.csv'), encoding='utf8'))]


def obs(g): return math.log((g['x'] + 1) / (g['y'] + 1))


def rate(G, day, half=None, ridge=None, fw=None):
    """team -> strength; and the spread of a single game around it."""
    half, ridge, fw = half or HALF, ridge or RIDGE, FIELD_W if fw is None else fw
    L = [(g, 0.5 ** ((day - g['d']).days / half) * (fw if g['f'] == 'field' else 1)) for g in G if g['d'] < day]
    s = collections.defaultdict(float)
    for _ in range(300):
        for t in {g[k] for g, _ in L for k in 'ab'}:
            n = m = 0.0
            for g, w in L:
                if t == g['a']: n += w * (obs(g) + s[g['b']]); m += w
                elif t == g['b']: n += w * (-obs(g) + s[g['a']]); m += w
            s[t] = n / (m + ridge)
    e = [(w, (obs(g) - s[g['a']] + s[g['b']]) ** 2) for g, w in L]
    return dict(s), math.sqrt(sum(w * x for w, x in e) / sum(w for w, _ in e)), L


def simulate(s, sd, sims=20000, drift=0.25, seed=1):
    """Worlds 2027 (four places, at most three per continent, at least one from a continent), a last qualifier, then the Olympics."""
    rnd = random.Random(seed); out = collections.defaultdict(lambda: [0, 0, 0]); T = [t for t in WORLDS if t in s]
    cont = {t: 'E' if t in EUROPE else 'P' if t in PAN else 'A' for t in T}
    for _ in range(sims):
        form = {t: s[t] + rnd.gauss(0, drift) for t in T}
        o = sorted(T, key=lambda t: -(form[t] + rnd.gauss(0, sd / 2)))               # the Worlds: several games, so half the noise of one
        q, c = ['United States'], collections.Counter()
        for t in o:
            if t in q or c[cont[t]] >= 3: continue
            if len(q) == 5: break
            q.append(t); c[cont[t]] += 1
        rest = [t for t in o if t not in q][:6]
        q.append(max(rest, key=lambda t: form[t] + rnd.gauss(0, sd / 2)))
        beat = lambda a, b: a if form[a] - form[b] + rnd.gauss(0, sd) > 0 else b
        w = collections.Counter({t: 0 for t in q})                                   # everyone plays everyone, 1st v 2nd for gold, 3rd v 4th for bronze
        for i in range(6):
            for j in range(i): w[beat(q[i], q[j])] += 1
        o = sorted(q, key=lambda t: (-w[t], -form[t] - rnd.gauss(0, .3)))
        a, b, g, br = o[0], o[1], beat(o[0], o[1]), beat(o[2], o[3])
        for t in q: out[t][0] += 1
        for t in (a, b, br): out[t][1] += 1
        out[g][2] += 1
    return {t: [x / sims for x in v] for t, v in out.items()}


if __name__ == '__main__':
    G = load(); print(len(G), collections.Counter((g['ev'], g['f']) for g in G))
    s, sd, L = rate(G, datetime.date.today()); print('one game spread', round(sd, 2)); print([(t, round(v, 2)) for t, v in sorted(s.items(), key=lambda x: -x[1])[:16]])
    for ev, d in (('World Games', '2025-08-06'), ('European Sixes', '2026-11-05'), ('Worlds (field)', '2026-07-23')):          # winner picked before the event?
        s0, _, _ = rate(G, D(d)); q = [g for g in G if g['ev'] == ev and g['d'] > D(d) and (g['d'] - D(d)).days < 30 and g['a'] in s0 and g['b'] in s0]
        print(ev, d, len(q), 'winner right', sum((s0[g['a']] > s0[g['b']]) == (g['x'] > g['y']) for g in q))
    for fw in (0, .5, 1):
        for dr in (.15, .3, .45):
            s, sd, _ = rate(G, datetime.date.today(), fw=fw); o = simulate(s, sd, 6000, dr); print(fw, dr, round(sd, 2), {t: [f'{x:.0%}' for x in v] for t, v in sorted(o.items(), key=lambda x: -x[1][1])[:8]})
