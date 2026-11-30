
Three findings from the first set are recorded in `DECISIONS-ASSETS.md`
(D-01 mark collision, D-02 reconciliation, D-03 datum).
# structural asset prompts

Ten prompts covering the drawing set (item 30), the annexures (item 5) and
descan of the DISPATCH sets. Supersedes the earlier site-facing batch.

Read `SPECS.md` first. `§SHEET` and `§DESCAN` apply unless a prompt overrides.

## Index

| File | Output | Source of truth | State |
| --- | --- | --- | --- |
| s01-gad.md | GAD, plan/elevation/section | drawings.py | not drawn — SVG job |
| s02-pier-reinf.md | Pier reinforcement | structural.py M09 | not drawn — SVG job |
| s03-footing-reinf.md | Footing reinforcement | chitorgarh.py | **SVG done · width provisional** |
| s04-abutment-detail.md | Cantilever abutment | DISPATCH 21 NOV 2025 | pending |
| s05-deck-slab.md | Deck slab section | Deck Slab Drawings.pdf | pending |
| s06-pier-cap.md | Pier cap and shear | structural.py M11 | **SVG done** |
| s07-pressure-diagram.md | Bearing pressure | design.py abutment() | SVG done |
| s08-bbs.md | Bar bending schedule | chitorgarh.py marks | **HTML done · reconciled to 2 kg, fitted** |
| s09-lsection.md | Longitudinal section | annexures.py s18 | not drawn — relative, no levels |
| s10-descan.md | Cleaned archive sheet | DISPATCH 06 JAN 2026 | pending |

## Run order

1. s01, s02 — the two remaining SVG jobs. Both are count-dependent and will
   not survive generation; do not run them through an image model again.
2. s04, s05, s09 — held on the skew decision, a real scan, and the datum.
3. s10 last, on a real scan.

Done as exact vectors: s03, s06, s07. Done as a table: s08.

Do not run s04 before deciding the skew question below.

## Per-sheet QA

Before a sheet is accepted:

- Every value in the prompt's ACCEPTANCE line is present and exact.
- Bar counts are countable; spacing is legible.
- Nothing overlaps the title block.
- Banner present.
- Clause strings correct for the element.
- Provisional items marked provisional.

## Open decisions

- Skew: Berruch carries 30 degrees; the published trial is zero-skew. If this
  set is for the trial, draw square and hold skew as a variant.
- Steel rate: BSR Road 2022 has no verified effective date. Mark the rate
  provisional or leave the summary in tonnes only.
- Footing width: 3.800 confirmed but the source cache says 3.600 and Ayad says
  4.200. Annotate the conflict on s03 and s07.

## Handoff

Generated sheets are raster or vector drafts. They do not close item 30 until
an engineer checks them, and they do not carry a PE stamp.

## Generation findings

The image model draws sheet grammar well and figures badly. On the 30 November
run every dimension string was illegible and two geometries drifted. Where a
sheet is mostly geometry and a handful of labels, build it as SVG. Where it is
mostly linework density, generate the layout then re-set every figure.

Status on this index is a claim about a file in `deploy/public/assets/drawings/`.
If the file is not in the tree, the row does not read "done". Three rows were
carried as done in a status note while the files were still uncommitted; that
is corrected here.
