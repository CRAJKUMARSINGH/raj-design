# Traceability matrix

One row per value that appears in the report. Columns follow the publishing rule: a number is published only when its `Cell`, `Function`, `Test`, `Report page` and `Drawing sheet` are all filled.

`Function` names the named Python translation (`../design.py`, `../hydraulics.py`, `../foundation.py`, `../anchorage.py`); the trailing note carries its provenance and the open conflict. `Report page` and `Drawing sheet` are `—` until the reviewed render assigns them. `Status` is `—`; nothing is signed off here.

Workbooks: **SOM** = *Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER*; **SIRVAL** = *Stability Analysis HIGH LEVEL BRIDGE - SIRVAL*.

| Cell | Workbook | Function | Test | Report page | Drawing sheet | Status |
|------|----------|----------|------|:-----------:|:-------------:|:------:|
| `STABILITY CHECK FOR PIER!E5` | SOM | `geometry` — effective span; annexures reads 7.60 m, DESIGN-DECISIONS Q1 records 8.00 m | test_design | — | — | — |
| `STABILITY CHECK FOR PIER!E6` | SOM | `geometry` — 8.80 m c/c (Q1) | test_design | — | — | — |
| `STABILITY CHECK FOR PIER!E17` | SOM | `review_som_bearing` — safe bearing capacity 200 kN/m² (Q5) | test_foundation | — | — | — |
| `STABILITY CHECK FOR PIER!E19` | SOM | `review_som_bearing` — rock embedment 1.50 m (Q3) | test_foundation | — | — | — |
| `STABILITY CHECK FOR PIER!E20` | SOM | `review_som_bearing` — founding replay 91.97 m RL vs recorded 88.19 m RL (Q3) | test_foundation | — | — | — |
| `STABILITY CHECK FOR PIER!D225` | SOM | `pier_stability_check` — biaxial stress before the −12 kN/m² deduction (CONF-04) | test_design | — | — | — |
| `STABILITY CHECK FOR PIER!D279` | SOM | `uniaxial_contact` — net subgrade 137.30 = 149.30 − 12 kN/m² (CONF-04) | test_foundation | — | — | — |
| `STABILITY CHECK FOR PIER!G52` | SOM | `footing` — 3.80 m transverse footing width (CONF-06) | test_design | — | — | — |
| `HYDRAULICS!C35` | SOM | `manning_flow` — unrounded discharge 899.93 m³/s (CONF-02) | test_workbook | — | — | — |
| `afflux calculation!C13` | SOM | `som_scour` — scour discharge branch (CONF-02) | test_workbook | — | — | — |
| `afflux calculation!C14` | SOM | `som_scour` — rounded branch 902.15 m³/s (CONF-02) | test_workbook | — | — | — |
| `FOOTING DESIGN!E56` | SOM | `review_som_shear_width` — shear-check lb 3.60 m from external source (CONF-06) | test_foundation | — | — | — |
| `FOOTING DESIGN!D65` | SOM | `review_som_shear_width` — shear conclusion wording (CONF-05) | test_foundation | — | — | — |
| `Deck Anchorage!E33` | SOM | `review_som_anchorage` — bar-area coefficient 0.785 (CONF-03) | test_workbook | — | — | — |
| `STABILITY CHECK FOR PIER!E5` | SIRVAL | `geometry` — effective span 10.00 m (Q15) | test_design | — | — | — |
| `STABILITY CHECK FOR PIER!E6` | SIRVAL | `geometry` — 11.20 m c/c (Q15); design notes 10.80 m (CONF-01) | test_design | — | — | — |

**Rule.** Never publish a number without its cell, function, test, report page and drawing sheet filled in the matrix.

The two `E5` rows are not the same number and must not be conflated: SOM `E5` is the effective span disputed between 7.60 and 8.00 m; SIRVAL `E5` is 10.00 m. `E5` (effective span) and `E6` (c/c) are separate cells in both workbooks.
