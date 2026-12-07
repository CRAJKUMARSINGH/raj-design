# Design casebook

The casebook uses the bridge archive to make legacy decisions traceable. A reviewer can see where an archived dimension or result came from and decide whether that precedent applies to the bridge under review.

Open **Design casebook** from the local RAJ-DESIGN home page. The first version shows five values each for SOM, SIRVAL, BEDACH high-level and BEDACH submersible. It checks the workbook SHA-256 against the source manifest and verifies the worksheet's project title, row label and unit cell before displaying a value. The JSON export includes the full stored value, workbook path, hash and cell references. The active calculation and saved project use their own inputs.

## Planned additions

The [fictional calculation fixtures](samples/archive-validation/calculation-fixtures.json) exercise survey section geometry, Manning flow, afflux, footing contact and measured takeoff. Their expected results are independent of any archived workbook cache. Run `python -m unittest -v test_redacted_calculations` to check these examples. A fictional run carries no engineering disposition for the corresponding archive case.

| Addition | What it does | Acceptance evidence |
| --- | --- | --- |
| Searchable archive inventory | Search the read-only archive by confirmed project, road or river, bridge type, workbook role, worksheet and known revision. Show byte-identical copies as aliases and record unreadable or unmapped files. Store the index locally. | Start with Kherwara SOM, Larathi SOM and the Ayad records. Confirm distinct project identities even when sheets or filenames look alike. Verify a second scan reports a changed file by hash and leaves archive files untouched. |
| Revision comparison | Compare selected values with their project identifiers, original units, cell labels, formulas and relevant geometry or load cases. Retain source values when normalising units and flag missing datums or unit definitions. | Distinguish SOM's 100.600 m workbook HFL from HFL alternatives in the Kherwara notes. Report SIRVAL's 10.80 m and 11.20 m c/c records with provenance. Identify original, cached and replayed values. |
| Dependency review | For a broken workbook link, show the target, local candidates, dependent calculations, and reasons each candidate was accepted for replay or withheld. Record the reviewer's decision and supporting drawing or note. | Reproduce the 4.2 m Ayad conflict, the 3.6 m replay basis and the 3.8 m SOM drawing dimension. Verify active inputs require an explicit decision. |
| Evidence in design reviews | Attach a reviewed comparison to the relevant report section and save the evidence with the project. Flag it when its source hash or active design basis changes. | Reopen a project offline and recover the same source identity and decision history. Perturb the active input and check that results update and dependent comparisons are flagged for review. |
| Regression cases | Turn a reviewed precedent into a repeatable check for a named engineering function, with input units, expected values, tolerance and the supporting formula or drawing. | Independently reproduce the case, check a boundary condition and changed input, and keep source comparisons traceable in test results. |

Build the inventory and revision comparison before adding automated precedent suggestions. The archive analysis found 236 workbooks, of which 234 could be read in the current scan. Prioritise verified cases that can close existing gaps in loads, skew, foundation behaviour and detailing.

The [design options and drawing coordination plan](DESIGN-OPTIONS.md) uses the casebook evidence to compare project alternatives and follow a change through calculations, drawings, bar schedules and estimates.
