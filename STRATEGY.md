# Strategy — Draw the Cutest Puppy

## Concept
A single golden puppy face, front-on and filling the frame, caught mid-happy-pant
with its tongue out — the classic "aww" moment, shown in one glance rather than
explained. No text, no props, no body to dilute the face: the whole 1024×1024
canvas is one puppy portrait, so the judge's eye lands on the puppy instantly.

## First-glance cuteness
- **Oversized features, baby proportions.** Huge round eyes and a wide, tall
  head dominate the frame, with a small nose and mouth set low — proportions
  that read as young and harmless and trigger the cute response in a second.
- **Direct eye contact.** Both eyes face the viewer, each with a large white
  catch-light plus a smaller sparkle, so the puppy looks alive and engaged.
- **The tongue.** A pink tongue sticking out signals a happy, playful puppy;
  it is the single most charming detail and breaks the face's symmetry just
  enough to feel natural.
- **Warm palette.** Creamy background fading from pale cream to peach, golden
  fur, a pale cream muzzle, pink blush cheeks and a warm brown-pink nose keep
  everything in one sunny, soft family, with gentle bokeh and a sun glow for
  warmth without clutter.

## How it is drawn
`main.py` draws the puppy entirely with code — no photo, no copied artwork,
no third-party library. Stdlib only (`math`, `struct`, `zlib`): a small
vector-style rasteriser of ellipses, circles, capsules and bezier strokes
with soft anti-aliased edges, layered back to front (glow and bokeh, floppy
ears, head, muzzle, tongue, nose, mouth, eyes, blush). The PNG is
hand-encoded byte by byte (IHDR/IDAT/IEND, zlib level 9) to
`/output/entry.png`. Fully deterministic — no randomness, no time, no network.

## Edit pass
The head and eyes were enlarged by about 10% after the first render so the
face fills more of the frame and the eyes read even bigger at first glance.
A bottom paw and a ground shadow were removed: they pulled attention away
from the face and added clutter at the bottom edge, and the portrait is
stronger as a pure close-up.
