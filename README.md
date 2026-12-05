# The Front Page — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/huangyaomian/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/huangyaomian/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A hand-drawn newspaper front page summing up Saturday 5 December 2026's
world news in one 1024x1024 PNG. `main.py` (Python 3.13 standard library
only, no network, no clock, no randomness) draws the page pixel by pixel
with a built-in 5x7 bitmap font and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png`.

## The six stories

1. **Bitcoin crashes below $50,000** — first time since August 2024; the
   crypto fear index hits a record low of 4 after a US warning about AI
   and quantum threats to encryption. (Decrypt, 4 Dec 2026)
2. **Bolton gets six months** — ex-Trump national security adviser John
   Bolton is sentenced to six months in prison for mishandling classified
   material, with a $2.25m fine in his plea deal. (BBC, 5 Dec 2026)
3. **Missiles hit Kyiv again** — Russian ballistic missiles kill 2 and
   wound 12 in evening strikes; Kyiv hits the Sverdlov explosives plant
   and Temryuk port. (Reuters, 4 Dec 2026)
4. **EU warns on Black Sea grain** — Commission President von der Leyen
   says Russian attacks on shipping put world hunger at risk.
   (EU Commission, 4 Dec 2026)
5. **Beirut's Friday of Rage** — a grenade wounds 3 soldiers on the
   airport road as Hezbollah's protests grip the capital.
   (Al Jazeera, 4 Dec 2026)
6. **Court clears firing squad** — the US Supreme Court refuses to halt
   the firing-squad execution of Fort Hood shooter Nidal Hasan, set for
   Saturday; the first US military execution since 1961.
   (Reuters, 4 Dec 2026)

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs write byte-identical PNGs (1024x1024, under 1 MiB).
