# E02 — Code applicability memo

Purpose: fix one dated code edition per clause, set against the tender.
Owning week: W2.

**Status: template — no result asserted**

Scope: CONF-08, and the code-edition line of the reviewer's checklist (item 21).

## Section 0 — Tender date

Code editions attach to the tender, not to today. One date settles most rows on its own.

| Field | Entry |
| --- | --- |
| Tender date | [date] |
| Source of the date | — |

If the owner cannot supply the tender date, the default is the legacy set with the date stated as unknown.

## Vocabulary

Every row carries one of `LEGACY-GOVERNS`, `CONTEMP-GOVERNS`, `PARALLEL-PUBLISH`, `EDITION-UNCONFIRMED`. An empty row is valid and prints as `EDITION-UNCONFIRMED`. The vocabulary forces a choice instead of a shrug.

## Clause rows

| Clause | Subject | Legacy edition | Contemporary edition | Applicability question | Verdict |
| --- | --- | --- | --- | --- | --- |
| C-01 | Concrete design method | IRC:21-1987 | IRC:112-2020 | If IRC:112-2020 governs, the working-stress-method checks in report sections 5, 6 and 8 die; that is a method change, not a citation change, and it gets its own re-run rather than a swapped string. Does IRC:112-2020 govern? | — |
| C-02 | Vehicular live load | IRC:6-1966 | IRC:6-2017 | The 788.27 kN reaction is an IRC:6-1966 product and does not survive IRC:6-2017. Which edition applies? | — |
| C-03 | Foundations and SBC | IRC:78-1983 | IRC:78-2024 | Does the foundation design basis move to IRC:78-2024? | — |
| C-04 | Load combinations | IRC:6-1966 | IRC:6-2017 | Do the load combinations and safety factors hold their working-stress basis? | — |
| C-05 | Seismic design | — | IRC:SP:114-2018 | Does the wind-governed seismic basis hold, or does IRC:SP:114-2018 apply? | — |
| C-06 | Ductile detailing | IS 13920:1993 | — | Does the confinement and tie detailing follow IS 13920:1993 as written? | — |
| C-07 | Hydraulics and scour | — | — | Does the hydraulic and scour basis have a confirmed edition? | — |
| C-08 | Serviceability (crack width, cover) | IRC:21-1987 | IRC:112-2020 | As C-01: if IRC:112-2020 governs, the serviceability checks change method and need their own re-run. Which basis applies? | — |

## Code sets

- Legacy set: IRC:21-1987 / IRC:6-1966 / IRC:78-1983.
- Contemporary set: IRC:112-2020 / IRC:6-2017 / IRC:78-2024.

The legacy set remains the working basis. The contemporary set runs as a parallel column, never a silent replacement.

## Cross-references

`../REPORT-CONTENT-PLAN.md` — sections 5, 6, 8.
`../gates/G2.md` — computational fidelity.
`../../conflicts.py` — CONF-08.
