# Show jumping, individual

`fetch.py` reads five star shows and championships from Longines Timing (hippodata) into `results.csv`. Most of 2016-2018 and 2020-2021 is missing there.
`model.py` rates riders by place in each class and joins the official world ranking shown on the result pages. `jumping_data.py` writes `radar/jumping.json`.
Only the individual event. Hebrew names go in `names_he.json` once a source for the spelling is found.

Tested on the championships of 2019 to 2026 and Paris: riders given over 5% were expected to win 8 medals and won 8, but the model beats equal chances only slightly.
