# Men's floor (Dolgopyat)

Second sport for the radar, after judo. Built 21 Dec 2026. Not on the site yet.

- `fetch.py`: every men's floor score from the FIG's own results database (gymnastics.sport, the API behind its results pages: `/api/sporteventswithresult/`, `/api/sportevents/<id>/agecategories/`, `/categories/`, `/results/?ageCategory=&category=`). 162 events, 8,326 scores, 2012 to 2026 (Worlds, Olympics, World Cups, Challenge Cups, continental championships). Gaps: events the FIG only has as PDF, among them the European Championships 2023 and 2024. Raw answers kept in `raw/`.
- `model.py`: a gymnast's rating is his expected floor score, a time-weighted average of his scores (half-life 800 days, last 1,200 days), each Code of Points cycle shifted onto today's scale (2017 and 2025 code changes moved scores down by about 0.8 and 0.5). Spread from his own scores, falls included. Odds: simulate qualifying, top 8 to the final with at most 2 per country, final, top 3 medal.
- `backtest.py`: 13 Worlds and Olympics 2014-2026, every gymnast in qualifying, odds from scores before the event. Brier 0.0160 the day before and 0.0173 nineteen months before, against 0.0205 for equal odds. Odds bands match reality (gymnasts given 15-30% won 7 of 35 the day before). The settings were tuned on the same events, so these numbers flatter it a little.
- `age.py`: age at half strength (24 Dec 2026), from `births.csv` (Wikidata). Brier nineteen months before 0.0172 with it, 0.0173 without; better in 9 of 13.
- `odds.py`: Los Angeles field = everyone with a floor score in the last 18 months, at most 3 per country, best 40.
- Before Tokyo the model gave Dolgopyat 42% nineteen months out (he won gold); before Paris 25% (he won silver).
- Known limits: Japanese and Chinese gymnasts compete abroad rarely, so they have few scores; Russian gymnasts' place at Los Angeles is unknown; the odds assume Dolgopyat gets to the Games.
