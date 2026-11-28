[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Iqblhkim/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Iqblhkim/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World in One Day — Friday 27 November 2026

A program that draws a one-page newspaper front page summing up the
world's news of Friday 27 November 2026: 36 stories across 6 regions,
every one dated to that day.

## What the page shows

- A navy top strip stating the premise: 36 stories, 6 regions, all dated
  Friday 27 November 2026.
- The masthead date in a thin serif face, a red rule, and a three-part
  red subhead (155 drones over Ukraine, two Italians killed in the Kuwait
  drone strike, North Korea cutting arms to Russia).
- A row of six big numbers: the 1,648,161 Russian troops lost since
  Feb 2022 (Kyiv's General Staff), the 155 drones fired overnight, the
  100,000 UK veterans contacted over readiness, the EUR45bn EU loan for
  Ukraine, the 12,000 Ebola cases in DR Congo, and the $12.9bn forecast
  US online Black Friday spending.
- A coloured region bar (Europe 10, Middle East 6, Americas 5,
  Asia-Pacific 12, Africa 2, World 1).
- Three lead stories with drawn scenes: the 155-drone night over Kyiv,
  Zelenskyy's warning of a new mass strike, and the drone strike on a
  Kuwait air-defence station.
- Twelve illustrated tiles (Pyongyang, Brussels, New York, Kinshasa,
  Gaza City, Washington, Helsinki, London, Jazan, Hong Kong, Tallinn),
  each with its own small drawn scene.
- A world map with numbered pins for the stories, an "Also on Friday"
  list of 21 more stories, a DATE CHECK box listing earlier-day events
  deliberately left out, and a sources footer.

## How it works

Pure Python 3.12 standard library only — no Pillow, no numpy. A
hand-written PNG encoder and a 5x7 pixel font draw the whole page.
Deterministic: two runs produce byte-identical `entry.png`.

```sh
MAKEFUN_OUTPUT_DIR=. python3 main.py   # writes entry.png (1024x1024)
```

## Status

Built and verified locally 27 Nov 2026 ~18:20 WIB. NOT submitted —
the image must be shown to the user first (image-entry rule).
Bounty: $100, top 50, closes 29 Nov 2026 07:00 WIB.
