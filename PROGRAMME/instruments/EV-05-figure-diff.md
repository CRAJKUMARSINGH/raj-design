# EV-05 — Figure diff / scan acceptance

Purpose: count the figure classes on each page and accept or reject the scan before it enters the set.
Owning week: W5.

**Status: template — no result asserted**

## Rule

Six figure classes are counted per page. A page never passes with a "minor" loss, because the reviewer has no way to know which dimension was minor. Reject on the first lost figure.

## Figure counts

| Page | Figure class | Present | Loss | Rescan setting |
| --- | --- | --- | --- | --- |
| — | Plan | — | — | — |
| — | Elevation | — | — | — |
| — | Section | — | — | — |
| — | Detail | — | — | — |
| — | Reinforcement layout | — | — | — |
| — | Notes / title block | — | — | — |

## Fix table

Each common loss maps to a RESCAN setting, not a redraw.

| Common loss | Rescan setting |
| --- | --- |
| Faded or broken lines | increase resolution |
| Lost hatching or tone | rescan in colour / greyscale |
| Dropped dimension text | reduce threshold |
| Skewed page | enable de-skew |
| Speckle / noise | enable despeckle |
| Clipped margin | rescan full page to the edge |

## Rejection

A page is re-scanned on the first lost figure. Loss is not graded minor.

## Cross-references

`../gates/G1.md` — output fidelity.
`../gates/G6.md` — deliverables.
