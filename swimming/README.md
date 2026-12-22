# Swimming

Medal odds for the Israelis in the world top 50 (50 m pool). Page: `/swimming/`.

- `fetch.py`: season rankings from the World Aquatics API (`rankings/swimming`) and the Olympic finals. The API is slow, about 3 minutes for one season, and fails with more than two requests at a time. After the first run only the current season is read again.
- `model.py`: logistic curve on log(world rank, two per country) two years before the Games, fitted on London, Rio, Tokyo and Paris. The 50 m stroke events are new in 2028 and use the same curve.
- `swim_data.py` writes `radar/swim.json`. Hebrew names in `names_he.json`; a name that is not there shows in Latin letters.
