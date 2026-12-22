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
python3 judo/team_data.py    # mixed team, from the same ratings
python3 rhythmic/fetch.py    # new rhythmic group scores from the FIG
python3 rhythmic/rhythmic_data.py
# once a week for swimming: the source needs about 5 minutes
# these two sources are slow and sometimes down. When they fail the last good copy stays and the rest goes on
python3 keirin/fetch.py || echo 'keirin: source failed, kept the last copy'
python3 keirin/keirin_data.py
[ "$(date +%u)" != 1 ] || python3 swimming/fetch.py || echo 'swimming: source failed, kept the last copy'
python3 swimming/swim_data.py
python3 marathon/marathon_data.py   # no feed, results are added by hand
python3 radar/build.py $1
NODE_PATH=$(npm root -g) node radar/og.js
NODE_PATH=$(npm root -g) node radar/check.js
