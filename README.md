[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/seventhflooroffice-beep/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/seventhflooroffice-beep/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Day — Saturday 5 December 2026

An entry for the make.fun bounty **"Sum up 5 December's world news in one
image"** (`news-image-20261205`).

The image sums up the world news of **Saturday 5 December 2026** in a
single 1024×1024 picture. This edition changes the design after the
3 December edition's result (15,126th of 17,057): instead of a purely
typographic newspaper page, it leads with a drawn scene — the Kaniv dam
on the Dnipro — beside a locator map of Ukraine (Kyiv, Kaniv and
Zaporizhzhia pinned on the river), keeps the story count low (one top
story, three secondary stories, two briefs), puts a source tag on every
story, and uses large type so headlines stay legible at 300px.

## The day's stories shown

Top story — Russian missile and drone attacks hit Ukraine, killing at
least 12 people; the Kaniv hydroelectric power station on the Dnipro
was a primary target. A drone struck people gathered around a Christmas
tree in Zaporizhzhia, injuring five, two of them children.

Secondary stories — militants attack the Reko Diq copper mine in
Pakistan (eight civilians killed, three of them foreigners) · 26 killed
in a truck fire inside a tunnel in Fujian, China · the Fort Hood
shooter is executed by a U.S. military firing squad, the first since
1945.

Briefs — Gambia votes with marbles as President Barrow seeks a third
term · the MI6 chief says over 600,000 Russian troops have been killed
in Ukraine (the agency's estimate, given at the Doha Forum).

Also today — Gaza flooded · OpenAI and Anthropic flag a cryptography
flaw.

All wording follows the day's news reports as published on 5 December
2026; claims that could not be independently verified are labelled as
claims, and nothing is added, forecast or dramatised beyond the headlines
as reported.

## How it works

- `main.py` (Python 3.13, standard library only) is the entry program. The
  grading sandbox installs nothing and has no network, so the finished
  image ships as an asset: `main.py` verifies `assets/entry.png` (PNG
  signature, at most 1 MiB, at most 1024×1024) and copies it byte for byte
  to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`). It runs
  twice and both runs write identical bytes.
- `assets/entry.png` — the finished image: 1024×1024 PNG.
- `design/build_image.py` — the Pillow script that drew the image locally
  (precise typesetting and flat vector-style drawing only, no generated
  imagery, so no text can come out garbled). It is kept for transparency;
  the sandbox never runs it.

## License

MIT — see `LICENSE`.
