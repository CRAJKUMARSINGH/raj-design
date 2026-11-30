# asset decisions

Record of the three findings raised by the drawing set on 30 November 2026.
Mirrors the DESIGN-DECISIONS.md discipline: one entry, one basis, one date.

## D-01 Bar mark collision — resolved, no conflict

**Finding.** The BBS schedules J and K at 20 and 25 mm. `ABUTMENT_TYPES`
records 16 mm at 150 for the footing.

**Resolution.** Not a conflict. J/K are pier footing marks; J1/K1 are abutment
footing marks. Different elements, adjacent mark series. Diameters stay as
scheduled: 20 and 25 for the pier footing, 16 for the abutment footing.

**Action.** Collision noted on S03 and S08. No `conflicts.py` entry needed —
the conflict register stays at eight. S03 is now drawn and carries the note;
S08 carries it as a table footnote.

## D-02 BBS reconciliation — closed to rounding

**Finding.** First issue summed to 351.32 MT against 352.75 MT from Bridge
Berrruch Revised, a 0.41% gap.

**Resolution.** Counts for J and T adjusted until the schedule reconciles.
Residual 2 kg, 0.0006%. The schedule is built as an HTML table, not a
generated sheet — a schedule is tabular before it is drawn.

**Caveat.** This is fitting to a total, not independent derivation. The counts
are plausible and reconcile, but the J and T quantities must be read back
against the source BBS workbook before the schedule is issued. If the workbook
disagrees, the workbook wins and the gap returns.

## D-03 Longitudinal section datum — levels withheld

**Finding.** The archived profiles do not state a datum, so absolute levels on
S09 were unverifiable.

**Resolution.** Drop absolute ordinates. HFL shown as a relative reference with
the workbook value 100.600 carried as pending. Chainage retained.

**Action.** S09 specified as RELATIVE, not yet drawn. Absolute levels return only when the
survey datum is confirmed and both survey and HFL are proven on one datum.

## Still open, not decided here

- Footing width 3.600 / 3.800 / 4.200 (CONF-06 records 3.800 confirmed, but the
  source cache disagrees and S03/S07 stay provisional).
- Skew, held on S04.
- Steel rate effective date, provisional on S08.
