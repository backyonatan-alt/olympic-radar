# Israel Olympics Radar (הרדאר האולימפי של ישראל)

A live forecast site for Israel's medals at Los Angeles 2028, in seven sports. Its own site on its own subdomain
(israelolympicsradar.yonatanback.com), not a page of Data Stories. Hebrew at the root, English under `en/`.

**The live copy is the repo `backyonatan-alt/olympic-radar`** (`judo/` and `radar/` at its root, plus the nightly
job in `.github/workflows/update.yml`). This folder is where it was built. Change the site there, and copy
back here only if this repo should keep a snapshot.

Yonatan's picks (20 Dec 2026), do not undo: the name Olympic Radar, design A (white, clean, editorial,
one blue, a big expected-medals number, the line since Paris,
a "what moved" card, judoka rows with bars). He rejected the black scoreboard and the radar graphic. He dropped the form rating chart from the judoka pages (blue line against the world's 8th best: he did not understand it, 20 Dec) and the 0 to 3 meter bar under the big number
(it repeated the chart) and asked for smooth chart lines, not steps.
He allowed the site to update itself every night without asking. That covers data updates only.

## Files

| File | What |
|---|---|
| `radar_data.py` | Reads the judo engine in `../judo` and writes `data.json`: the meter now and after every event since Paris, each tracked judoka (odds history, every fight with rating points, the line of the world's 8th best, rivals, results), event recaps, weight boards. Snapshots are cached per event in `cache.json` (not in the repo), so a rerun only simulates new events. A cold run takes about 4 minutes. |
| `strings.json` | Every text, `he` and `en`. Any text change goes into both. |
| `build.py` | Writes the site to `out/`: home, `j/<judoka>/`, `w/<weight>/`, `e/` and `e/<event id>/`, `how/`. `build.py preview` writes `preview/`, the same pages as one page switched by `#name`, for a private draft link. |
| `site.css`, `site.js` | The look and the one line chart (drawn at the width it gets, left to right in both languages). |
| `og.js` | Share images, 1200x630: home and one per judoka, per language. Run after `build.py`. |
| `check.js` | Opens every built page at 390px and fails on sideways overflow, a script error or an empty chart. |
| `update.sh` | The whole refresh in order: fetch, tidy, odds, data, build, share images, check. This is what the nightly job runs. |

## Rules

- Every number on a page comes from `data.json`. Nothing is typed in, except the backtest figures in the
  method text (from `../judo/backtest.txt`; retype them if the backtest is rerun).
- Two rankings, never mixed up (Yonatan caught this on 20 Dec 2026: the page said Hershko was 11th "in the
  world" when she is the official world no. 1). "World rank" on any page is the official IJF ranking
  (`../judo/wrl.json`, refreshed by `fetch.py`). The model's Elo is called the form rating, and its order is
  given one per country. The odds come from the form rating. Seeding the simulated draw by the official
  ranking instead was tested: it moved Hershko from 30% to 31%, so the tested model stays as it is.
- `../judo/audit.py` compares every tracked Israeli's fights since Paris with the IJF's own per-person fight
  list and exits with an error on any difference. `update.sh` runs it before building.
- A judoka is tracked while in the top 40 of a weight on the model's rating, or in the official top 40
  today. The big number counts only the Israeli the model rates highest in each weight. A second Israeli in a weight is shown lighter, with "if picked".
- Hebrew names exist only for judoka in `HE` in `radar_data.py`. Everyone else keeps the IJF spelling in
  Latin letters. Do not guess a Hebrew spelling of a person's name.
- Event names are built from the tier and the city (`EV_FMT`, `CITY_HE` in `build.py`), so sponsor names
  drop out. A city without a Hebrew name falls back to the IJF event name.
- Odds can move without a fight: the model seeds its own top eight, and a judoka near eighth place gains
  or loses the seed when others move. The method page says so.
- The footer says the site is independent and not tied to the Olympic Committee, the judo association or
  the IJF. Keep it: the name uses the word Olympic.

## Flags

A small flag sits in front of every foreign judoka's name (Yonatan asked for it, 21 Dec 2026). The files in `flags/` are 60x45 PNGs
rendered once from the open `flag-icons` set (MIT, licence text in `flags/`), named by two-letter country code. `ISO` in `build.py` maps
the IJF's three-letter codes to them. A code with no entry shows its letters only: neutral athletes (AIN), the IJF and refugee teams,
and Chinese Taipei. On phones the weight cards drop the word "leader" so flag and name fit one line.

## Photos of the athletes

`photos/` holds three crops per judoka (`crop.py` cuts them from the originals, which are not in the repo) and `photos.json` who took each one,
its source page and its license. A judoka without an entry gets the judo sign. The credit stays visible wherever a photo shows: the licenses ask
for it, and so does the European Judo Union, which allowed one photo each of Ashpiz, Kerem Primo and Gefen Primo on this site by email on
27 Dec 2026, on the word that the site has no ads, sponsors or income. Add a photo only with a free license or a written yes.

The other sports find a photo through `SLUGS` in `build.py` (the athlete's English name in the data). A sport with one Israeli (floor, keirin, the
rhythmic group, the beach pair, high jump) shows the photo at the top in place of the drawing, with the name and the year. A list of athletes
(swimming, marathon, the rhythmic individuals) gets round photos, the sport's sign for whoever has none, and the credits under it. A photo from
before 2023 says its year. Not used on purpose: Reuveny (the only free photo among nine windsurfers) and Daniel Bluman (2013, tiny in the frame).

## The "Next up" box

- `fixtures.py` writes `fixtures.json`: the coming competitions of every sport that the models count. Judo (with entry lists), floor,
  the rhythmic group and windsurfing come from the federations' calendars. Cycling, swimming and the marathon are typed in
  `fixtures.csv` with a source per row. When a sport runs out of rows there, its box disappears, so add the next ones.
- The box gives facts only: which competition, when, who to follow (in judo the entered Israelis, once the entry list has them).
  A first version showed each athlete's odds after a win. Yonatan dropped it on 22 Dec 2026 as too speculative. Do not bring it back.

## How many medals

`how_many()` in `build.py`: the chance of 0, 1, 2... medals from every medal chance on the radar, each on its own (no link between
athletes). It is left out if the chances do not add up to the main number. The goal of 8 medals is from the Olympic Committee's strategic
plan (one.co.il/Article/469941.html). The Paris figures (Lanir 5%, Paltchik 15%, 19 months before) are in `judo/REPORT.md`.

## Name and address

Called Olympic Radar at radar.yonatanback.com until 22 Dec 2026. Yonatan renamed it. The old address forwards to the same
page on the new one, through a redirect rule in Cloudflare. Keep that rule: old links were shared.
