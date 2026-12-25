"""Who gets to the Games. Not every favourite does: injuries, no Olympic place, a compatriot who is sent, a career that ends.

In every simulated Games the judoka of a weight are gone through from the best rated down, and each one goes with a chance that
depends on three things: the place in the weight (by the rating expected at the Games), the months since the last fight, and
whether a compatriot is rated higher. One goes per country, so when a country's best stays home the next one gets a chance.
Age was tried too and added nothing once the other three were in.

FIT holds the numbers by days left, straight lines in between. attendtest.py fits them (all Worlds and Olympics since 2014)
and tests them on events the fit has not seen.
"""
import math

DEEP = 60           # judoka per weight who are looked at
FIT = {60: (3.147, -0.591, -1.731, -0.532), 180: (2.657, -0.507, -1.408, -0.471), 365: (2.34, -0.485, -1.159, -0.454),
       579: (1.907, -0.443, -1.084, -0.453), 900: (1.487, -0.431, -0.813, -0.422), 1400: (1.006, -0.41, -0.567, -0.467)}


def coef(days):
    ks = sorted(FIT)
    if days <= ks[0]: return FIT[ks[0]]
    if days >= ks[-1]: return FIT[ks[-1]]
    b = next(k for k in ks if k >= days); a = ks[ks.index(b) - 1]
    if a == b: return FIT[b]
    t = (days - a) / (b - a)
    return tuple(x + (y - x) * t for x, y in zip(FIT[a], FIT[b]))


def feats(place, idle, second):
    """place: 0 is the best of the weight."""
    return 1.0, math.log(place + 3), min(idle, 18) / 6, float(second)


def chance(place, idle, second, days):
    return 1 / (1 + math.exp(-sum(c * f for c, f in zip(coef(days), feats(place, idle, second)))))


def candidates(act, nat, idle, days, keep=None):
    """act: (rating at the Games, pid), best first. -> [(pid, rating, chance to go, country)], for play().
    keep: a judoka who is looked at even below the DEEP best."""
    out, seen = [], set()
    for k, (r, p) in enumerate(act):
        if k >= DEEP and p != keep: continue
        out.append((p, r, chance(k, idle(p), nat[p] in seen, days), nat[p])); seen.add(nat[p])
    return out
