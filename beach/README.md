# Men's beach volleyball

`fetch.py` reads every men's senior international match since 2009 from the FIVB's public VIS service into `matches.csv`.
`model.py` rates every player (Elo, both partners share the change) and plays the Olympic tournament. `beach_data.py` writes `radar/beach.json`.

Israel: Eylon Elazar and Kevin Cuzmiciov. Tested on London, Tokyo and Paris, 19 months ahead: Brier 0.086 against 0.109 for equal chances. Rio is missing from the source.
Qualifying is simplified to the 24 strongest pairs, two per country.
