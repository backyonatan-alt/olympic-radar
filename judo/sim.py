"""Monte Carlo of an Olympic judo bracket: 4 pools, top 8 seeded, repechage, two bronzes."""
import random
from elo import p_win


def simulate(field, n=20000, seed=1, sigma=0.0, walk=0.0, seed_sd=None, size=None):
    """field: list of (pid, rating). Returns {pid: [p_gold, p_silver, p_bronze, p_medal]}.
    sigma: each judoka's rating gets a fresh random shift (normal, this many points) in every simulated
    Games, for how much form can move before the day. Seeding stays on the plain ratings.
    walk: a second shift, how far a rating drifts until the Games. seed_sd: when set, the top eight are drawn anew in
    every run from the drifted ratings plus this much noise, because the official ranking that sets the seeds is not the rating.
    size: when set, field is (pid, rating, chance to go, country), best first, and every run draws who is there: one per country,
    this many at most (attend.py)."""
    rng = random.Random(seed)
    N = size or len(field); everyone = field
    S = 8
    while S < N:
        S *= 2
    q = S // 4
    ranked = sorted(field, key=lambda x: -x[1])
    seeds, rest = ranked[:8], ranked[8:]
    out = {x[0]: [0, 0, 0] for x in field}

    form = {}

    def bout(a, b):
        if a is None: return b, a
        if b is None: return a, b
        return (a, b) if rng.random() < p_win(a[1] + form[a[0]], b[1] + form[b[0]]) else (b, a)

    def pool(slots):
        lost_final = None
        while len(slots) > 1:
            nxt = []
            for i in range(0, len(slots), 2):
                w, l = bout(slots[i], slots[i + 1])
                nxt.append(w)
                if len(slots) == 2:
                    lost_final = l
            slots = nxt
        return slots[0], lost_final

    for _ in range(n):
        if size:
            field, there = [], set(); form.clear()
            for pid, r, go, nat in everyone:
                if nat not in there and rng.random() < go:
                    there.add(nat); field.append((pid, r))
                    if len(field) == N: break
            ranked = sorted(field, key=lambda x: -x[1]); seeds, rest = ranked[:8], ranked[8:]
        for pid, _r in field:
            form[pid] = rng.gauss(0, sigma) if sigma else 0.0
        if walk or seed_sd is not None:
            drift = {pid: rng.gauss(0, walk) for pid, _r in field}
            for pid in form: form[pid] += drift[pid]
            if seed_sd is not None:
                ranked = sorted(field, key=lambda x: -(x[1] + drift[x[0]] + rng.gauss(0, seed_sd)))
                seeds, rest = ranked[:8], ranked[8:]
        # pools A,B (upper half) and C,D (lower). Seeds 1,2 opposite halves; 3,4 the other pools;
        # 5-8 drawn into the far end of each pool.
        pools = [[None] * q for _ in range(4)]
        top4 = seeds[:4]
        order = [0, 3] + rng.sample([1, 2], 2)
        for s, pi in zip(top4, order):
            pools[pi][0] = s
        if len(seeds) > 4:
            for s, pi in zip(seeds[4:], rng.sample(range(4), 4)[:len(seeds) - 4]):
                pools[pi][q - 1] = s
        free = [(pi, j) for pi in range(4) for j in range(q) if pools[pi][j] is None]
        rng.shuffle(free)
        # byes go against the seeds: fill unseeded judoka into slots far from seeds first
        free.sort(key=lambda t: t[1] in (1, q - 2))
        for x, (pi, j) in zip(rng.sample(rest, len(rest)), free):
            pools[pi][j] = x
        res = [pool(p) for p in pools]
        (wa, la), (wb, lb), (wc, lc), (wd, ld) = res
        f1, s1 = bout(wa, wb)
        f2, s2 = bout(wc, wd)
        g, sv = bout(f1, f2)
        r1, _ = bout(la, lb)
        r2, _ = bout(lc, ld)
        b1, _ = bout(r1, s2)
        b2, _ = bout(r2, s1)
        out[g[0]][0] += 1
        if sv: out[sv[0]][1] += 1
        for b in (b1, b2):
            if b: out[b[0]][2] += 1
    return {pid: [g / n, s / n, b / n, (g + s + b) / n] for pid, (g, s, b) in out.items()}
