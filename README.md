[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/mokoooo/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/mokoooo/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Day — Saturday 5 December 2026

This repository holds a single image: a one-page newspaper front page that sums up the world news of Saturday 5 December 2026. Four stories share the page — a leaflet drop over Havana, a six-month prison sentence for John Bolton, a court ruling on the Kennedy Center, and Putin's expected absence from the G20 summit in Florida.

## The four stories

- **Cuba — leaflets rain on Havana.** A small plane drops leaflets calling for free elections over the capital. Cuba scrambles a jet in pursuit, and President Díaz-Canel denounces a "flagrant violation" of Cuban airspace.
- **United States — Bolton gets six months.** Ex-Trump adviser John Bolton is sentenced to six months in prison for keeping classified material. Trump welcomes the sentence.
- **United States — Kennedy Center can close.** A judge lets the Kennedy Center close for two years of renovations; it cannot be demolished or renamed.
- **Russia — Putin to skip G20, Trump says.** Trump says Putin will not attend the G20 summit in Florida; Lavrov will lead Russia's delegation.

## How the entry works

`entry.png` is the finished front page, committed in this repository. `main.py` (Python 3, standard library only) does the delivery: it first checks that the committed image really is a PNG and within the size limit, then copies its exact bytes to `entry.png` in the output directory (`$MAKEFUN_OUTPUT_DIR`, or `/output` by default). The copy is written to a staging file and renamed into place so a partial output can never be graded, then set world-readable and read back to confirm it matches the committed image byte for byte. It makes no network calls and uses no randomness or clock, so repeated runs produce identical output.
