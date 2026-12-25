# Judo ratings for LA 2028

Step 2 of the LA 2028 forecast plan: a rating for every judoka from every senior IJF international fight
since 2012, backtested on Tokyo 2020 and Paris 2024, and current medal odds for the Israelis.
Working files only. Nothing here is on the site.

| File | What |
|---|---|
| `fetch.py` | Downloads event lists, every contest and the top 8 per weight from `data.ijf.org` (1.5 s between requests). Raw JSON goes to `raw/` (gitignored, about 35 MB gzipped). Rerun to add new events. |
| `events.json` | The 591 events kept, with tier: OG Olympics, WC Worlds, MS Masters, GS Grand Slam, GP Grand Prix, CC continental championships, CO continental opens and the old World Cups. Skipped: team events, kata, juniors and cadets, IBSA, small states, military, test events. |
| `tidy.py` | Writes `contests.csv` (173,131 finished fights, one row each: date, event, tier, sex, weight, round, winner and loser with id and nation) and `placings.csv` (top 8 per weight per event). |
| `elo.py` | The rating. One rating per judoka per weight, start 1500, K 56 times a tier weight (OG/WC 1.2, MS 1.1, GS 1.0, GP/CC 0.95, CO 0.85), newcomers move 4.5 times faster for 6 fights, moving weight keeps 80% of the edge. |
| `tune.py` | Picked those settings by fight log loss on Olympic, Worlds, Masters and Grand Slam fights from Aug 2016 to the eve of Tokyo. |
| `sim.py` | Simulates an Olympic bracket: 4 pools, top 8 seeded, repechage, two bronzes, plus random form per judoka per simulated Games. |
| `age.py` | What time does to a rating before the Games: age, a drift that shrinks as the Games get closer, seeds drawn anew in every run. All odds go through it. Also fetches missing birth years into `births.csv`. |
| `agetest.py` | The fit behind the age numbers (needs numpy). |
| `backtest.py` | Freezes ratings the day before and 19 months before Rio, Tokyo and Paris, predicts every entrant, scores them. Output `backtest.json`, `backtest.txt`. |
| `worlds_base_rates.json` | The judo Worlds-medal base rates from `src/medals/israel/world/world.json` (PR 21), for the comparison. |
| `odds.py` | Current odds from all fights to 18 Dec 2026. Output `odds.json` (every weight), `odds_isr.csv`. |
| `REPORT.md` | Findings. |

Rebuild: `python3 fetch.py && python3 tidy.py && python3 age.py && python3 backtest.py > backtest.txt && python3 odds.py`.
The cloud workspace needs the "data-stories hub data" environment to reach data.ijf.org.
- `raw/` copy: project files `la2028-judo/ijf-raw-2012-2026.tar` (as downloaded 20 Dec 2026).

## Mixed team

`team.py` (model and backtest) and `team_data.py` (writes `radar/team.json`, page `/judo/team/`). Six places per country filled from the individual ratings, first to four wins, 16 teams. `team_matches.csv` and `team_medals.csv` hold all 11 mixed team events at the Worlds and Olympics since 2017, from Wikipedia: the IJF API has no team results. Brier 19 months ahead 0.111, equal chance 0.186. The odds count inside judo.

## Who gets there (25 Dec 2026)
`attend.py`: in every simulated Games each judoka goes with a chance, by place in the weight, months since the last fight and whether a compatriot is rated higher. One per country. `attendtest.py` fits it on all Worlds and Olympics since 2014, by days left, and tests it 19 months ahead on events the fit has not seen: Brier for each country's best 0.0244 to 0.0229, better in 11 of 11 events since 2017; Tokyo and Paris 0.0250 to 0.0237. Of those the old way gave 50% or more before Tokyo and Paris (65% on average) 47% won a medal, and 63% were there. At the Worlds the favourites are still rated too high, more of them skip it.
Tested the same day and left out: a long break as a weaker or less certain judoka (no gain), age in the chance to go (no gain once the other three are in). Age in the ratings passed the same out-of-sample test: better in 12 of 12 events since 2016.
