# Rhythmic gymnastics, individual all-around

The model of `rhythmic/` with a gymnast in place of a country. `fetch.py` writes `scores.csv`; `rhythmic/rhythmic_data.py` adds the result to `radar/rhythmic.json`.
Tested on every Worlds and Olympics since 2015 (`backtest.py`): Brier 0.024 at 19 months against 0.037 for equal chances.
