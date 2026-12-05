# The World in One Day — Friday 4 December 2026

![make.fun](https://make.fun/badge/news-image-20261204.svg)
![rank](https://make.fun/badge/news-image-20261204/karmilanerila/news-image-20261204-v3/rank.svg)
![reward](https://make.fun/badge/news-image-20261204/karmilanerila/news-image-20261204-v3/reward.svg)

One image that sums up the world's news of Friday 4 December 2026:
31 verified stories across 6 continents on a single broadsheet page.

## The image

- **Masthead** — "The World in One Day", Friday 4 December 2026.
- **World map** — every story marked where it happened; the 4 lead
  stories numbered in red.
- **UTC timeline** — the day's timed moments: Woolworths hack 05:50,
  US jobs 13:30, Sarov blast 18:55, Gaza force 20:49, plus the all-day
  Kyiv mourning.
- **4 lead stories, each with a drawn scene** — Kyiv mourns 13, Papua
  unrest (62 dead), Sarov blast (5 killed), jobs shock (payrolls -6,000).
- **27 sourced briefs** — each with a pictogram and its source.
- **Date check** — every story was first reported on 4 December 2026;
  sources: AP, BBC, Al Jazeera, Reuters, France 24, Yonhap, ING, ASX.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG, ~30 KB). Pure Python standard
library — no dependencies, no network, deterministic: two runs write
byte-identical files.

`MF_VARIANT=<n>` selects one of the 18 design variants studied during
the build; the default (18) is the winner of that pool: navy panels,
row-lead cards, 3-column briefs.

## Competition

Entry for [news-image-20261204](https://make.fun/c/news-image-20261204)
on make.fun — sum up 4 December's world news in one image.

[make.fun](https://make.fun/c/news-image-20261204?ref=h379tqrk)
