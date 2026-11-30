# E04 — Datum record

Purpose: record the level each calculation is measured from, so no value is carried forward without its datum.
Owning week: W4.

**Status: template — no result asserted**

## Rule

The datum is stated explicitly as `DATUM ESTABLISHED` or `RELATIVE`. It is never left implicit. A value carried forward without its datum is a value carried forward on an assumption.

## Datum declaration

| Declaration | Entry |
| --- | --- |
| Datum state (`DATUM ESTABLISHED` / `RELATIVE`) | — |
| Datum reference (benchmark / assumed) | — |

## Level rows

| Level | Value | Datum | Established? |
| --- | --- | --- | --- |
| Survey benchmark | — | — | — |
| Chainage datum | — | — | — |
| Bed-level datum | — | — | — |
| Founding-level datum | — | — | — |
| HFL datum | — | — | — |
| Deck-level datum | — | — | — |

These six rows are the ones that always get skipped.

## §4 — Founding level

DESIGN-DECISIONS Q3 records founding on rock at 88.19 m RL. The replay gives 91.97 m RL at `STABILITY CHECK FOR PIER!E20`, with 1.50 m embedment at `E19` — a 3.78 m gap. This is handled as a datum problem, not a footing dimension, and it lands here before W4 can close. A founding level on one datum and a bed profile on another gives a foundation depth that is plausible and wrong.

## Mixed-datum flag

| Check | Flag |
| --- | --- |
| 0.05 m common-chainage disagreement | — |

Mixed datums produce a wetted area that looks right and is not — worse than a withheld one. The 0.05 m common-chainage disagreement catches mixed datums.

## Cross-references

`../../DESIGN-DECISIONS.md` — Q3, Q4.
`../gates/G1.md` — output fidelity.
