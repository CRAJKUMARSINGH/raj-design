# E18 — Effective span record

Purpose: reconcile the two readings of the effective-span cell before any span-dependent check runs.
Owning week: W3 — runs before E13.

**Status: template — no result asserted**

## Discrepancy

`annexures.py` describes `STABILITY CHECK FOR PIER!E5` as 7.60 m effective span. DESIGN-DECISIONS Q1 records the same cell as 8.00 m right effective span. `E6` is 8.80 m c/c. The two have been conflated at least once.

| Reading | Value (m) | Source | Type (typed/formula) | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| Effective span, reading 1 | 7.60 | `annexures.py` description of `E5` | — | — | — |
| Effective span, reading 2 | 8.00 | DESIGN-DECISIONS Q1, `E5` | — | — | — |
| Span c/c | 8.80 | `E6` | — | — | — |

## Bearing arithmetic

8.80 − 7.60 = 1.20 m, and SIRVAL's Q15 pair is 10.00 / 11.20 m, also 1.20 m. So 7.60 m is what a 1.20 m bearing gives, and 8.00 m implies a 0.80 m bearing. It is a bearing-width question and settles when a bearing seat is dimensioned.

## Decisive test

Read `E5`. If it is a typed figure it is an assumption; if it is a formula it names its own basis and answers the question itself.

The record stays open until `E5` is read.

## Consequence

Deck moment goes with the square. 8.00 against 7.60 is +10.8% into every span-dependent moment, then into pier stability and footing pressure.

## Ordering

E18 runs before E13 (`./E13-width.md`). If the effective span is wrong, the footing pressure and shear strip are computed against the wrong lever arm, and the width question is asked of a number that has already moved.

## Cross-references

`../../annexures.py` — description of `E5`.
`../../DESIGN-DECISIONS.md` — Q1, Q15.
`../../conflicts.py` — CONF-01.
`../gates/G2.md` — computational fidelity.
