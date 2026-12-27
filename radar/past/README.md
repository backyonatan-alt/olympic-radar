# The model against past Olympics

Makes `radar/past.json`, the numbers of the "How would it have done before?" chart on the main page (`past()` in `radar/build.py`).
Today's model, given only results from up to about 19 months before Rio 2016, Tokyo 2020 and Paris 2024. Made once on 26 Dec 2026, not part of the nightly job. Redo it when the model changes.

Run in an empty folder: `judo.py`; `gym.py floor`, `gym.py group`, `gym.py solo`; `curve.py sailing`, `curve.py marathon`, `curve.py highjump`, `curve.py swimming`; then `total.py`, which writes `total.json`. Copy that to `radar/past.json`.

- Same seven sports on both sides. Track cycling, show jumping, lacrosse and beach volleyball are left out. Tokyo's taekwondo bronze is not counted, the radar has no taekwondo.
- Judo age and attendance and the curves of the other sports are fitted on earlier events only. Form and spread settings, floor's age weight and the choice of sports are not, so the test flatters the model a little. The page says so.

## The "i" next to Paris's 7

`radar/past_paris.json` holds the seven Paris medals and the chance the same run gave each one (from `judo.json`, `floor.json`, `group.json`, `sailing.json` of the run above). Typed in by hand, redo it with `past.json`. Kantor's 12% is her own chance had she gone; the windsurfing total in `past.json` counts the leading woman then, Katy Spychakov, at 43%. The page says so.
