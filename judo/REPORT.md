> Numbers from 20 Dec 2026, before age and the shrinking drift were added (`age.py`). Current ones: `backtest.txt`, `odds_isr.csv`.

# Judo medal odds for LA 2028: first report (data to 18 Dec 2026)

## Bottom line

- A rating built from every IJF fight predicts Olympic judo medals clearly better than Worlds medals do, both
  the day before the Games and 19 months out (where we are now for LA).
- Raz Hershko (+78): about **30%** to medal in LA, 6% gold. 11th in the world in the model, 6th best nation.
- Kerem Primo (-63): about **10%**, 1% gold. The Worlds silver in Baku (Oct 2026) was her best run by far;
  around it she lost early often, so the rating has her 19th. The Worlds-only forecast gave her 19%.
- A name the Worlds-only forecast missed: **Izhak Ashpiz (-60)**, about **27%**, 6% gold. 14th in the model
  after a strong 2026 on the Grand Slam circuit.
- Israel's top judoka in every weight together: about **0.8 judo medals expected**, **60%** chance of at least one.

The IJF spells her Kerem Primo. The earlier notes say Keren.

## How it was tested

Ratings were frozen before each Games and every real entrant got medal odds from 20,000 simulated brackets.
Lower is better on both scores. Medal = any medal.

| Tokyo + Paris, 769 entrants | Medal Brier | Medal log loss | Gold Brier |
|---|---|---|---|
| Rating, day before | **0.074** | **0.250** | **0.024** |
| Rating, 19 months before | 0.087 | 0.293 | 0.025 |
| Worlds-medal base rates, day before | 0.094 | 0.322 | 0.030 |
| Worlds-medal base rates, 19 months before | 0.107 | 0.364 | 0.031 |
| Everyone equal (4 medals over the field) | 0.124 | 0.414 | 0.035 |

The rating 19 months out beats the Worlds base rates even on the day before. Paris alone (never used for
tuning) shows the same order. Rio 2016 too. Full tables in `backtest.txt`.

Calibration, rating 19 months before (Tokyo + Paris): when it said 1%, 3% medalled; 7% → 10%;
14% → 14%; 25% → 20%; 37% → 31%; 52% → 44%; 75% → 75%. A little too sure in the middle, close enough at the ends.

The Worlds base rates used for the comparison were computed on these same Games, so they had an unfair
advantage, and still lost.

## Israel in the backtest

Paris, ratings the day before: Hershko 63% (silver), Lanir 33% (silver), Paltchik 15% (bronze).
Nineteen months before Paris: Hershko 29%, Paltchik 15%, Lanir 5%. Lanir is the kind of jump a rating can't
see that far out. Tokyo, day before: Muki 25%, Paltchik 15%, everyone else under 8%. No individual medal.

## Current odds, every Israeli in the top 40 of a weight

| Weight | Judoka | Model rank | Medal | Gold |
|---|---|---|---|---|
| +78 | Raz Hershko | 11 | 30% | 6% |
| -60 | Izhak Ashpiz | 14 | 27% | 6% |
| -63 | Kerem Primo | 19 | 10% | 1% |
| -57 | Inbal Shemesh | 27 | 6% | 1% |
| -78 | Inbar Lanir | 29 | 4% | 0.5% |
| -70 | Maya Goshen | 27 | 3% | 0.4% |
| -52 | Gefen Primo | 30 | 2% | 0.2% |
| -63 | Gili Sharir (if picked over Primo) | 27 | 7% | 1% |
| +78 | Yuli Alma Mishiner (if picked over Hershko) | 25 | 8% | 1% |

No Israeli man above -60 is in the top 40 of his weight right now.

## Limits

- The LA field isn't known. Stand-in: each nation's best active judoka, as many as the Paris field had.
  The real field has weaker continental places, so these odds lean low.
- Seeding: the top 8 are seeded on the rating, standing in for the IJF ranking list. Being seeded is worth a lot,
  so a judoka just outside the top 8 nations (Primo) loses odds fast.
- Form noise for 19 months out was tuned on Tokyo (140 points) and both Games together (about 180, used here).
- No injuries, retirements, weight changes or qualification. The odds are "if they compete in LA".
- Redo after every big event. Next: the 2027 Worlds.
