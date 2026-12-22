# Men's marathon

Medal odds for the Israeli runners at Los Angeles 2028. Page: `/marathon/`.

- `results.csv`: every finisher at the Olympics 2008-2024 and the Worlds 2009-2025, from the Wikipedia race pages (14 races, World Athletics results). No feed: the World Athletics top lists page no longer serves lists by address. After each Worlds add the finishers and a line to `STEPS` in `marathon_data.py`. Next: Beijing 2027.
- `model.py`: the method of `sailing/model.py`, form = average log(place) over four years, logistic curve fitted on Olympic finishers. Brier 0.0277 against 0.0313 for an equal chance, three years ahead. A small edge, and the page says so.
- Hebrew names from Kan. The odds are the shakiest on the radar: ages and city marathons are not in the model.
