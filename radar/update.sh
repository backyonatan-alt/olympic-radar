#!/bin/sh
# One full refresh of Olympic Radar: new results of every sport, odds, pages, share images, page check.
#   sh radar/update.sh            (add "preview" for the one-page draft build)
# Each sport stands alone. When its source is down or its numbers do not add up, the site keeps that sport's last good
# numbers and the other sports still move. health.json says which are failing. A broken page stops everything.
set -e
cd "$(dirname "$0")/.."
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"

sport() {   # name, the files it writes in radar/, then its steps in order
  name=$1; files=$2; shift 2
  keep=$(mktemp -d); for f in $files; do cp "radar/$f" "$keep/"; done
  ok=1; for step in "$@"; do echo "== $step"; timeout 1500 python3 $step || { ok=0; break; }; done
  if [ $ok = 1 ]; then python3 radar/health.py ok "$name"
  else echo "!! $name failed, kept the last good numbers"; for f in $files; do cp "$keep/$f" radar/; done; python3 radar/health.py fail "$name"; fi
  rm -r "$keep"
}

# audit.py fails when our copy differs from the IJF's own fight lists
sport judo "data.json team.json" judo/fetch.py judo/tidy.py judo/age.py judo/odds.py radar/radar_data.py judo/audit.py judo/team_data.py
sport floor floor.json floor/fetch.py floor/floor_data.py
sport rhythmic rhythmic.json rhythmic/fetch.py rhythmic_ind/fetch.py rhythmic/rhythmic_data.py
sport windsurfing sail.json sailing/fetch.py sailing/sail_data.py
sport cycling keirin.json keirin/fetch.py keirin/keirin_data.py
sport marathon marathon.json marathon/fetch.py marathon/marathon_data.py
sport beach beach.json beach/fetch.py beach/beach_data.py
sport jumping jumping.json jumping/fetch.py jumping/jumping_data.py
# no feed for these two: new games go into lacrosse/games.csv, new championships into highjump/results.csv and STEPS in highjump_data.py
sport lacrosse lacrosse.json lacrosse/lacrosse_data.py
sport highjump highjump.json highjump/highjump_data.py
# the swimming source is slow, about 5 minutes: Mondays, or every day while it is failing
if [ "$(date +%u)" = 1 ] || grep -q swimming radar/health.json || [ -n "$ALL" ]; then
  sport swimming swim.json swimming/fetch.py swimming/swim_data.py
fi
# the "Next up" box: the federations' calendars
sport calendars fixtures.json radar/fixtures.py
python3 radar/build.py $1
node radar/og.js
node radar/check.js
