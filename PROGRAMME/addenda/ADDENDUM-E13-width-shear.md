# Addendum E13 — Footing width / shear pair

**Status:** addendum to the E13 width record. Carried in the set so the change is visible rather than silent. All seven gates remain OPEN. All eight conflicts remain OPEN with decisions recorded for review.

## 1. What the earlier draft quoted

The earlier draft of E13 quoted the cap shear figure (0.023 N/mm²) and the abutment shear figure (0.010 N/mm²) as the pair a footing-width change acts on. Those figures belong to the cap and abutment sheets; they do not move with the transverse footing width.

## 2. The corrected pair

The check the footing width actually changes is the **pier footing** shear:

| Footing width | Pier footing shear | Tc | Verdict |
|---|---|---|---|
| 3.60 m | 0.0504 N/mm² | 0.23 N/mm² | below Tc |
| 3.80 m | 0.0561 N/mm² | 0.23 N/mm² | below Tc |

Both values are below the concrete shear capacity Tc = 0.23 N/mm². The verdict does not turn on the width selected.

## 3. Selected width

CONF-06 and DESIGN-DECISIONS Q9 select **3.80 m** — the pier footing plan dimension and the value carried by `STABILITY CHECK FOR PIER!G52`.

## 4. Provenance of the three widths

- **3.60 m** — original workbook `FOOTING DESIGN!E56`, taken from an external aqueduct footing source (a different project).
- **3.80 m** — `STABILITY CHECK FOR PIER!G52`; SOM pier footing plan and archived pier section drawing.
- **4.20 m** — the Ayad bridge footing (`design of Pier Footing ayad bridge.xls`); a different bridge, not this pier.

## 5. Disposition

The corrected shear line is carried as this addendum rather than by silently editing the template, so the revision is auditable against the earlier draft. The width selection remains recorded for review; this addendum does not close CONF-06 or CONF-05.
