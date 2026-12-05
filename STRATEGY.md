# Strategy — Draw the Cutest Puppy

## Goal

Make the viewer say "aww" at first glance. The judge compares images
pairwise and picks the cuter one, weighing first-glance cuteness, then
craft, originality and fit to theme. So the whole design is aimed at one
thing: a single, instantly readable, maximally charming puppy face that
fills the frame.

## Approach

A flat, warm cartoon style drawn procedurally with a small scanline
renderer written from scratch in `main.py` (pure Python stdlib, no PIL,
no network):

- **Canvas + shapes.** A 1024x1024 RGB bytearray with span-based fills:
  ellipses/discs (analytic row spans), even-odd scanline polygons
  (floppy ears as rotated-ellipse polygons, the nose, the hearts),
  thick lines and arcs (smile, lashes, brows, toe lines). Every span
  blends fractional edge pixels, so shapes get smooth anti-aliased
  edges without any image library.
- **PNG writer.** Hand-rolled: IHDR/IDAT/IEND chunks via `struct`,
  scanlines with filter 0, `zlib.compress` level 9. Flat colours
  compress very well (~60 KB, far under the 1 MiB gate).
- **Deterministic.** Fixed constants only — no randomness, no time, no
  environment input — so two runs produce byte-identical PNGs.

## Composition (why this puppy is cute)

- **Face-first framing.** One huge round head (r≈300 of 1024) dead
  centre, body and paws peeking out below — the face is the whole
  picture, nothing to decode at a glance.
- **Oversized glossy eyes.** The classic cute trigger: big dark eyes
  (r≈58) with large white highlights, a lash line, three little
  lashes and soft happy brows.
- **Floppy ears.** Long caramel ears hang down both sides of the head,
  drawn behind it with a darker inner ear for depth.
- **Warm golden fur** on a cream-to-peach gradient background with a
  soft pink glow halo, so the puppy pops while the palette stays cosy.
- **Blush cheeks, shiny nose, tongue out.** Pink blush ovals, a plump
  rounded nose with a shine spot, a smile, and a pink tongue sticking
  out — the "happy puppy" signal.
- **Accents.** Floating pink hearts, tiny paw prints and polka dots
  fill the empty corners without competing with the face; two cream
  front paws with toe lines ground the puppy at the bottom.

## Verification

Run twice with `OUTPUT_DIR` set locally: both runs produce a
byte-identical 1024x1024 PNG (~60 KB), well inside the gate
(1024x1024, ≤1,048,576 bytes), in ~2.5 s.
