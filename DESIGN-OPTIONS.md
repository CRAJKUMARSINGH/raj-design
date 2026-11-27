# Design options and drawing coordination

Build a workspace where an engineer can branch a saved bridge design, change a defined input, and see which calculations, drawing dimensions, bar schedules and estimate lines that change affects. Each option carries its own assumptions and evidence. The existing casebook supplies precedents, the intake workbook supplies project data, and saved runs record the results.

## Working SOM comparison

Open **SOM flood-level options** from RAJ-DESIGN when the sample bundle is installed. To build it, run `.venv\Scripts\python.exe design_options.py output/som-hfl-options-reviewed --baseline samples/SOM-audit.json`. The same bundle can be opened directly via its `index.html`, and includes the baseline, two workbook replays, reports, elevation drawings, CSV and JSON comparisons, and copies of the archived notes. A supplied baseline JSON can retain the other supported SOM overrides. Use a new output folder for additional runs.

## Working BEDACH drawing issue check

Open **BEDACH drawing issue check** from the home page. Rebuild it with `.venv\Scripts\python.exe bedach_issue.py output/bedach-issue --archive "E:\BRIDGE DESIGN"` in a checkout without that output folder. The bundle contains the exact evidence bytes, hashes, worksheet and drawing references, and HTML, JSON and CSV. It flags missing or changed files and withholds comparisons that depend on them. The November 2025 GAD and BBS can be inspected alongside the January 2026 abutment sheets. The latter remain separately issued evidence pending revision confirmation.

## Next addition — review and supersede an issue

Add dated engineer dispositions for each discrepancy, tied to the compared file hashes. On a new dispatch, report which checks can carry forward and reopen those whose workbook, drawing or design basis changed. Start with the BEDACH support-spacing difference. Require a cited dimension axis and accepted baseline revision to close it. Verify that replacing a drawing invalidates its disposition, that the previous issue remains reproducible, and that a draft issue with missing evidence cannot display approval.

## Archive cases for the first release

| Case | What the archive shows | What the feature must demonstrate |
| --- | --- | --- |
| BEDACH submersible workbook and drawing | The file `CHITORGARH PWD/bedach bridge/DISPATCH 21 NOV 2025/gad_bedach.pdf` identifies a skew submersible bridge across the BEDACH River. It shows HFL 442.500 m, deck RL 442.630 m, a 10,000 mm right effective span and repeated 10,800 mm bay dimensions. In the submersible stability workbook, `STABILITY CHECK FOR PIER!E5/E6/E8/E21` gives 10.00 m right effective span, 11.20 m pier spacing c/c, HFL 442.50 m and deck RL 442.63 m. | Identify the three agreements and flag the bay dimension for review. Confirm the drawing axis and revision before treating the 10.80 m and 11.20 m records as interchangeable. Show which geometry, concrete and reinforcement records depend on that spacing. |
| BEDACH schedule issue comparison | The working and 21 November dispatch copies of `BAR BENDING SCHEDULE  BEDACH BRIDGE.xls` have different SHA-256 hashes. Parsed cell values agree across all five sheets. The pier footing schedule specifies shape dimensions, diameter and spacing in mm, cut and total lengths in m, and bar unit mass in kg/m. | Distinguish a changed file from a change in schedule quantities. Keep drawings, formulas and issue metadata available for separate review. Compare approved bar marks by element, face, direction and diameter with explicit units. |
| Kherwara SOM flood alternatives | The current `KHERWARA BRIDGE/KHERWARA NOTES.txt` records HFL 101.50 m for a 12-span concept. `KHERWARA BRIDGE II/INPUT/1KHERWARA NOTES.txt` identifies the same road and chainage but records HFL 99.50 m and a 10-span concept. The registered stability workbook gives HFL 100.60 m. | Branch the workbook baseline into two HFL-only runs using the mapped input. Display flow area, discharge, afflux, scour and elevation. Maintain source-specific geometry and revision history in the evidence. |

The BEDACH workbook and drawing match on project title, bridge type and three dimensions or levels. That establishes a basis for comparison. The dimension axis, governing revision and approval status still need evidence. The BBS comparison used stored cell values. Formula and drawing equivalence require their own comparisons.

## Build order

1. **Save and compare options.** Start with two SOM HFL branches. Each option stores the parent run, original inputs, overrides with units and reasons, model version and source hashes. Use the existing workbook replay, JSON and SQLite. Show baseline, option, difference and source in the same view. Give every result a calculation or review status.
2. **Coordinate drawings and quantities.** Add a small record for each reviewed dimension linking its workbook cell, drawing location, units, dimension axis, element and revision. Start with the BEDACH bay spacing and a pier-footing reinforcement set. Reuse the metre-coordinate DXF/SVG exports and measured takeoff. Track the rate schedule's effective date so the comparison can isolate changes in quantity from changes in rates.
3. **Follow a change through the design.** Record which inputs feed each calculation, drawing and takeoff. A changed HFL should refresh its mapped hydraulic stages and elevation. A changed bay spacing should flag any dependent live loads, footing cases or details whose recalculation is unavailable. Report those items as pending and keep the last reviewed values traceable to their own option.
4. **Publish the design decision.** Add an A4 landscape report annexure showing options, evidence, governing results, quantity and cost changes, discrepancies and the recorded review decision. Export the same comparison in JSON and CSV. Keep baseline and alternative bundles reopenable on a clean offline Windows installation.
5. **Advance toward semi-automatic design.** Use verified precedents to suggest trial dimensions for an engineer to review. Enable recommendations or optimisation when the candidate has complete applicable checks and a comparable cost basis. Keep source-backed legacy results and the selected design standard visible in the review.

## Acceptance tests

- Reopen the three SOM runs after a restart and reproduce each supported output from the saved inputs. Check that the baseline workbook, report and drawings still match their saved hashes.
- Verify that BEDACH's levels and effective span match across the drawing and workbook, that the bay dimension is flagged, and that a look-alike BEDACH project on the Syphon Tiraha–Bedla road stays outside this comparison.
- Verify that the two archived BBS copies are reported as different files with matching cell values. Alter a bar count in a disposable fixture and verify that affected quantities and cost references are flagged. Check mixed mm/m inputs and inconsistent unit labels.
- Compare two estimates at a fixed rate schedule, then vary only the rate date. Display quantity and rate effects with their respective basis. An unpriced item leaves the comparison total incomplete.
- Verify that missing load cases, source conflicts or unsupported structural checks keep a proposal in review. Confirm that each flagged result and its evidence survive PDF and JSON export.

The first build milestone is the SOM HFL comparison, which exercises existing calculation bindings. BEDACH drawing and BBS coordination follows once the source records have been mapped. This plan adds no completed items to the V1.0 release checklist.
