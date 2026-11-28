# World News, 27 November 2026 — EU Budget Summit Collapses

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/fatarichi/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/fatarichi/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One page of world news for Friday 27 November 2026, drawn in code — not a
photo. 40 dated stories across 10 regions, every one first reported on
27 November 2026.

- **3 heroes:** the EU budget summit collapses, Black Friday hits $13bn
  online as US markets rally, and the Steelers crush the Broncos 27–5.
- **10 illustrated mid stories**, each with its own drawn scene.
- **27 more stories** in the numbered ALSO ON list, a numbered world map,
  a UTC timeline, and a DATE CHECK that lists the stories left out on
  purpose (they happened on 25–26 November, not the 27th).

## How it is made

`render.py` (Python + PIL, Liberation Serif) draws `entry.png`
(1024×1024) from the story list in the script. `main.ts` copies
`entry.png` to `/output/entry.png`.

```sh
python3 render.py   # writes entry.png (deterministic: same sha256 every run)
```

Every story carries its source and a status label
(CONFIRMED / REPORTED / ONGOING). The image is drawn, not photographed.
