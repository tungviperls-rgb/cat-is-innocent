# Strategy — The Cat Is Innocent

## Concept
One visual clue carries the joke: a big orange tabby sits dead-center,
prim and saintly — eyes serenely closed, chin up, blush cheeks, front
paws neatly together — while its long tail curls around its right side
and the tail tip is still hooked through the string of five plump red
sausages trailing in an arc across the floor. The cat's face says
"not me"; the tail says otherwise. No text anywhere in the image.

## Why this gag is fresh
The crowded field for this prompt leans on halos, blue pawprints, empty
fishbowls, cake bites, toilet-paper trails and tipped plants. A stolen
sausage string is a classic cartoon theft that none of those use, and
hooking it on the tail (not the mouth or paws) makes the evidence
incidental — the cat genuinely seems not to have noticed, which is
funnier and more "innocent" than a cat caught mid-bite. The sausages
are huge, red and evenly spaced along the bottom edge, so the clue
reads instantly at thumbnail size against the teal floor.

## Composition
- Bold flat shapes, dark-brown outlines, high contrast (orange cat /
  cream wall / teal floor / red sausages).
- Cat fills most of the frame; sausage arc anchors the bottom.
- Serene closed-eye curves + blush sell the false innocence.

## Gate compliance
- Pure Python stdlib: own rasterizer (ellipses, polygons, capsules,
  arcs) at 2048x2048 supersampled, box-downsampled to 1024x1024;
  PNG encoded with zlib/struct. No Pillow, no network.
- Writes `/output/entry.png` (creates `/output` if needed; falls back
  to `./entry.png` only if `/output` is unwritable).
- Output: 1024x1024 PNG, well under the 1 MiB cap (~36 KB).
- Verified grader-style: `python3 -S -P -s main.py`, image viewed.
- Revision in-session: fixed coiled flank stripes to diagonal dashes
  and redrew the tail in front of the haunch with a clear hooked tip
  so the evidence cannot be missed.
