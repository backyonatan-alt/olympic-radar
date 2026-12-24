"""Age in the floor odds: young gymnasts score better than their past average later on, older ones worse.

Fitted on 2,226 scores that came 19 months after the rating (and shorter gaps): every year of age is worth
-(LAG + PER_YEAR * years ahead) points. WEIGHT is half of that, Yonatan's go of 24 Dec 2026: the error on 13 Worlds and Olympics
is the same with half as with all of it, and the evidence is thin (better in 9 of 13, error down about 0.5%).
A drift that shrinks toward the Games was tried too and did not help, so there is none.

births.csv: dates from Wikidata (query of 24 Dec 2026), matched by name and country; Denis Abliazin added by hand. A gymnast
who is not in it gets no shift. When a new name shows up on the board without a date, add a line.
"""
import csv, datetime, os

HERE = os.path.dirname(os.path.abspath(__file__))
LA = datetime.date(2028, 7, 22)
LAG, PER_YEAR, PIVOT, YOUNG, OLD, WEIGHT = 0.010, 0.0145, 26, 17, 35, 0.5
BORN = {r['gid']: datetime.date.fromisoformat(r['born']) for r in csv.DictReader(open(os.path.join(HERE, 'births.csv'), encoding='utf8'))}


def age(gid, day):
    return (day - BORN[gid]).days / 365.25 if gid in BORN else None


def shift(gid, day, games=LA):
    a = age(gid, day)
    if a is None: return 0.0
    return -WEIGHT * (LAG + PER_YEAR * max(0, (games - day).days) / 365.25) * (min(max(a, YOUNG), OLD) - PIVOT)


def project(rat, day, games=LA):
    """Ratings from Rater.at(day), as they are expected to be at the Games."""
    return {g: dict(x, mu=x['mu'] + shift(g, day, games)) for g, x in rat.items()}
