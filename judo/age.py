"""What time does to a rating before the Games: age, drift and seeding. All judo odds go through project() and play().

age    a judoka moves by -(LAG + PER_YEAR * years left) points for every year of age above 26, and up for every year below.
       Fitted on up to 77,000 fights since 2013 (39,000 at 19 months ahead): who wins, given the ratings so many days earlier and both ages. LAG is there because
       the rating itself trails a young judoka who improves. The best curve is a straight line, no peak age shows up.
drift  the longer until the Games, the more a rating can move: DRIFT * days is its variance. FORM is the day itself.
seeds  the top eight are drawn anew in every run, SEED points around the drifted rating. With 125 the model's top eight share
       six names with the official ranking's, as they do today. A fixed top eight made odds jump when someone was ninth.

Birth years are in births.csv (the IJF gives a year, so ages are half a year off at most). No year, no age shift.
python3 age.py   fetches the birth years that are missing: every Israeli and the top 75 of each weight.
python3 agetest.py   the fit behind these numbers. backtest.py tests them on past Games.
"""
import csv, json, math, os
from datetime import date
from sim import simulate

HERE = os.path.dirname(os.path.abspath(__file__))
LA = date(2028, 7, 15)          # the first day of judo
LAG, PER_YEAR, PIVOT, YOUNG, OLD = 6.5, 6.8, 26, 17, 36
FORM, DRIFT, SEED = 100, 52, 125
SETTINGS = [str(LA), LAG, PER_YEAR, PIVOT, YOUNG, OLD, FORM, DRIFT, SEED]
BIRTHS = os.path.join(HERE, 'births.csv')
BORN = {r['pid']: int(r['year']) for r in csv.DictReader(open(BIRTHS))} if os.path.exists(BIRTHS) else {}


def age(pid, on):
    return on.year + on.timetuple().tm_yday / 365.25 - BORN[pid] - .5 if pid in BORN else None


def shift(pid, on, games=LA):
    a = age(pid, on)
    if a is None: return 0.0
    return -(LAG + PER_YEAR * max(0, (games - on).days) / 365.25) * (min(max(a, YOUNG), OLD) - PIVOT)


def project(pid, rating, on, games=LA):
    """The rating a judoka is expected to have at the Games."""
    return rating + shift(pid, on, games)


def walk(on, games=LA):
    return math.sqrt(DRIFT * max(0, (games - on).days))


def play(field, sims, on, games=LA, seed=7, size=None):
    """field: (pid, projected rating), or attend.py's candidates and a size. The simulated Games, as seen from the day `on`."""
    return simulate(field, sims, seed=seed, sigma=FORM, walk=walk(on, games), seed_sd=SEED, size=size)


def main():
    import sys, time
    from elo import Ratings, load
    from fetch import PAUSE, get
    rows = load(); R = Ratings().run(rows); today = rows[-1]['d']; W = {}
    for (p, w) in R.r:
        if R.months_idle((p, w), today) <= 18: W.setdefault(w, []).append((R.get(p, w, today), p))
    need = {p for L in W.values() for i, (r, p) in enumerate(sorted(L, reverse=True)) if i < 75 or R.nat[p] == 'ISR'} - set(BORN)
    got = {}
    for p in sorted(need, key=int):
        try: y = json.loads(get({'action': 'competitor.info', 'id_person': p})).get('dob_year')
        except Exception as e: print('  no answer for', p, e, file=sys.stderr); break
        if y and 1960 < int(y) < today.year - 12: got[p] = int(y)
        time.sleep(PAUSE / 3)
    if got:
        with open(BIRTHS, 'w') as f:
            f.write('pid,year\n' + ''.join(f'{p},{y}\n' for p, y in sorted({**BORN, **got}.items(), key=lambda x: int(x[0]))))
    print('birth years: needed', len(need), 'found', len(got), 'in all', len(BORN) + len(got))


if __name__ == '__main__':
    main()
