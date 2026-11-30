---
output: deploy/public/assets/drawings/annex-<sheet>.png
source: DISPATCH 06 JAN 2026 FOOTING REINFORCEMEN.pdf, standard slab set
enrichment: none, cleaning only, then re-embed as an annexure
sheet: keeps original format
bg: yes, §DESCAN full spec
---

Clean a scanned reinforcement sheet: deskew, crop to trim, kill the grey paper to pure
white, despeckle, threshold the linework solid, rebuild any faint pencil annotation at
30 percent grey, keep every dimension figure and bar mark. Output 1-bit 400 dpi. Do
not redraw, do not re-letter, do not change any number.

NEGATIVE: redrawn geometry, changed figures, filled hatch, greyscale, rotation,
cropped dimensions.

ACCEPTANCE: all dimension figures present and legible at 100 percent; background pure
white; no paper tone in the corners; skew under 0.2 degrees.

NOTE: run this last, on a real scan, and diff the figure list against the original
before embedding. A descan that silently loses a dimension is the worst outcome in
the set.
