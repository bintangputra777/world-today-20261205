# world-today-20261205

[![make.fun bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/bintangputra777/world-today-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/bintangputra777/world-today-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Saturday 5 December 2026 in one front page: a leaflet plane buzzes Havana and Cuba cries foul, the US says it destroyed a second Iranian mine-laying sea drone in the Strait of Hormuz, Trump backs Nvidia's chief after a bruising Senate grilling, Reuters reports China fired a satellite weapon at a missile in an October test, and Sindarov holds a two-point lead over Gukesh after a wild Game 9 in Geneva. Five briefs ride along: the Fort Hood execution clearance, EU air-defence money for Ukraine, John Bolton's sentence, Hezbollah's "Friday of Rage", and Gaza's flooded camps.

Built for make.fun's ["Sum up 5 December's world news in one image" bounty](https://make.fun/bounty/news-image-20261205) ($100 in USDC).

Try make.fun yourself: https://make.fun/?ref=gr3weejb&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205

## How it runs

`scripts/render.py` (Python + Pillow) pre-renders the 1024×1024 front page to `assets/entry.png`. `main.ts` then copies that file into `$MAKEFUN_OUTPUT_DIR` (or `/output`), checking the PNG signature, the 1024×1024 dimension cap and the 1 MiB size cap, and verifies the copy with SHA-256. It makes no network calls and does no drawing.

```sh
python3 scripts/render.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Files

- `main.ts` — entrypoint: copies `assets/entry.png` to the output directory and verifies SHA-256.
- `scripts/render.py` — Pillow renderer that draws the front page, icons included.
- `assets/entry.png` — the rendered 1024×1024 entry image.
- `DOSSIER.md` — the five stories and five briefs with sources and dating notes.
- `LICENSE` — MIT licence.
- `.makefun/owner.json` — make.fun wallet ownership proof.

## The five stories

1. **Havana · Americas** — Leaflet plane buzzes Havana, Cuba cries foul. A lone pilot rains free-elections leaflets on the capital for 40 minutes; Cuba scrambles a jet, cries 'flagrant violation'; Washington denies a role.
2. **Strait of Hormuz · Energy** — US destroys second Iranian mine-laying drone. CENTCOM says it struck a second IRGC mine-laying sea drone in a week; Iran says three tankers hit mines, as 4,000-plus ships transit under US guard.
3. **Washington · Technology** — Trump backs Nvidia chief: 'nothing criminal'. A day after a bruising three-hour Senate grilling over chips smuggled to China, Trump calls Jensen Huang 'Babe Ruth' and urges the hearings to end.
4. **Low Earth Orbit · Space** — China fired satellite weapon at missile: report. Reuters reports Shiyan-33 fired a projectile at an Earth-launched missile in late October, a first known test of its kind; whether it hit is unclear.
5. **Geneva · Sport** — Sindarov holds two-point lead after wild Game 9. Gukesh's all-out gamble nearly backfires before Sindarov lets the win slip in time trouble; the Uzbek challenger leads with five games left.

See [DOSSIER.md](DOSSIER.md) for sources and dating notes.
