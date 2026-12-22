#!/bin/sh
# One full refresh of Olympic Radar: new IJF results and the official world ranking, ratings, odds,
# a check against the IJF, pages, share images, page check. Run it from anywhere:
#   sh radar/update.sh            (add "preview" for the one-page draft build)
# The slow part is only the new events: fetch.py skips what is already in judo/raw, radar_data.py caches every event.
set -e
cd "$(dirname "$0")/.."
python3 judo/fetch.py
python3 judo/tidy.py
python3 judo/odds.py
python3 radar/radar_data.py
python3 judo/audit.py        # stops here if our copy differs from the IJF's own fight lists
python3 floor/fetch.py       # new floor scores from the FIG
python3 floor/floor_data.py
python3 sailing/sail_data.py   # windsurfing: no feed, results are added by hand
python3 rhythmic/fetch.py    # new rhythmic group scores from the FIG
python3 rhythmic/rhythmic_data.py
python3 keirin/fetch.py      # new keirin races from Global Keirin
python3 keirin/keirin_data.py
python3 radar/build.py $1
NODE_PATH=$(npm root -g) node radar/og.js
NODE_PATH=$(npm root -g) node radar/check.js
