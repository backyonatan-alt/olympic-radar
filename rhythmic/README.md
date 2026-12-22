# Rhythmic gymnastics, group all-around

Medal odds for the Israeli group at Los Angeles 2028. Page: `/rhythmic/`.

- `fetch.py`: every senior group all-around score since 2013 from the FIG results API (same helper as `floor/`). Neutral groups (AIN) get the country their gymnasts are listed under at other events; the ones that cannot be placed are left out.
- `model.py`: log(score) = group + competition + luck, 400-day half-life. Simulates 14 groups, final of 8.
- `backtest.py`: 12 Worlds and Olympics since 2015. Brier 19 months ahead 0.072, day before 0.060, equal guess 0.102.
- `rhythmic_data.py` writes `radar/rhythmic.json`.
- Assumes Israel qualifies. As of December 2026 it had not yet.
