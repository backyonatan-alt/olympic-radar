# Men's high jump

`results.csv` holds places at the Worlds and the Olympics from 2008, from Wikipedia. The method is the one of `marathon/`.
After a new Worlds: add its rows to `results.csv`, a line to `STEPS` in `highjump_data.py` and his place to `meets.csv`. Next: Beijing, September 2027.

Tested on London, Rio, Tokyo and Paris, each without itself: Brier 0.073 against 0.083 for equal chances.
