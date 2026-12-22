# Israel Olympics Radar (הרדאר האולימפי של ישראל)

A live forecast of Israel's medals at Los Angeles 2028, in seven sports. Hebrew at the root, English under `/en/`.
Site: https://israelolympicsradar.yonatanback.com. The first address, radar.yonatanback.com, forwards here (Cloudflare redirect rule).

- `judo/` is the engine: every senior IJF fight since 2012 (`raw/`), an Elo rating per judoka per weight,
  a simulation of the Olympic draw, a backtest on Tokyo and Paris. See `judo/README.md` and `judo/METHOD.md`.
- `radar/` builds the site from it. See `radar/README.md`.
- `.github/workflows/update.yml` runs `radar/update.sh` every night and publishes the result. It checks every
  Israeli judoka's fights against the IJF's own list first and publishes nothing if they differ.

Run it by hand: `sh radar/update.sh`, then open `radar/out/index.html` through a local web server.

Independent project. Not affiliated with the Olympic Committee, the Israel Judo Association or the IJF.
Results come from the IJF.
