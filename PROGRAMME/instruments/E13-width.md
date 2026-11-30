# E13 — Footing width record

Purpose: record the three footing widths in the source evidence, and the check the choice actually moves.
Owning week: W3.

**Status: template — no result asserted**

## Records

CONF-06 and DESIGN-DECISIONS Q9 selected 3.80 m. A choice is not a confirmation, and the three records are not equal.

| Record | Width (m) | Source | Status | Accepted? |
| --- | --- | --- | --- | --- |
| Reproduction target | 3.60 | original workbook `FOOTING DESIGN!E56`, external aqueduct source | reproduction target | — |
| Unsigned drawing | 3.80 | SOM pier footing plan `STABILITY CHECK FOR PIER!G52` and archived pier section | unsigned | — |
| Unexplained | 4.20 | Ayad file; cannot yet prove it belongs to this pier | unexplained | — |

## The check the width moves

The check the width actually changes is the pier footing shear — not the cap and not the abutment.

| Width (m) | Pier footing shear (N/mm²) | Tc (N/mm²) | Below Tc? |
| --- | --- | --- | --- |
| 3.60 | 0.0504 | 0.23 | — |
| 3.80 | 0.0561 | 0.23 | — |

Both are below Tc = 0.23 N/mm², so the verdict does not turn on the choice. This belongs on the page rather than being discovered in W9.

An earlier draft of this instrument quoted the cap (0.023) and abutment (0.010) figures in error. Those are not the check the width changes, and the corrected line stands.

The record stays open. The `Accepted?` column is left blank because a choice is not a confirmation.

## Cross-references

`./E18-effective-span.md` — runs before this record.
`../../conflicts.py` — CONF-06.
`../../DESIGN-DECISIONS.md` — Q9.
`../gates/G4.md` — engineering modules.
