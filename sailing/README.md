# Windsurfing on the radar

Two Olympic events: iQFOiL, women and men. One sailor per country in each (World Sailing LA28 qualification document, May 2026).

- `data/`: full Worlds tables 2008-2024 and Olympics 1992-2024 from the Data Stories repo (`src/medals/data`), Israeli results from `src/windsurf/data`.
- `model.py`: form = average of log(place) at Worlds and Olympics over four years, half-life 1.5 years, pulled a little toward 40th.
  Medal odds = a logistic curve fitted on every Olympic windsurfer in 2012-2024, with form measured the same number of years before the Games.
- `backtest.py`: leave one Games out. Two years before: Brier 0.074 against 0.095 for giving everyone the same chance.
- `sail_data.py`: writes `radar/sail.json`. The country's chance in an event is that of its best rated sailor.

Limits: no full tables for the 2022, 2025 and 2026 Worlds (only medalists and Israelis; the results site does not allow robots), women 2016 missing.
So there is no board of foreign rivals. Europeans are shown, not counted: we lack them for other countries. The model does not know who will be picked.

After a Worlds: add the Israeli rows to `data/isr_worlds.csv` with a source, a row to `STEPS` in `sail_data.py`, and run it.
There is no nightly fetch for this sport.
