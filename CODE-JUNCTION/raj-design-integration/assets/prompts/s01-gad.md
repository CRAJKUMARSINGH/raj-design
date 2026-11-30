---
output: deploy/public/assets/drawings/som-kherwara-gad.svg
source: drawings.py schematic output
enrichment: plan, elevation and section added to the bare elevation
sheet: A1 §SHEET
bg: none, vector sheet
---

General arrangement drawing, three views on one sheet: half-plan below, elevation
above, typical cross-section at the right. Submersible bridge, 12 spans at 8.800 m
c/c, deck 7.500 m, overall 105.600 m. Piers 1.000 x 0.750 m on 3.800 m square
footings, 0.600 m thick. Cross-section shows deck slab 0.750 m, kerbs, and HFL
100.600 chain-dotted across the section. Grid lines A to M on the supports,
dimension strings on both axes, span numbers 1 to 12. Scale 1:100.

NEGATIVE: perspective, shading, colour, rendered concrete, people, scale figures,
dimension strings without ticks, north arrow pointing wrong.

ACCEPTANCE: 12 spans and 13 support grids; HFL reads 100.600; footing 3.800 m on
all plan callouts; nothing crosses the title block.

NOTE: this sheet is the one that replaces the generated attempt, which came back
with thirteen bays. Count the bays before accepting.

## Draft corrections (run of 30 November 2026)

The first generated draft failed on three points. Add these to the prompt body:

- Piers are straight vertical shafts on square footings. The draft arched the
  pier brackets out to the girders — kill the arch.
- Deck is a flat slab with parallel girder soffit lines. The draft added a truss
  top chord — kill the truss.
- Bay count came out at eight. State "twelve bays, thirteen grids" twice.

Sheet grammar, grid letters and title block were all correct. Keep them.
