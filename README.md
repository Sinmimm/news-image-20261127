# Friday 27 November 2026 in one image: 50 stories, 11 regions, 24 fields

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Sinmimm/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Sinmimm/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

**Submit title:** "Friday 27 November 2026 in one image: 50 stories, 11 regions, 24 fields — blockade runner stopped, Chinese stocks surge, Luxon a seat short"

## What this is

A front-page newspaper image summing up the world's news of Friday 27 November
2026: **50 stories** (4 heroes with a "why it matters" line + 11 illustrated
panels + 35 numbered briefs), **11 regions**, **24 fields**, a UTC timeline, a
day-in-numbers strip, a world map with numbered pins and leader lines, a DATE
CHECK box, and a HOW SURE trust legend. Every story happened or was first
reported on 27 November 2026 and is sourced in [STORIES.md](STORIES.md).

## How it is built

- `compose_frontpage.py` — draws the page with PIL (Python 3.12, Pillow 10.2).
  All illustrations are drawn programmatically (flat vector-style scenes); no
  photos, no downloads, no network, no randomness, no clock. Run it to
  regenerate `entry.png`:
  ```
  python3 compose_frontpage.py
  ```
- `main.py` — the entry program. It byte-copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). Deterministic: two runs
  write identical bytes.
- `entry.png` — the 1024×1024 image (≤ 1 MiB).

## Verified counts

- 50 stories, 15 illustrated panels, 35 briefs
- 11 regions: EUROPE 10 · E. EUROPE 3 · MIDDLE EAST 4 · AFRICA 5 · SOUTH ASIA 5 ·
  EAST ASIA 4 · SE ASIA 1 · OCEANIA 5 · N. AMERICA 6 · LATIN AMERICA 3 · WORLD 4
- 24 fields, counted from the stories (see STORIES.md header)
- THE DAY IN NUMBERS: 155 drones fired, 110 downed · +4.2% CSI 300 · 65 of 130
  NZ seats · €556bn Germany budget · 16 hunger hotspots · 114.81 Malinin ·
  123 Mackenzie deaths

## Date discipline

Stories first reported on 26 Nov or earlier (SAP job cuts, Kuwait drone deaths,
EU budget summit failure, US storm outages, UK budget, Europa League, Niger
attack) and stories not yet happened on 27 Nov (Spain's election, 29 Nov) are
excluded to the DATE CHECK box. The IRGC claim of tankers hit by mines in Hormuz
is unverified and is not used as a story.

## License

MIT — see LICENSE.
