# Keirin (track cycling)

Medal odds for Mikhail Yakovlev in the men's keirin at Los Angeles 2028. Page: `/cycling/`.

- `fetch.py` downloads every men's keirin race from Global Keirin (globalkeirin.com, WordPress API plus the race pages; credited on the site) into `races.json`. A rerun only asks for new or changed races.
- The race tables are in finishing order. The first column is sometimes a start number, not the place, so the place is always the row order (checked on the Ballerup 2024 final).
- `model.py`: Bradley-Terry rating (400-day half-life). In heats only "went through or not" counts. Simulates 30 riders, two per country, drift 0.5 for the two years left.
- `backtest.py`: 8 championships since Feb 2025, Brier 0.049 against 0.073 for an equal guess. The source starts Aug 2024, so there is no Olympic test.
- `keirin_data.py` writes `radar/keirin.json`. The line starts at the 2025 Worlds: with less than a year of races the odds jump around.
- Not counted: the sprint, which Yakovlev also rides.
