# Men's marathon

Medal odds for the Israeli runners at Los Angeles 2028. Page: `/marathon/`.

- `results.csv`: every finisher at the Olympics 2008-2024 and the Worlds 2009-2025 (14 races). `races.csv`: the races that move the odds since Paris.
- `fetch.py`: adds each new Worlds from the race's Wikipedia page, once it has a full ordered table of at least 40 finishers. Next: Beijing, September 2027. Its 2025 reading matches `results.csv` name for name. Wikipedia limits shared machines; the script waits as long as it is told to.
- `model.py`: the method of `sailing/model.py`, form = average log(place) over four years, logistic curve fitted on Olympic finishers. Brier 0.0277 against 0.0313 for an equal chance, three years ahead. A small edge, and the page says so.
- Hebrew names from Kan. The odds are the shakiest on the radar: ages and city marathons are not in the model.
