# Draw the Cutest Puppy

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/huahhhas/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/huahhhas/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A make.fun bounty entry: a program that draws one cute puppy image with
code and writes it to `/output/entry.png`.

## Run

```sh
python3 main.py            # writes /output/entry.png
OUTPUT_DIR=. python3 main.py   # writes ./entry.png (local test)
```

Pure Python standard library only — no network, no PIL, no extra files.
The PNG is encoded by hand (`struct` + `zlib`).

## The puppy

A warm golden cartoon puppy, drawn procedurally: a big round head with
floppy caramel ears, huge glossy eyes with highlights and little lashes,
pink blush cheeks, a shiny nose, a happy smile with its pink tongue
sticking out, and two little front paws. Soft pastel background with a
pink glow, floating hearts and tiny paw prints.

See [STRATEGY.md](STRATEGY.md) for how the drawing is built.
