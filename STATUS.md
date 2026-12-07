# RAJ-DESIGN review build

[Project objective, 35-item register and parallel workstreams](PROJECT%20OBJECTIVE.MD)

Verified on Windows x64, 27 November 2026, with CPython 3.12.14. The V1.0 acceptance gate remains open. The generated reports and drawings require independent qualified engineering review before construction.

## V1.0 progress

### Offline workspace audit and archive-evidence functions · 7 December 2026

A headless Chrome pass over the loopback site catalogued eleven interface defects, all now addressed. The review gate renders its Markdown as styled HTML with real links and tables instead of an escaped dump. Sample downloads appear only when the referenced artifact exists, the Chitorgarh reference is linked from the workspace, and the hero elevation's flood-level label is offset and haloed clear of the abutment lines. The legacy case selector no longer fails when a SOM override is still in the form: the SIRVAL and BEDACH replays lock their archived inputs, disable the override fields and ignore stray values. The legacy, geometry, takeoff and import forms redirect to a stable GET URL after submission, so a refresh repeats a GET rather than re-posting. The takeoff form documents its JSON fields and offers a load-example button. A stale unit-rate unpack in the priced bar-line measure was corrected. Error pages render as navigable HTML, and the favicon and inline SVG attachment disposition were fixed.

The archive-evidence workstream added hash-guarded workbook accessors `verified_xls` and `verified_xlsx`, footing-sheet formula recovery by similitude (`bedach_footing_repairs` and `bedach_abutment_footing_repairs`), preliminary pile-group load and capacity functions, a Lacey legacy scour check that names its IRC:6-1966 profile, and a Decimal-based archived rate fixture. Any cell whose donor dependency or sheet reference cannot be established is recorded as withheld rather than patched. The donor tests for Viroli, Larathi, Kherka piles, Kumbhalgarh, legacy loads and archived rates, the recovery perturbations and the gate-contribution audit remain open.

Windows CPython 3.11.9 passed all 255 tests in 119.723 seconds, and the loopback form, SQLite reload, PDF/JSON download and validation smoke checks exited clean. The archive-sheet and redacted-fixture checks passed on their own. The Markdown inventory guard now ignores the untracked `.kiro` tooling folder, and the three copy-based archive guards skip on a checkout without the private archive. These functions are preliminary and require independent engineering review before any design use.

### Archived live-load reaction benchmarks · 5 December 2026

Run `python legacy_reactions.py` in the Windows virtual environment to reproduce the private, hash-verified audit. The placement workbook cites IRC:6-1966 in its third-lane reduction note. The companion three-lane examples use an 18.8 m pier span and a 15.0 m abutment span. The abutment example lists tracked cases. The implemented force replay covers the wheeled example in each workbook and retains the archived units of t and t·m.

Eleven of 17 comparisons match the stored values. The six differences include the opposite-span pier reaction, the pier longitudinal reaction and the transverse reaction sum. The stored transverse components sum to 79.1085 t before rounding, while the independently recomputed components sum to 87.79 t. The 69.20 t and 30.80 t abutment reactions both reconcile. The placement sheet's 2.45 m two-lane Class A eccentricity independently reproduces both archived pier summary moments, 135.73 and 201.96 t·m. The two eccentricity cells printed beside those moments give different results.

The benchmark supplies review evidence. The applicable revision, width, axle placement and conflicting pier reactions still require resolution before transfer to project load cases. The run retained all three originals under `outputs/2026-12-05_195807_IST_legacy-slab-reactions/input/`. All 38 focused design, structural and Markdown-policy tests passed.

### Pier water-current discrepancy by member · 5 December 2026

Section 3 now ties each material member moment difference to the force cell and the corresponding archived moment cell. The audit records each member's signed difference and the total difference at each reference level. Longer review notes continue on a second page where needed.

The BEDACH high-level base comparison traces the 385.97 kN-m difference to the shaft. At the modified SOM HFL, the pier cap and shaft differences at the base are −1.09 and +3.42 kN-m, respectively, for a net +2.33 kN-m. The report directs reviewers to resolve these differences before using the moments in bearing checks. Legacy load combinations and their downstream results retain their archived inputs.

Windows CPython 3.11.9 passed all 249 tests in 176.643 seconds. An earlier discovery run failed the Markdown inventory check because the archive incorporation register and three local archive records were missing from the policy. The check now recognizes these records. The source hash manifest passed. The SOM baseline, modified SOM HFL, SIRVAL, and both BEDACH variants generated PDFs and recalculated workbooks with zero unresolved ordinary formulas. Modified SOM reported 601 differences against the archived baseline. The BEDACH high-level and modified SOM review pages were rendered and visually inspected. The pagination check recovered all 60 synthetic review notes across three pages. Evidence is in the 5 December `pier-member-moments-*` and `resume-verified` run folders.

All five run inputs match the registered workbook bytes. The generated XLSX packages passed the non-worksheet asset comparison, and the PDFs passed A4 landscape and review text checks. The two-page BEDACH submersible exhibit was visually inspected, including its continuation and closing review note.

The approved archive contains a candidate reaction table in `liveloadtyp.xls`, worksheet `Loads`, and separate three-lane pier and abutment calculation examples. Confirm table revision, vehicle cases, span and width applicability, legacy units and any coverage of tracked loading before using these examples as design inputs.

### Pier water-current forces and moments · 5 December 2026

Reviewed 26 archive workbooks with a pier stability sheet. Twenty-two exposed water-current labels and calculation blocks. The source review is in `outputs/2026-12-05_084853_IST_pier-current-source-review/`. The separate `waterforce.xls` example has normal and seismic scour cases, projected velocity components and varying pier widths. Its geometry and formula basis remain separate from the simpler legacy workbook blocks.

The generated SIRVAL and BEDACH pier sheets restore corroborated velocity components, pressure ordinates, deck/cap/shaft forces, moment arms, member moments and totals. The reconstruction requires agreement with stored results and preserves the historical angle and pressure conventions. BEDACH uses its own adopted design velocity at afflux B91/B92. SOM retains the HYDRAULICS C34 link. SIRVAL pier E15 is 2.683 m/s while HYDRAULICS C34 is 1.006 m/s, so E15 remains a documented independent archived input.

Section 3 and audit JSON independently sum member forces times their own lever arms at three levels in each direction. All four baselines match the longitudinal totals and flag differences in all three transverse totals. Archived transverse shaft rows reuse longitudinal force values. The largest BEDACH high-level base check gives 98.84 kN-m versus 484.80 kN-m printed. Adoption of corrected totals in bearing requires verification of the applicable velocity, projected area, direction and load combinations. Wind, debris, scour-sensitive or simultaneous oblique action cases and the owner's standard deck live-load reaction table remain open. Existing bearing and live-load baselines retain their archived basis.

The four Windows baselines in `outputs/2026-12-05_085827_IST_pier-final-*/` had zero differing or unresolved ordinary formulas. The pier block gained 119 inputs or equations in SIRVAL and 120 and 110 in BEDACH high-level and submersible. All 20 focused regressions passed.

### Live formula coverage and tracked-load recovery · 5 December 2026

Generated workbook audits identify every sheet's formula records, freshly evaluated reference formulas, stored numeric cells, unresolved formulas and formula records inside non-anchor merged cells. The report links to the audit. A sheet with fresh formulas may still contain archived results alongside legitimate fixed inputs.

Six BEDACH high-level tracked-load cells now use worksheet variables and explicit equations. The SIRVAL donor text and baseline values corroborate the restored equations and rounding. Increasing B56 and B87 from 79.63 to 90 in a test copy changed each of the six results. D64 changed from 5.71 to 6.48 and D94 from 20.17 to 22.80 in the archived load units. Full workbook replay recorded 789 matches and 38 reviews.

Both BEDACH estimate abstracts now calculate priced amounts and subtotals from local quantities and rates. Seven restored submersible general-abstract equations also link its subtotal to charges and grand total. The two BEDACH baseline totals remained INR 126,482,575 and INR 115,829,505. Increasing one submersible rate by INR 10 moved its grand total to INR 115,862,956 in the separate perturbation run. Final audit totals are 825 matches and 38 reviews for high-level, and 267 matches and 31 reviews for submersible, with zero differences or unresolved ordinary formulas in both. Non-anchor merged formula records are listed separately. OOXML assets and original source hashes verified. The focused suite passed 31 tests. Poppler rendered the coverage pages with its existing Symbol font notice.

Coverage found fresh reference-driven formulas on 24 of 26 SOM sheets, 14 of 27 SIRVAL stability sheets, 1 of 5 SIRVAL estimate sheets, 24 of 41 BEDACH high-level sheets, and 16 of 39 BEDACH submersible sheets. Counts include blank and reference sheets. The remaining engineering sheets include archived hydraulics, stability, reinforcement and measurement outputs. Recover each from an equivalent donor with verified dependency, unit and load-case mapping before treating it as live. Evidence is in the 5 December `live-*`, `bedach-tracked-perturb` and `bedach-cost-perturb` run folders.

### Archive findings in standard outputs · 4 December 2026

The CODE-JUNCTION brief is covered by the 324-file local review, approval of all nine recommendations and the private incorporation register. Standard workbook PDFs now link from the index to the relevant archive findings. The same findings appear in audit JSON. Preliminary bridge verification provides a PDF download in the offline browser, with calculated or withheld design checks and precedent selected by bridge type and alignment. Abutment enquiries include foundation and detailing review, with quantity and rate checks when an estimate is requested.

Windows verification covered the SOM baseline and BEDACH high-level PDFs and linked annexures, both with zero unresolved formula rows. Loopback downloads passed for square submersible, skew high-level and cantilever abutment trials. The focused suites passed 51 existing and report checks plus two selection regressions. The newly added pages were rendered for visual review. Evidence is under `outputs/2026-12-04_135131_IST_output-evidence-som/`, `outputs/2026-12-04_135130_IST_output-evidence-bedach/` and `outputs/2026-12-04_135400_IST_bridge-output-verified/`.

### Project checks in generated workbook reports · 4 December 2026

The main workbook PDF now includes project-specific review notes in the relevant sections. SOM reconciles the active flood level with HFL plus afflux and reports both anchorage area expressions. SIRVAL puts the two support spacings beside the arrangement. SIRVAL and BEDACH publish anchorage review requirements beside the calculation, and BEDACH adds measurement and rate verification notes to its estimate section. Each run retains the same notes in `audit.json` under `output_review`.

Five Windows report runs covered SOM baseline and changed HFL, SIRVAL, and both BEDACH variants. All had zero unresolved formula rows. Review pages were text-checked and rendered for all five. The five focused report and fictional-calculation regression tests passed. Poppler recorded its existing Symbol display-font warning. Engineering review remains required.

### Approved workbook incorporation · 4 December 2026

All nine recommendations from the 324-file review are represented in the local, Git-ignored approved archive. Twenty verified sources and 71 selected worksheet entries are registered. Ten BEDACH tabs matched across 2,078 stored cells and 405 formula locations, and four Larathi tabs matched across 2,990 cells and 1,071 formula locations. BEDACH dispatch and working schedules agreed across 781 populated stored cells. All 14 focused design and publish tests passed, and the existing source manifest passed. The incorporation plan and open engineering work are in [ARCHIVE-INCORPORATION.md](ARCHIVE-INCORPORATION.md). Evidence is in `outputs/2026-12-04_134330_IST_approved-workbook-evidence/`.

### Fictional calculation fixtures · 4 December 2026

The archive-inspired fixture suite exercises a rectangular survey section and Manning flow, rounded afflux and blocked openings, biaxial full contact and uplift, one-axis partial contact and the footprint edge, and a priced concrete subtotal with unpriced reinforcement. The values, references and rates are fictional. The three fixture tests and 24 existing design, foundation and takeoff tests passed on Windows. The archive-specific transfer checks and remaining engineering gates are open.

### Approved archive sheet verification · 4 December 2026

`archive_sheet_review.py` reads the private approval register and verifies originals in place. The Windows run under `outputs/2026-12-04_134138_IST_archive-sheet-evidence/` matched all 46 source hashes and indexed 35 workbooks across nine groups. The BEDACH working and dispatch schedules matched on all 781 populated stored cells across five sheets. Formula, formatting and embedded drawing equivalence remain open. Three Ayad response cells confirm the recorded wearing-coat unit and SBC corrections. The final drawing and calculation issue still requires confirmation. The JSON audit keeps source paths local. No active workbook calculation or rate binding uses this evidence.

Two focused tests verified source-hash gating and archive path boundaries. The existing Word archive suite passed three tests including Windows loopback artifact downloads. Redacted calculation fixtures and automatic report integration for the remaining cases are open.

### Approved Word archive benchmarks · 4 December 2026

Nine byte-exact original files from the five approved groups are recorded in `sources/word-archive/manifest.json`. The offline workspace's **Bridge archive benchmarks** action and `python word_archive.py` generate timestamped local runs with an A4 evidence report, separate Larathi preamble and BOQ report, CSV reconciliations and a JSON audit. The PDFs attach the original Word documents. Ayad checks evaluate the archived examples for conflicting values, incompatible units and missing evidence. They are regression fixtures for the archived case.

CHAP gives 0.03844 m raw afflux against 0.383 m printed and 0.04 m used in the flood-level addition. Parwan replays five pier and three abutment pressure cases, with three uplift holds. The footing strip gives 473.95 kN and 0.369 MPa against the archived 0.23 MPa limit. The circular-versus-rectangular pressure basis and cap reinforcement depth remain open. The cap note describes 225 mm while its arithmetic uses 750 mm.

The high-level BEDACH integration has 145 pages with the drawing applicability exhibit on page 90, linked from Section 11. The source grade discrepancy, 25 MPa labelled M30, remains open. The Larathi replay matches all nine BOQ amounts and the INR 32,657,507 historical general abstract. The joint-filler measurement gives 65.52 m2 from printed factors against 5.04 m2 used in the BOQ. A full Larathi design replay and the applicable site investigation remain open.

The full Windows suite passed 238 tests in 149.4 seconds. The final focused run passed 10 local HTTP, benchmark, BEDACH exhibit and publish tests after the last archive changes. Both used CPython 3.11.9. Original source hashes passed. The three archive benchmark pages, one Larathi page and the BEDACH exhibit were rendered and inspected. Evidence is under `outputs/2026-12-04_123229_IST_word-archive-benchmarks/` and `outputs/2026-12-04_122829_IST_bedach-word-exhibit/`. The release gates remain open.

### External-link log classification and applicability tolerance · 4 December 2026

The formulas evaluator's per-cell "Error in loading" warnings for archived `.xls` external links are captured on the `formulas.excel` logger instead of propagating to the console. Each `calculate()` run prints one classified summary line, and `run_workbook` records the distinct skipped references under `external_link_load_notices` in the audit metadata with classification `expected_archived_xls_external_links`. Pass/fail semantics are unchanged. The SIRVAL audit shows 210 skipped references in both the stability replay and the embedded estimate replay, matching the archived LABOUR/MATERIAL/PLANT & MACHINERY/ESTIMATE external workbooks. `has_changed_inputs` now compares numeric overrides with a 1e-9 relative/absolute tolerance so unit-conversion noise (for example `sbc_kpa / 10`) cannot falsely withhold the archived exhibits. Verification: 14 focused tests passed in 34.160 s, the loopback smoke passed 9/9 (`outputs/2026-12-04_082400_IST_windows-load-smoke/`), the SOM integration returned 2,258 matches and 33 review rows with the baseline exhibits retained, and the SIRVAL integration completed both replays with the classified notices recorded.

### Loopback smoke and applicability hardening · 4 December 2026

`verify_http.py --smoke` runs nine concurrent read-only probes against `/`, `/intake-template.xlsx` and an invalid run path, writes `smoke.json` under a timestamped `outputs/` record and is wired into the Windows review workflow before the unit suite. `has_changed_inputs` now treats an unreadable or malformed override address as a changed input, withholding the historical exhibits rather than failing the audit. All 235 unit tests, the full offline HTTP workflow and the smoke probes passed on the project virtualenv (Python 3.11.9).

### SOM baseline archive applicability · 4 December 2026

The report compares submitted SOM overrides with the original input cells before deciding whether to include historical drawing and slab exhibits. The distributed baseline JSON explicitly submits HFL 100.60 m, the archived value. That submission now retains the historical exhibits. Cases that change a mapped input continue to withhold them. The audit preserves the submitted overrides.

On Windows with Python 3.11.9, the baseline replay produced 103 pages and eight PDF attachments verified byte-for-byte against the supplied drawing files. The changed-HFL replay produced 91 pages and zero archived drawing attachments. Both reported zero unresolved formula rows. The arrangement shows the worksheet footing datum at RL 91.970 m on baseline page 74 and variant page 73. Evidence is in `outputs/2026-12-04_064155_IST_archive-baseline/` and `outputs/2026-12-04_064155_IST_archive-variant/`. The focused workbook and publish suites passed 11 tests.

### Live SOM pier footing datum · 4 December 2026

The SOM arrangement uses the recalculated pier footing level from `STABILITY CHECK FOR PIER!D109`. The report, SVG and DXF plot it between the outer pier axes and record the source cell in the audit. Changing rock embedment from 1.50 to 0.80 m moved the worksheet and plotted datum from RL 91.970 to 92.670 m. The rendered arrangement comparison and cell-to-DXF check are under `outputs/2026-12-04_061733_IST_footing-datum-rock/`. Both SOM replays completed with zero unresolved rows. All 234 unit tests and 31 source hashes passed after correcting an SVG label split. This is a level reference. Detailed foundation shape and reinforcement remain open.


### SOM preamble and abutment pagination

Pages 5–7 reflow the archived preamble prose across the A4 landscape text frame within the 15 mm margins. The AbutMENT Drawing worksheet now starts on its own page and scales as a unit so a row break cannot cut its worksheet drawing across two pages. The separately labelled historical attachments remain subject to their existing applicability rules. No design inputs or source files changed. Rendered verification confirmed pages 5–7 and the complete drawing on page 81. All 234 unit tests, Windows loopback, both SOM variant replays and 31 source hashes passed. The regenerated report is under `outputs/2026-12-03_214900_IST_som-page-layout/`.


### Shared A4 landscape PDF layout · 3 December 2026

The workbook publication, calculation register and abutment query now share a 15 mm content boundary on all four sides and running headers and footers in the margin bands. The calculation and query frames use zero extra padding, while worksheet columns, estimate tables and the reconstruction evidence scale to the usable width. Source PDFs retain their original geometry.

The Windows worktree passed 234 unit tests and the loopback HTTP suite. Seven supplied workbook scenarios completed with zero unresolved rows. Independent checks verified A4 landscape and margin-rule coordinates across 15 PDFs and 2,378 pages, verified regenerated OOXML assets, and matched all 31 original source hashes. Representative pages were rendered and inspected. Poppler still reports a display-font warning for Symbol. Evidence starts at `outputs/2026-12-03_185803_IST_pdf15-som/`.

No engineering gate closed. Detailed live geometry and founding-level bindings, verified input mappings and annexures, and the contemporary code profile remain open.


### Live SOM arrangement verification · 3 December 2026

The active arrangement now draws HFL from `STABILITY CHECK FOR PIER!E8` and flood level with afflux from `afflux calculation!F79` in the report, elevation DXF and elevation SVG. The baseline showed 100.600 and 100.830 m RL. The HFL variant showed 101.600 and 102.520 m RL. The deck top remained 101.600 m. The raw DXF line coordinates match the workbook and the rendered PDF shows flood level with afflux crossing above the deck. The plan span and width stayed fixed in the HFL experiment.

The SBC-only replay used 12 t/m². The active bearing screen changed from within to exceeding capacity and the workbook-derived waterline coordinates stayed fixed. Cached values changed in 603 cells in the HFL replay and three in the SBC replay. The baseline retains eight historical drawing attachments and five historical slab illustrations. Modified SOM reports withhold those references and identify the active schematic and missing detail evidence. The run evidence is under `outputs/2026-12-03_183910_IST_live-drawing-hfl/` and `outputs/2026-12-03_183911_IST_live-drawing-sbc/`.

Additional isolated workbook replays verified Manning roughness (0.033 to 0.040, discharge 899.930 to 742.442 m³/s), silt factor (1.50 to 1.80, mean scour 5.820 to 5.470 m), and rock embedment (1.50 to 0.80 m, pier footing RL 91.970 to 92.670 m) in calculated cells and published worksheet text or summaries. None of these six replay audits showed unresolved rows. The embedment variant has 37 review rows and requires engineering review. The isolated code commit passed 227 unit tests and the Windows loopback HTTP suite. All 31 source hashes matched.

Detailed pier, abutment and slab geometry, founding-level binding, and broader legacy input mappings still require independently verified source relationships. The separate geometry, composition and takeoff workflows do not automatically author changes into the legacy workbooks. No engineering gate closed.


### Archived service actions and footing evidence · 3 December 2026

The full Windows BSR replay passed 453/453 in 646.8 seconds. All designs remain Partial. The run retained 408 priced estimates, 801 PDF-traced prices, 376 matched pier pressures, 406 full-contact footing pressures, 30 exceedances and 15 uplift holds. It retained all 453 evidence indexes and the 408 Manning input reports. The foundation screen adds signed resultant offsets and the full-contact kern ratio. Interior biaxial uplift and settlement remain withheld. A resultant on or outside an edge is flagged separately.

The SOM replay records signed service actions and bearing utilisation from their worksheet cells. Independent corner arithmetic matched the 11 archived service cases. The upstream C17 live-load envelope matched 788.266 kN. The workbook-derived PDF has 106 pages, with the updated bearing table on page 50. These are archived review screens. Whole-bridge demand and resistance, verified biaxial redistribution, settlement and complete detailing remain open.

Measured footing inputs now generate a matching gross longitudinal section. Three HTTP cases checked dimensions, edge and interior uplift, and preservation of bars when thickness is absent. The 15 nominal-deck cases still lack measured thickness, counts and referenced BBS. The local measurement request register records the inputs due. All 229 unit tests passed. See `outputs/2026-12-03_172828_IST_synthetic-bridge-suite/` and `outputs/2026-12-03_172846_IST_som-archived-actions/`. No engineering gate closed.


### BEDACH skew evidence and incomplete takeoffs (3 December 2026)

The BEDACH high-level archive matches the verified legacy live-load formula chain and reproduces 788.266 kN at LL-ABSTRACT K2. Its 147-page workbook report publishes the archived 30-degree skew and the J7 cosine discrepancy on page 42. J7 is 0.866158094 against a recomputed 0.866025404. The benchmark records the discrepancy and withholds structural skew redistribution. The submersible archive has literal or different load-chain cells, so the independent assembly is withheld there. The SOM stale-summary perturbation regression remains in force.

An explicitly requested footing measurement with incomplete dimensions now leaves the priced subtotal and valid bar quantities available while withholding the total. The 15 deck-only synthetic cases still need measured footing thickness, counts, and referenced bar schedules. Their submitted footprints are retained in the measurement-request register. No rates were added or changed.

Evidence is recorded under `outputs/2026-12-03_173027_IST_bedach-high-skew-report/` and `outputs/2026-12-03_173028_IST_skew-contact-matched/`. All designs remain **Partial**. Governing design combinations, skew redistribution, biaxial partial contact, settlement, detailed drawings and complete workbook reporting remain open.


### Continuous refinement · 3 December 2026

Replayed the same 453 synthetic engineering inputs using the locally supplied Rajasthan PWD 2025–26 schedule for the dated test scenarios. At `850f887` with the recorded working-tree rate integration, 453/453 cases passed in 468.7 seconds on Windows and all designs remained **Partial**. Against the 17:01:31 baseline, priced trial estimates rose from 298 to 408, cases with missing rates fell from 110 to zero, and 45 estimate declines were retained. All 15 nominal-deck cases have a priced gross deck line and continue to withhold footing and bar quantities. All 801 resolved price lines record the exact PDF filename, page, item code and printed and converted units. The applicable schedule window is 1 April 2025 to 31 March 2026.

The abutment trial now exposes the archived BEDACH one-axis compression-only contact diagnostic when exactly one moment is nonzero and linear full contact is lost. Two-axis uplift still withholds the contact result and bearing verdict. Settlement remains withheld for missing site-specific ground profiles, stiffness and criteria. The paired audit matched 376 pier and 406 full-contact footing pressures, including 15 signed-moment pier cases, and preserved 30 bearing-capacity exceedances and 15 uplift withholdings.

The gross footing takeoff can join a measured thickness, count and drawing reference to the submitted footprint. It keeps separately measured bars and their reported lengths if thickness is missing. Four Windows loopback cases verified the linked quantity and contact paths. The suite retains all 453 evidence indexes, includes survey-station evidence in all 453 reports, and records the Manning model inputs in 408. The 227-unit-test rerun passed with run-local scratch after an initial missing temporary SIRVAL workbook. All 31 original source hashes matched.

Evidence is under `outputs/2026-12-03_171552_IST_synthetic-bridge-suite/`. Priority remains independently verified whole-bridge demands and resistance, biaxial contact and settlement, the complete workbook-derived report, and drawing-led quantities and deductions. No engineering gate closed.


### Archived load assembly and contact evidence (3 December 2026)

The SOM audit independently assembles the archived live-load reactions from LLOAD upstream components. It compares all five loadsumm rows and reproduces 788.266 kN at LL-ABSTRACT K2. The three-lane row is retained as reference evidence outside the workbook envelope. A perturbation changes the reconstructed result and flags a stale worksheet summary. This verifies the archived assembly from its input components. Axle placement, governing design combinations and structural skew effects remain due.

A matched 100-case rerun against the 17:08 BSR baseline passed. Priced trials remained 97, supplied footing and bar measurements remained 82, and deck-only estimates remained 15. All 15 signed-moment pier cases, 30 footing capacity exceedances and 15 uplift withholdings retained their expected outcomes. The rerun explicitly reports settlement withholding in 100 cases. Each of the 15 deck-only cases still requires footing thickness, count and quantity reference, and bar marks, counts, cuts, unit masses and references. The measured-footing path uses submitted data. The BSR rate bindings and engineering review status remain in force.

The comparison and next-actions log are in `outputs/2026-12-03_172048_IST_continuous-refinement/`. The SOM workbook run produced a 106-page report with the verified live-load assembly table on page 38. Its audit retained 2,258 matches and 33 review rows. All 46 targeted tests passed. All designs remain **Partial**. Independent governing combinations, biaxial partial contact, settlement, detailed GAD and reinforcement, and full report evidence remain open.


### Post-suite refinement · 3 December 2026

At `d10e771`, the full synthetic matrix again passed 453/453 on Windows with Python 3.13.17. The pairwise comparison verified identical submitted engineering inputs across runs. A new explicit estimate option used the existing gross deck measurement in 15 requests without takeoff lines. Ten produced a priced nominal deck line and five had no effective rate. The overall count rose from 288 to 298 priced estimates. There were 110 estimates with missing rates, up from 105, and 45 declines. Footing quantities and bar cuts remain due in the 15 nominal-deck cases.

All 376 eligible pier pressure screens, including 15 signed-moment cases, and all 406 full-contact footing pressures matched independent corner calculations. All 30 bearing-capacity exceedances and 15 uplift withholdings were retained. JSON and PDF now carry an explicit uplift reason. Every case received a preliminary report with the original 18-section evidence index and a footing footprint in DXF/SVG. The suite also produced 408 exposed pier outlines. It retains exact report inputs and rate diagnostics. A valid priced subtotal and measured quantities survive individual missing scheduled rates.

The local comparison is under `outputs/2026-12-03_170131_IST_synthetic-bridge-suite/`. It contains the per-engineer CSV, aggregate summary, before/after delta, updated rectification register and representative renders. The full rerun took 502.6 seconds in a session with concurrent checks. The 223 unit tests, Windows loopback workflows, 31 source hash checks, and six targeted mixed-rate and nominal-deck cases across all three levels passed. The runner supports full, quick and individual replay modes.

All designs remain **Partial**. Next priorities are the verified whole-bridge demand and resistance path, biaxial contact redistribution and settlement, and the source-bound workbook report with complete drawings and quantities. Applicable contemporary IRC/IS bindings, documented deductions and approved rate coverage are still due. The indexed evidence supplement runs through the synthetic/replay package. Linking the ordinary application report flow to a complete active bridge revision is open.


### Rajasthan PWD BSR pricing replay (3 December 2026)

The dated lookup now accepts three explicitly selected 2025-26 Rajasthan PWD codes from the supplied road and bridge schedule for works other than NH and PMGSY. PDF page 61 gives M25 open-foundation concrete at INR 3,940/m3 (item 11.4 V) and installed HYSD foundation reinforcement at INR 92,000/t (item 11.7). PDF page 66 gives M25 superstructure concrete at INR 4,794/m3 (item 13.1 II). The run audit records each source page, item, printed value and unit, normalized rate, applicable year and PDF hash.

The full Windows BSR replay passed 453/453 in 360.6 seconds. Compared with the 16:39 baseline, priced estimates rose from 288 to 408 and missing-rate cases fell from 105 to zero. The increase includes 15 nominal gross-deck concrete estimates where other measurements remain due. Forty-five requests declined an estimate. The replay retained correct results for the 15 negative-moment pier cases, 30 footing capacity exceedances and 15 withheld uplift verdicts. The 225 unit tests, source-rate verification and BSR loopback pricing check passed. See `outputs/2026-12-03_170800_IST_synthetic-bridge-suite/` for individual runs and the comparison.

All 453 designs remain **Partial**. The preliminary review package follows the original 18-section index where evidence exists. Verified governing load cases, skew and contact checks, full measurements, detailed GAD and reinforcement drawings, and the complete workbook-derived narrative remain open. Future BSR rows require scope, date and unit verification before binding.

### Synthetic bridge matrix · 3 December 2026

The initial 453-case bridge matrix found 15 advanced-case failures. Reversing a pier moment understated peak pressure by 6.716–37.029 kPa. The corrected screen evaluates both stress signs and withholds the SBC verdict under uplift. The abutment PDF now distinguishes a declined estimate from missing estimate inputs.

At `2c861c2`, all 453 synthetic execution cases passed on Windows with Python 3.13.17 (151 per level, 342.7 seconds total, 0.744 seconds per case). All 453 design requests remain **Partial**. The suite generated 288 priced trial estimates and 105 unpriced takeoffs with missing rates. Fifteen requested estimates lacked measurements and 45 were declined. All 220 unit tests, the separate Windows loopback smoke check and all 31 source hash checks passed. Representative PDFs were rendered and inspected. The run used direct Python module calls and does not certify browser styling, Excel fidelity, a network-disabled installation, or the batch launcher.

The local run is `outputs/2026-12-03_163954_IST_synthetic-bridge-suite/`. Its `output/` contains the per-engineer CSV, detailed report, aggregate summary, baseline pressure discrepancies and prioritised rectification register. Permanent run-folder policy is documented in README.md. Open items include a verified whole-bridge load path and skew effects, survey/discharge reconciliation, contact redistribution and settlement, detailed drawings and BBS linkage, and the complete workbook-derived report. V1.0 and construction approval remain open.

The offline abutment query now records each request and returns a dated A4 landscape review PDF with technical findings and a measured estimate where available. All 453 synthetic endpoint tests passed. Of these, 75 produced a footing trial and priced estimate and 378 recorded missing inputs or due checks. The result is a preliminary footing and estimate workflow. Full structural design and acceptance remain open.

### Clean GitHub release verification · 2 December 2026

The [public GitHub source ZIP](https://github.com/CRAJKUMARSINGH/raj-design/archive/refs/heads/main.zip) contains all 31 files in `SOURCE-SHA256.txt` and matches every recorded hash. A clean offline install succeeded using the pinned Windows dependencies. The [GitHub Windows run](https://github.com/CRAJKUMARSINGH/raj-design/actions/runs/46822156584) passed dependency installation, source integrity, the 174-test suite, the offline HTTP workflow and all five publish checks. The first hosted run exposed a Windows archive-path mismatch. Both sides of the containment check now use resolved paths.

The clean SOM baseline returned 2,258 matches and 33 review rows with zero unresolved formulas. Its report includes all eight archived drawings and has 105 pages. The changed-HFL run also has 105 pages and zero unresolved formulas. It records 601 differences against the original workbook caches and retains 33 review rows.

The [Netlify production site](https://raj-design.netlify.app/) serves the setup page, worked example and XLSX/CSV downloads. The site policy allows same-origin images and the six publish tests cover the policy and the XML namespace required by standalone SVGs. The application, project database and engineering source PDFs are outside the site's publish directory. This is a manually triggered production deployment. The engineering acceptance gates remain open.

### Remote sync and staging cleanup · 2 December 2026

Local `main` fast-forwarded from `ec708a8` to upstream `b05caf3`. The incoming programme notes, prompts, sign-off workflow and deploy assets have canonical locations. Both incoming bundles were compared with the synced tree. The 78 raw submission files are preserved locally in `handoff/code-junction-b05caf3/` and checked against upstream. `CODE-JUNCTION/` is now local staging, with only its guide tracked. The source relocation and sign-off correction are recorded in local commit `bdaf2d9`.

All 25 legacy inputs moved to `sources/legacy/` with their original SHA-256 hashes. Application paths, the verifier and the packager use this location. The external bridge archive drive was unavailable in this session. Historical archive evidence was checked against the relocated local copies.

| Verification on Windows, CPython 3.12.14 | Result |
| --- | --- |
| Unit and regression suite | **174 passed**, 74.614 s |
| Public-site publish suite | **4 passed** |
| Offline HTTP end-to-end | **Passed** for intake, SQLite persistence, geometry, takeoff, SOM, SIRVAL and both BEDACH cases, exports and expected validation errors. Legacy external estimate-link warnings remain in the log. |
| Chrome browser end-to-end | **10 checks passed**. Uploaded the intake workbook, submitted geometry and takeoff forms, downloaded the BOQ CSV and four new archive-case PDFs, and opened S03, S06 and S08 on the local public site. The initial browser run found an ambiguous PDF test selector. The next run needed a takeoff fixture for the required JSON field. Both were fixed in the test harness and the final run passed. |
| Source hashes and existing generated artifacts | **Passed**, including 31 source hashes in the staged Git tree. |
| Review ZIP | **Passed** ZIP integrity and manifest verification. |

Conflict sign-off now checks the specified candidate and reports conflict closure independently. Construction readiness remains false. The build register remains at **33/39 evidence-backed items (84.6%)** and **0/7 accepted gates (0%)**. See the [gate-by-gate scorecard](PROJECT%20OBJECTIVE.MD#per-gate-progress-done-vs-due).

### Owner-binding of formula conflicts · 1 December 2026

The owner directed that the computational basis bind the team. `conflicts.OWNER_BINDINGS` records that basis. `status` stays **open** (0/8 PE dispositions, `construction_ready` false). `decision_status` is **owner_bound**. Extra bindings: SOM **E5 is the archived cell** (not Q1’s 8.00 m and not 7.60 m seating arithmetic); founding **E20 = 91.97 m RL** governs the model, **88.19 m** is a withheld datum record.

---


### Applicable worksheet composition · 30 November 2026

The project objective is a **composed sheet set**, not a newly authored 100-sheet Excel file. `sheet_composition.py` selects archived, interconnected tabs from bridge type (high-level / submersible), alignment (square / skew), abutment type (wall / cantilever Berruch / Viroli returns) and whether an estimate is requested. Formulae stay in the source workbooks; reconstruction donors (TROUGH, STRESS DIAGRAM) are rebound, not copied as extra tabs. The archive union counted in the module is SOM 26 + BEDACH extras + estimate + Intali 57 + intake + donors (~100 tabs). A given project receives the applicable subset (the 46-plus generation target when drawings, extras and estimate are required). `GET`/`POST /composition` expose the plan. No new engineering formula is invented.

### Composition now drives report generation · 1 December 2026

Sheet selection was previously advisory (API only); the report renderer chose sheets by its own `is_bedach` branch. The render pipeline now consumes the composition as the single source of truth.

| Binding | Behaviour |
| --- | --- |
| `sheet_composition.compose_for_case(case, include_estimate)` | Maps each audit case to its axes (som → submersible/square/wall; sirval → high_level/square/wall; bedach-* → skew/cantilever_rc) and returns the composition. Unknown case refused. |
| `template_report.render(..., composition=...)` | Derives the composition from the case when not supplied; a sheet prints only if `compose()` selects it **and** it exists in the workbook. |
| Index page | Prints the active composition (bridge type, alignment, abutment, estimate) and the selected/total count. |
| `integration.py` | Computes the composition per case, passes it to `render`, and records it as `sheet_composition` in `audit.json`. |

Proof that composition drives output: the same SIRVAL recalculated workbook rendered as **87 pages** under the full SIRVAL composition and **6 pages** when the composition was restricted to one sheet.

Verification on this machine (Python 3.11 venv, 1 December 2026):

| Run | Result |
| --- | --- |
| `test_sheet_composition` | 14 passed (5 new case/invariant tests) |
| Full `unittest discover` | 215 passed, 1 failed · same pre-existing `test_som_external_sources_resolve_all_direct_links` (donor `.xls` not loadable here) — no new failure |
| Direct `render` probe | 87 pages (full composition) vs 6 pages (restricted) — selection is enforced |



### CODE-JUNCTION and parallel-agent work wired into the workspace app · 30 November 2026

The `CODE-JUNCTION` prompts, programme notes, SVG plates and reviewer sign-off module were already in the tree. This pass binds them to the offline Windows app (`app.py` on port 8765) without closing any gate or conflict.

| Binding | Behaviour |
| --- | --- |
| Workspace plates | SOM elevation and abutment pressure SVGs from `deploy/public/assets/`, multiply-blend, labelled PRELIMINARY — REVIEW BUILD |
| `/assets/...` | Read-only serve of those files; parent-path requests return 404 |
| `/signoff.json` | Live `review_signoff.release_state()`: 0/8 dispositions, `construction_ready` false |
| `POST /governing` | `structural_governing.from_demands` — caller supplies shear, moment or axial arguments; no invented load |
| Trial `/verify` | Adds a withheld “Governing structural checks” row unless `structural_demands` is present |
| Parallel agent file | `structural_governing.py` kept beside `structural.py` (archive replay). Mixed working-stress / limit-state ranking still requires `allow_mixed` |

Not assimilated as engineering fact: generated PNG mood assets (hero, app mark, OG JPEG) that failed span-count QA in the source notes; those stay prompts. Gates remain 0/7. Conflicts remain 0/8 closed.

Verification on this machine (Python 3.11 venv, 30 November 2026):

| Run | Result |
| --- | --- |
| `test_structural_governing`, `TestVerification`, `test_review_signoff`, `deploy.test_publish` | 45 passed |
| Top-level `test_*.py` + publish | 205 passed, 1 failed · `test_som_external_sources_resolve_all_direct_links` found 0 of 42 TROUGH/footing repairs (donor `.xls` files not loadable here) |
| `verify_http.py` | New bindings returned 200 (elevation SVG, `/signoff.json` 0/8, programme register, `POST /governing`). The later SOM legacy replay still reported 51 unresolved formulas for the same missing donors. |

Two inherited governing-module tests were corrected to the working-stress `Mr` of 208.84 kNm and IS 456 `Puz` of 24,151.5 kN; the functions were not changed to match the old expected values.

### CODE-JUNCTION engineering bundle integrated · 30 November 2026

The `raj-design-engineering-patch` bundle in `CODE-JUNCTION` was applied to the repository at `ec708a8`. It adds 36 files and updates 3, and is additive apart from the three web/publish files.

| Area | Files |
| --- | --- |
| `PROGRAMME/` | `INTEGRATION-NOTES.md`, `notes/Rajdesin-agent-notes.md`, `notes/Rajdesin1-agent-notes.md` |
| `assets/prompts/` | render prompts 01–10, sheet prompts s01–s10, `SPECS.md`, `README.md`, `DECISIONS-ASSETS.md` |
| `assets/` | `README.md` |
| `deploy/public/assets/` | `hero/som-kherwara-elevation.svg`, `drawings/bearing-pressure.svg`, `social/og-card.svg`, `ui/blend.css` |
| review sign-off | `review_signoff.py`, `reviews.example.json`, `REVIEW-SIGNOFF.md`, `test_review_signoff.py` |
| updated | `deploy/public/index.html`, `deploy/public/styles.css`, `deploy/test_publish.py` |

- `review_signoff.py` closes a conflict only through a reviewer's `reviews.json`; the software never closes one itself. Current state: 0/8 closed, `construction_ready` false.
- The elevation plate is wired into the landing page, and `test_publish` now admits the `assets` directory.
- Tests: `deploy/test_publish.py` 4 passed, `test_review_signoff.py` 10 passed, `test_design.py` 5 passed.
- Not applied: the bundle's self-referential `raj-design-complete.patch`, and the older `raj-design-integration` bundle, which is a subset plus a `.pytest_cache` directory.
- The two `Rajdesin` notes describe additional `PROGRAMME/` artefacts (week/gate files, registers, templates) that the bundle does not contain.

### Netlify production configuration · 30 November 2026

Netlify serves the Windows download and installation page from `deploy/public`. Calculations, project data, and output generation run on the Windows workstation. The GitHub source ZIP contains tracked files. The full Windows review ZIP is assembled separately with the supplied supplementary workbooks and offline wheels.

| Check | Result |
| --- | --- |
| Netlify build command | Three automated checks passed. |
| Local publish-directory HTTP | Page and CSS returned 200. Python entry point, test module, project database, and source PDF paths returned 404. |
| Windows unit and regression tests | 164 passed in 46.363 s. |
| Windows loopback workflow | Passed intake, SQLite reload, calculation runs, PDF/JSON exports and input validation. The archive evaluator logged warnings for legacy external estimation references. |
| SOM baseline and changed-input integration | Both generated readable 105-page A4 landscape reports in approximately 13.4 s each. Baseline has 2,258 matches and 33 review rows. With HFL changed from 100.6 to 101.0 m, 601 values differ from the original workbook caches and 33 rows remain under review. |

Verification of the hosted production URL requires a connected Netlify project. The engineering release criteria below remain open.

### Whole-repository browser rerun · 30 November 2026

The initial browser check reproduced a missing saved-run results panel. The calculation and SQLite save succeeded, but the landing page omitted the run-specific results. The rerun verified the results, same-run DXF link and reload after the fix. The dashboard now shows the open acceptance status and the corrected archived Berruch quantity and rate. The browser also ran all four preliminary design controls, confirmed the optimisation guard, and verified linked quantities and the INR 1,044.00 component-rate fixture with BOQ, BBS and rate-analysis links.

The full localhost suite passed intake and survey export, JSON import, saved runs, legacy replay for all four workbook cases, drawing and estimate evidence, and validation paths. The engineering boundary test covers uplift in the workbook-style abutment check while preserving the archived SOM pressure comparison. The browser and HTTP tests use isolated project databases.

| Test run | Actual result | Evidence |
| --- | --- | --- |
| Initial visible browser run | Fail | Saved geometry reopened without its result panel. |
| Visible browser rerun | Pass | Geometry saved and reopened with its own DXF link. Four design controls rendered results. Linked takeoff, component rates, export links and the release checklist worked. |
| Full localhost end-to-end rerun | Pass · 104.175 s | `output/browser-2026-11-30-http-final.log`, including Project-only intake and the missing-survey prompt. |
| Full Windows unit and regression suite | 164 passed, 0 failed · 40.746 s | `output/browser-2026-11-30-unit-final.log` |
| Sample and source artifact verifier | Pass | `output/browser-2026-11-30-artifacts.log`. Includes source integrity, PDF, workbook, DXF and estimate checks. |
| Normal Windows launcher | Pass | `launch.bat` served the updated workspace on port 8765 with HTTP 200. |

The legacy evaluator still logs attempts to open referenced archive labour/material files. In this run the four main workbook audits had zero unresolved ordinary formulas. The warnings and open engineering reviews remain part of the evidence.

| Gate | Register items with evidence | Release acceptance | Main work due |
| --- | ---: | ---: | --- |
| 1. Output fidelity | 4/5 · 80% | 0% · Open | Review cell and layout fidelity and obtain applicable annexures. |
| 2. Computational fidelity | 5/5 · 100% | 0% · Open | Independently validate recovered dependencies and dispositions. |
| 3. Central inputs | 4/4 · 100% | 0% · Open | Verify bridge-wide consumer bindings and input propagation. |
| 4. Engineering modules | 6/8 · 75% | 0% · Open | Verify governing cases, code provisions, skew and seismic, and map the remaining Chittorgarh dependencies. |
| 5. Design modes | 3/3 · 100% | 0% · Open | Complete the governing checks required for proposals and optimisation. |
| 6. Deliverables | 7/9 · 77.8% | 0% · Open | Complete reviewed detail drawings and reconcile quantities and the applicable estimate basis. |
| 7. Release verification | 4/5 · 80% | 0% · Open | Verify the frozen release candidate and record independent decisions. |
| **Total** | **33/39 · 84.6%** | **0/7 · 0%** | All seven gates remain open. |

Register percentages count rows with evidence of the documented scope in [PROJECT OBJECTIVE.MD](PROJECT%20OBJECTIVE.MD), including four Chittorgarh extension rows. A 100% register figure can include preliminary or review-only functionality. Acceptance counts whole gates that meet their stated criteria.

The 30 November Windows workspace check confirmed all six owner originals and read access to the Chittorgarh PWD archive, including its dispatch PDFs and estimate workbook. The indexed project record is `PROJECT OBJECTIVE.MD` in this repository. The separate Linux handoff's approximate 48% used an earlier checklist state. Current progress is tracked below as implementation coverage and completed release gates.

On 30 November all 162 tests in the Windows discovery run passed in 66.873 seconds. A separate Chrome run submitted the intake, geometry and linked takeoff forms, reloaded the saved intake, and regenerated and downloaded all four workbook reports and XLSX files. The BEDACH high-level and submersible estimate downloads reconciled their archived abstracts. The trial optimisation endpoint withheld its recommendation. The Chittorgarh HTML and JSON routes both responded successfully.

The 30 November Windows review ZIP was rebuilt with the four Chrome-generated workbook runs, three modified SOM scenarios, a skew geometry sample and the measured takeoff demo. The artifact verifier, archive integrity and source hash checks passed. The extracted build used a fresh Windows Python 3.12 environment installed with `--no-index`. Dependency validation passed and all **163 package tests** passed in 48.335 seconds. The packaged app served the workspace, four workbook audit downloads and the Chittorgarh JSON reference over loopback. The package is `output/v1-review-20261130/RAJ-DESIGN-Windows-V1-Review.zip`, SHA-256 `459c9b940cfba0ef2faeb59e349bd9935bff2e42b7504525e81acc1bef0793ea`. It is a snapshot of the working source for review and carries the outstanding engineering review requirements.

The Windows browser check verified that the landing page opens the project workspace and that saved runs display their results and downloads. An isolated headless Edge profile exercised intake upload, survey JSON, geometry and DXF, measured BOQ and BBS, saved-run history, the release checklist and a sample PDF. The Windows launcher also served the workspace on port 8765. These are application checks. The seven release gates still require their acceptance evidence.

On 29 November, the combined repository at `346c962` passed all 162 Windows tests in 36.928 seconds. Chrome exercised project intake and reload, geometry and drawing downloads, linked takeoff and its exports, trial verification, dimension proposals, HFL sensitivity and the optimisation release guard. The browser regenerated SOM (105 pages), SIRVAL (116), BEDACH high-level (146) and BEDACH submersible (142), and checked the generated XLSX, PDF and audit downloads. Their main workbook audits reported zero unresolved formulas and 33, 38, 38 and 31 review items respectively. The Chrome pass verifies the application paths. The seven release gates still require their outstanding acceptance evidence.

The SIRVAL and BEDACH Deck Anchorage transfers now record the SOM formula pattern, target-only links and units. Their heading follows the target workbook's pier project title. BEDACH replay uses the adopted local design velocity of 2.00 or 3.00 m/s, and D21 follows E20 in both generated workbooks. SIRVAL's local discharge/area velocity and the BEDACH high-level cantilever footing width remain review items. The anchorage acceptance statements remain withheld.

The 29 November integration audit verified Berruch estimate cells I103 and K83 and corrected stale tests. The SOM audit now checks minimum steel against the active worksheet calculations at D45, D49 and D50 and withholds that comparison when inputs are missing. All 28 tests in the focused structural and Chittorgarh suite passed. The project objective records how parallel work joins at each gate and how to record acceptance against a frozen candidate.

**Footing-pressure failure resolved 29 November.** The original V0.9 archive's one failing independent test (`test_som_abutment`: 159.9226 vs 160.06 kN/m²) is closed. Root cause: SOM STABILITY CHECK ABUTMENT rounds the eccentricity into cell F100 = 0.38 m (ROUND_UP, 0.01 m) before computing the edge pressure, giving the published F101 = 160.06 kN/m², while `design.abutment()` used the unrounded 0.37863 m. `abutment()` now reproduces the workbook convention via `som_abutment_bearing()` so `q_max` = 160.06 kN/m² (the owner's asserted value) and exposes the unrounded pressure as `q_max_exact` = 159.922568 kN/m² for comparison. The audit diagnostic `review_som_bearing` still reports the −0.1374 kN/m² model/workbook difference via `peak_difference_kpa`. All four original independent tests pass; `test-results.txt` records the resolved run.

The 27 recorded choices are available in [DESIGN-DECISIONS.md](DESIGN-DECISIONS.md). The eight conflicts remain open for independent engineering disposition. The repository objective, 35-item register, parallel work and acceptance procedure are recorded in [PROJECT OBJECTIVE.MD](PROJECT%20OBJECTIVE.MD).

On 28 November, all 133 tracked Windows regression tests passed. The untracked structural draft was checked separately and had three failures in 17 tests; these were resolved on 29 November in commit `2872b5e` and its successors. Every structural assertion was rebound to the active workbook formula cell rather than a copied constant, and two stale Chittorgarh estimate values were corrected to their original cells: the substructure steel rate is `Bridge Berrruch Revised!K83` = 85,000 INR/t (the draft had used the 7,850 kg/m³ steel density), and the deck-slab RCC is `Bridge Berrruch Revised!I103` = 1,646.295 m³ (the draft had read the intermediate row `I100` = 1,582.71 m³). The current tracked structural and Chittorgarh suite passes 28 of 28, and the complete repository suite passes 162 of 162 with no failures. The review package collects tracked source files, leaving the superseded draft routines and archive inspection scripts out of the package. The merge review reconciled archived footing scenario order across the report and artifact verifier and corrected the Chittorgarh estimate's steel price and quantity basis from the original cells.

**Structural formulas and Chitorgarh PWD reference added.** `structural.py` translates the remaining untraced workbook sections from the Kherwara archive XLS (all 2,295 formula records read): IRC live-load reactions (LLOAD I28/I60/I63, loadsumm C13–C17, LL-ABSTRACT H2/K2), pier reinforcement per STEEL IN PIER (SP-16/IS 456), pier cap shear (IRC:21-1987 Cl. 304.7), dirt wall reinforcement (DIRT WALL REINFORCEMENT), and abutment steel. `compare_structural` runs against the SOM workbook and is recorded in `audit.json` under `structural_comparison`. `chitorgarh.py` captures the Chitorgarh PWD base estimate framework (Berruch 12-span + Viroli 6-span, BSR rate schedule, BBS marks J/K/O/P/Q/R/S/T for pier and J1/K1/O1/P1/Q1/R1 for abutment). All 27 structural and 10 Chitorgarh tests pass.

The SOM flood-level comparison is now available from the home page and as a standalone bundle. It replays the 100.60 m baseline and the 99.50 m and 101.50 m archive alternatives, holding the modelled geometry fixed. This feature check verified 24 workbook values against CSV and JSON, the flood level in each PDF/SVG/DXF set, both archive note hashes, the complete ZIP and local Windows HTTP access. The existing 115-test regression run and four feature tests passed in separate runs. The comparison flags −0.03 m legacy afflux in the lower case and a flood level with afflux 0.72 m above the modelled deck in the higher case. Both cases remain under engineering review.

The original 35-item checklist has code or review artifacts for every item. The row counts below describe those original implementation footprints. The whole-repository scorecard above includes the Chittorgarh extensions and records the current evidence and acceptance percentages.

| Gate | Items with implementation / total | Implemented scope | Acceptance work still due |
| --- | ---: | --- | --- |
| 1. Output fidelity | 5 / 5 | Source hashes, asset-preserving XLSX replay, indexed worksheet reports, SOM reference-page crosswalk and annexure register | Verify remaining layout and cell differences and obtain the missing engineering annexures |
| 2. Computational fidelity | 5 / 5 | Raw formula/layout inventory; workbook comparison audits; computational replay with documented reconstructions; IRC live-load functions M06/M07 with impact factors (Item 20); 8-conflict engineering register (Item 21) | Independent validation of recovered inputs and engineering conflicts |
| 3. Central inputs | 4 / 4 | JSON and SQLite storage; SOM override propagation; BridgeProject dataclass with all structural fields, validate(), save/load, to_legacy_overrides() (Item 22); sensitivity_matrix for 8 parameters (Item 23) | Independent engineering review of bindings |
| 4. Engineering modules | 6 / 6 | SOM hydraulic checks; foundation and cap arithmetic; pier_stability_check biaxial (Item 24); skew_load_distribution and skew_reinforcement_note (Item 25); seismic zone factor and base shear (Item 26); pier_minimum_steel, pier_lateral_ties, bar_schedule_line, anchorage_capacity_check (Item 27) | Validated loads and combinations; complete IRC/IS review |
| 5. Design modes | 3 / 3 | Trial checks (Item 28), preliminary dimension proposals (Item 29), and preliminary span and cost comparison (Item 30) | Complete governing load, foundation, structural and hydraulic checks before ranking or recommending an optimum |
| 6. Deliverables | 7 / 7 | Review PDFs; XLSX/JSON/DXF/SVG exports; BOQ/BBS; design_linked_quantities with substructure lines (Item 31); generate_bar_schedule prelim (Item 32); pier_section/abutment_section/pier_cap_detail DXF+SVG (Item 33) | Verified structural drawings and quantities |
| 7. Release verification | 5 / 5 | Pinned offline Windows install; automated workflow; test matrix; end-to-end SOM and SIRVAL cases under 30s (Item 34); REVIEW-GATE.md with 8-conflict checklist and app routes (Item 35) | Independent qualified review and PE stamp |

### Work completed in this update (Items 18–35)

- The User Input workflow accepts the Project sheet alone, or the same sheet with supporting survey and rate tabs. The app saves the project and flags incomplete evidence for follow-up. The focused Windows suite passed all nine intake and survey tests, and the local form test saved and reopened a Project-only file.

- The intake now publishes `survey-review.json` from uploaded measurements. It calculates wetted width, area and perimeter by intersecting each measured segment with the submitted HFL. Sections ending below HFL show measured partial values and withhold the hydraulic radius. Longitudinal surveys report signed segment and end-to-end grades. Hydraulic slope selection and structural bindings are open. [USGS cross-section method reference](https://pubs.usgs.gov/publication/wri854335)
- BridgeProject now rejects inconsistent alignment and malformed numeric inputs before its trial checks. The SOM override conversion follows the workbook's `G17 = E17 × 10` convention and distinguishes explicit zero rock embedment from an unset value. The sensitivity matrix identifies fixed discharge and withholds roughness, SBC and embedment results until their governing dependencies are available.
- A saved intake can generate a schematic DXF/SVG plan and elevation after the user supplies trial dimensions. The run binds HFL, deck width and confirmed alignment from the stored workbook and exports the provenance with the drawings.
- Windows regression check passed all 131 tests in 44.249 seconds. The local HTTP check exercised survey export, withholding geometry for a missing skew angle, and generation of a saved-intake DXF with its input provenance.

- Chittorgarh BEDACH now has separate high-level and submersible versions of the four-sheet intake. Each supplies 35 verified-source historical rates from the matching archive workbook. The estimate cites Rajasthan PWD BSR Road 2022 and supplies no verified effective date. The importer retains these references and selects dated revisions only. The deck width comes from the deck-slab preamble, and the 11.20/10.80 m span records remain visible. Survey, datum, abutment selection and skew angle still require project evidence.
- The Windows suite passed all 120 tests. The BEDACH tests check both schedules against their source values, exclude undated rows from price selection and verify pricing from a deliberately dated test row. Excel opened both generated workbooks for visual checks.

**Item 18 — SOM output fidelity.** The baseline and 101.000 m HFL replay each contain 105 landscape A4 pages. Their audits locate all 25 worksheet headings in report order and map all 76 physical pages of the original print to a worksheet or exhibit. The rebuilt workbook retains its non-worksheet OOXML assets and all eight archived SOM attachments match their original bytes. The renderer now preserves source superscript and subscript runs. The afflux page was visually checked against the original. Full visual and cell-level parity remain open.

**Item 19 — SOM annexures.** The generated audit registers sources under the original 18 index sections, including the geotechnical investigation in section 10. It lists the actual archive drawings and source worksheet titles and flags separate detail sheets and investigation records that are still due. The SIRVAL span conflict remains in the SIRVAL audit.

**Item 20 — IRC live loads in design.py**: `irc_class_a_reaction()`, `irc_class_aa_tracked_reaction()`, `irc_70r_wheeled_reaction()`, `governing_ll_reaction()`, `load_combination()` with IRC:6-2017 cases I–V. All marked with source citations and "Assumed — requires engineering confirmation."

**Item 21 — conflicts.py**: `KNOWN_CONFLICTS` list of 8 dicts, all open: CONF-01 through CONF-08 covering span dimension, scour rounding, bar coefficient, pressure deduction, shear text, footing width, estimate total and code edition. `GET /conflicts` and `GET /conflicts.json` added to app.py.

**Item 22 — BridgeProject in project.py**: Full dataclass with 30+ fields (survey, geometry, foundation, materials, loads). `validate()`, `to_legacy_overrides()`, `save()`, `load()`, `parse()`. `POST /bridge-project` and `GET /bridge-project/{id}` in app.py.

**Item 23 — sensitivity.py**: `sensitivity_matrix(project, parameter, values)` for 8 parameters. Returns geometry and hydraulic outputs at each value. `POST /sensitivity` route added.

**Item 24 — pier_stability_check in design.py**: Biaxial full-contact stress check reproducing SOM STABILITY CHECK FOR PIER rows 213–229. Returns q_mean, q_long, q_trans, q_max_biaxial, within_sbc, screen. `load_combination()` extended to cover all 5 IRC cases.

**Item 25 — skew effects in design.py**: `skew_load_distribution()` and `skew_reinforcement_note()`.

**Item 26 — seismic.py**: `seismic_zone_factor()`, `seismic_base_shear()` (Ah formula per IS 1893), `seismic_applicability_note()`. `seismic_zone` added to BridgeProject.

**Item 27 — reinforcement.py and anchorage.py extensions**: `pier_minimum_steel()` (IRC:21-1987 Cl. 306.2), `pier_lateral_ties()` (Cl. 306.3), `bar_schedule_line()` (IS 2502), `generate_bar_schedule()` (preliminary); `anchorage_capacity_check()` with archived coefficient 0.785.

**Item 28 — verification.py**: `verify_trial_design(project)` screens geometry and reports preliminary deck level, scour, live load and seismic arithmetic. The result withholds footing bearing without a verified load and geometry basis and marks skew structural checks as open where applicable. An incomplete result cannot return an overall pass. `POST /verify` exposes the results.

**Item 29 — proposals.py**: `propose_dimensions(site)` using Lacey regime width, 0.4 m span increments, freeboard rules, pier width formula. `POST /propose` route added.

**Item 30 — optimisation.py**. `POST /optimise` returns unranked preliminary span candidates, their available cost and hydraulic screens, and the governing checks blocking optimisation. The response carries no feasible designs or recommended optimum.

**Item 31 — design_linked_quantities in takeoff.py**: 5 BOQ lines (deck, wearing coat, piers, pier caps, abutments) from BridgeProject. Marks preliminary estimates clearly.

**Item 32 — generate_bar_schedule in reinforcement.py**: Prelim pier bars (32 mm, min 0.8%), stirrups (12 mm), abutment bars (20 mm), deck anchorage (32 mm L-bend). All marked `preliminary_minimum_steel_estimate`.

**Item 33 — drawings.py extensions**: `pier_section()`, `abutment_section()`, `pier_cap_detail()` — each writes DXF (ezdxf, units.M) and SVG with annotation layer, title block and NOT FOR CONSTRUCTION label. ARTIFACTS list in app.py updated.

**Item 34 — workbook trial workflow.** The SOM and SIRVAL tests now read the archived geometry used by the drawing exporter, check trial verification and compare the deck volume from both geometry and quantities. SOM uses 8.80 m c/c and 665.28 m³. SIRVAL uses the 11.20 m workbook case and 564.48 m³. Both tests parse the exported DXF files and retain the preliminary engineering review status.

**Item 35 — REVIEW-GATE.md**: 8-conflict table, PE/IRC review criteria, specific cell list, disclaimer, 20-item checklist. `GET /review-gate` (HTML) and `GET /review-gate.md` (text/markdown) routes added.

**Test results.** All 115 tests passed in 40.985 seconds on Windows using `.venv\Scripts\python.exe -m unittest discover`, including the optimisation guard and linked deck takeoff. The earlier SOM integration recorded 2,258 matches, 33 review items and zero unresolved formulas.


- Saved preliminary geometry and SOM/SIRVAL workbook runs can feed a gross deck concrete line directly into the BOQ and rate analysis. The line retains its span count, centre spacing, width, thickness and provenance. The SOM example gives 665.28 m³ from 12 × 8.8 × 8.4 × 0.75 m and leaves the amount unpriced. Detailed deductions and verification of substructure quantities and reinforcement takeoff remain open.
- The [design options and drawing coordination plan](DESIGN-OPTIONS.md) adds an archive-backed path from saved alternatives to coordinated calculations, drawings, bar schedules and estimates. The first cases use SOM HFL alternatives and the BEDACH workbook, dispatched GAD and two BBS copies.

- The browser now imports a four-sheet project intake (Project, Cross-sections, L-section and Unit Rates), validates the entries and saves both the original workbook and normalized project JSON. Fifteen project fields cover identity, bridge type, alignment and missing design context. The app accepts the four high-level/submersible and normal/skew combinations for intake. Missing design inputs appear as targeted questions. This advances central input handling; the new-project survey, alignment, abutment and geometry calculation bindings remain open.
- Measured takeoffs can use a saved intake rate schedule. An explicit item code selects the latest revision effective on or before the estimate date. Matching project, currency and units are required, and the chosen rates and sources are retained in the saved takeoff. Rate selection uses supplied measurements for quantities. All 43 unit tests passed, including all four intake combinations and the date-specific rate test.

- SOM runs now calculate the full legacy one-metre footing shear strip independently from each active worksheet. The audit compares E56, E57, E58, E60, E67 and E68 with the worksheet and shows the arithmetic under the 3.60 m SOM replay width, 3.80 m pier width and 4.20 m Ayad width. The report shows the section pressure, shear force, shear stress and stirrup-spacing arithmetic for each scenario. The review is limited to the zero-B21 legacy interpolation and flags invalid inputs. This provides arithmetic verification for one footing check. The applicable interpolation width, detailing limits and the full foundation model remain due.
- At baseline loads, pier shear varies from 47.267 to 47.625 kN over the three widths. Abutment shear varies from 9.209 to 9.219 kN. All six independent baseline values match for each footing. All 37 unit tests passed on Windows. The added landscape report page was rendered and checked against the worksheet arithmetic.

- Restored the SOM survey profiles from the standalone Kherwara archive PDFs. The source text and vector drawing streams match physical pages 43 and 53 of `Untitled.pdf`. Section 9 now preserves the bridge-centre, upstream/downstream and old culvert annotations, with the title-versus-table chainage discrepancies visible. The original PDFs are embedded and checked byte-for-byte. Both pages were rendered and visually reviewed.
- The read-only audit matched 20 local files against archive originals and again found no verified substitute for the Ayad loads or footing dimensions. The audit command rejects output paths inside the archive.
- Added an offline design casebook with 20 archived values from SOM, SIRVAL and both BEDACH variants. The browser and JSON views verify file hashes, project titles, worksheet labels and unit cells. [Casebook development plan](CASEBOOK.md)
- This verification pass ran 39 unit and regression tests successfully in 43.664 seconds on Windows. The localhost test covered the casebook HTML and JSON, project forms, SQLite reload and downloads. A separate `launch.bat` smoke test served the casebook. The four concurrent SOM sample regenerations took 34.9 to 37.8 seconds each. The baseline and changed-HFL commands also passed when targeting `output/` and `changed/` directly.
- A fresh Python 3.12 environment installed all 23 pinned dependencies from the local wheelhouse with `--no-index`. The dependency check and six independent design and casebook tests passed. The final SOM sample reports have 105 landscape pages each, including the footing sensitivity review.

- Measured takeoff now builds optional unit rates from supplied component quantities and costs and exports the component references in `rate-analysis.csv`. The synthetic test yields INR 100.00/m³ and INR 600.00 for a 6 m³ line. Component pricing advances the deliverables item. Design-linked detailed quantity generation remains open, so the combined item stays due.
- The SOM report now includes six indexed drawing annexures in sections 11, 12, 16 and 17. The original PDFs are embedded byte-for-byte. The vector views trim blank plot margins, and the two arrangement pages display current worksheet levels separately from the archived labels.
- The recovered CAD arrangement plot uses deck RL 101.600 m consistently and shows HFL 100.600 m and 8.8 m bays. The alternate plot retains its conflicting 104.430 m label. The pier section corroborates the workbook's 12.0 m by 3.8 m footing plan. The abutment drawing resolves a dimension ambiguity: the 8,050 mm footing chain agrees with workbook M33, and 8,350 mm dimensions the separate lower layer.
- The archive search found geotechnical files for other projects. A SOM-specific geotechnical report and approved detail revisions remain open, so neither full annexure verification nor independent engineering review counts as complete.
- The archive also contains separate DWG files for pier reinforcement and bottom anchorage. The installed DWG TrueView core console opened a workspace copy but did not expose its plot command. The archived bottom-anchorage bitmap is incomplete at the left edge, so it was excluded from the report. A complete plot and dimensional review remain due.
- The read-only archive audit inventories 236 workbooks: 213 `.xls` and 23 `.xlsx`. SHA-256 matching confirms 18 local files against archive originals, including the registered SOM XLSX, exact Ayad footing, BEDACH workbooks and all six renamed SOM drawing PDFs. The original SOM XLS and registered XLSX have the same 26 sheets and all 2,295 raw formula positions. The five ordinary-parser cache differences are four merged `#REF!` caches and one unreferenced conversion-text cell at `LLOAD!Q195`; they are recorded rather than treated as computational differences.
- The Ayad precedent scan read 234 of 236 workbooks and found zero matches for the four required load, moment and pressure cells. One encrypted bearing workbook and one invalid-XML BEDACH workbook are explicitly recorded as unreadable. The similarly named high-level Ayad workbook has pressure units at the comparable rows, a blank `J283`, and the label in `K283`; it is not a matching load/moment precedent. No archive precedent is accepted for automatic SOM repair substitution.
- Three footing-width records remain unresolved: 3.6 m in the SOM replay source and original SOM cache, 3.8 m in the archived SOM pier drawing, and 4.2 m in the exact archived Ayad footing. Width-only replays give pier `FOOTING DESIGN!E56` values of 123.478388, 124.206060 and 125.453497 kN/m², and abutment `E56` values of 157.481256, 157.616979 and 157.849648 kN/m². These scenarios quantify the discrepancy but do not approve a geometry change; runtime source selection remains unchanged.
- All 33 unit tests passed on Windows in 27.528 seconds. Artifact verification checks the report index, archived drawing destinations, exact embedded bytes and the active HFL text for the four SOM variants.

- Located the exact `design of Pier Footing ayad bridge.xls` in the Navratna Complex folder under `E:\BRIDGE DESIGN`. Excel opened the archive read-only with macros and link updates disabled and ran a full rebuild. The preserved original and converted comparison copy are checksummed. The linked sheet gives `D18 = 4.20 m` and `B21 = 0` through the same local formula chain as the provisional SOM footing source, which gives `3.60 m` and `0`. The archive's registered SOM workbook matches the existing source hash. The audit and PDF now expose the 0.60 m discrepancy. The archived SOM arithmetic retains its documented 3.60 m reconstruction pending an approved geometry basis.
- Found project-specific SOM arrangement, pier-section, abutment and slab-anchorage drawing files in `E:\BRIDGE DESIGN\KHERWARA BRIDGE`. The archived GAD shows 8.8 m bays and HFL 100.600 m, matching the baseline workbook. It labels the same deck elevation graphic with both 104.430 m and 101.600 m. The separate anchorage drawing shows 32 mm bars at 1,500 mm centres, corroborating the workbook's nominal bar diameter. It does not establish the effective steel area used in the formula or the loaded width. Both drawings were visually checked and are archived as reference evidence. Their applicability to the active design remains open.
- All 33 unit tests passed again in 21.936 seconds on Windows, and all seven sample integrations regenerated. The four baseline cases return zero unresolved formulas. The audit verification checks that the Ayad width difference is recorded for both SOM footing formulas. The rendered SOM evidence page was visually checked after the update.

### Earlier source recovery

- Recovered 42 direct SOM external references from the newly supplied `AQUEDUCT ACROSS SOM RIVER 181205.xlsx` and `design of Pier Footing SOM 060905.xlsx`. All 20 unique `TROUGH` literals agree with the SOM external-link caches. Fresh footing-source evaluation gives `STRESS DIAGRAM!D18 = 3.6` and `B21 = 0`, also agreeing with both archived link caches. Every repair retains its original formula, local source evidence and `reconstructed_requires_engineering_review` status.
- The 40 `TROUGH` repairs and two `STRESS DIAGRAM` repairs allow nine dependent SOM formulas to calculate. All four SOM sample runs now contain zero unresolved formulas; SIRVAL and both BEDACH cases already contained none. This closes the computational dependency gap without claiming independent engineering validation.
- Regenerated all seven verified sample runs. Each of the four SOM reports now has 104 pages, including six archived drawing annexures and a formula reconstruction evidence section. Baseline SOM has 2,258 matches, 33 reviews and zero unresolved cells. SIRVAL remains at 534 matches, 38 reviews, zero unresolved cells and 116 pages. BEDACH high-level remains at 783 matches, 38 reviews, zero unresolved cells and 146 pages; BEDACH submersible remains at 225 matches, 30 reviews, zero unresolved cells and 142 pages.
- At the earlier pre-archive release gate, the matrix passed: 33 unit/regression tests in 21.712 seconds, Python compilation, the 21 source hashes then registered, XLS/XLSX corroboration, the Ayad-candidate rejection check, attachment arithmetic, OOXML artifact checks, sample audit and drawing checks, and the offline HTTP workflow. Visual Poppler review covered all three SOM evidence pages and representative footing and cap shear pages; no clipped or missing content was found. Poppler reported the known nonfatal Symbol display-font warning. That review ZIP contained 15 CODE-JUNCTION files and 10 source-check evidence files, with no Office lock files. The current manifest and package checks cover 25 source hashes and the expanded archive evidence.

### Added SOM workbook check

- Added `CODE-JUNCTION/Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1.xlsx` (SHA-256 `1c10a6295568c64089ed60b6ccee6f1805d07b91bbb99ae429b51a2583b75652`) has identical formula and constant-cell content to the registered SOM source after normalizing external-link indices. Six cached narrative cells contain `#NAME?` where the registered source contains text.
- Added `CODE-JUNCTION/Stability Analysis SUBMERSIBLE BRIDGE ACROSS LARATHI SOM RIVER.xlsx` (SHA-256 `cc59f03aded737d07459ffabf8f923705e7a81001f083d96a5208c456de83688`) is a different Larathi bridge revision, with 211 formula/constant-cell differences and 1,275 cached-value differences from the registered SOM source.
- Neither SOM variant contains a `TROUGH` or `STRESS DIAGRAM` worksheet. Both retain external links to `AQUEDUCT ACROSS SOM RIVER 181205.xls` and `design of Pier Footing ayad bridge.xls`. They do not supply the missing source sheets, and their cached external results are not substituted for source calculations.
- `CODE-JUNCTION/AQUEDUCT ACROSS SOM RIVER 181205.xlsx` (SHA-256 `51009f50496aa9d9ceebe4cf8ae277c48c06bf810c985d3118e55ef04cd30449`) contains nine sheets, including `TROUGH`, and 2,694 formulas. All 20 unique cells referenced by SOM are literals and match the SOM external-link cache exactly.
- `CODE-JUNCTION/design of Pier Footing SOM 060905.xlsx` (SHA-256 `ea134897a6497d83f67474e9c9872f538bcfa1ec9670660c00ca7bd330635d70`) contains `FOOTING DESIGN` and `STRESS DIAGRAM`, with 49 formulas. `D18` links to footing width `D13 = 3.6`; `B21` links to `E23 = D13 × D22 = 0`. Fresh evaluation and both SOM external-link caches agree.
- The embedded SOM relationships name legacy `.xls` files. The supplied `.xlsx` candidates were accepted only after formula-chain, literal-value and cache corroboration. They supply the requisite sheets for 42 direct repairs; the resulting values remain subject to qualified engineering review.

### Newly supplied legacy XLS and attachment check

- **Requisite workbooks confirmed.** `AQUEDUCT ACROSS SOM RIVER 181205.xls` is the original counterpart of the accepted aqueduct `.xlsx`: nine matching sheets, 7,698 matching non-empty cells, 2,694 formula records and zero cached-value differences. All 20 unique SOM-referenced `TROUGH` cells are literals in both formats.
- `design of Pier Footing SOM 060905.xls` corroborates the accepted footing `.xlsx`: two matching sheets, 213 matching non-empty cells, 49 formula records and zero cached-value differences. The original BIFF records directly confirm `E23 = D13*D22`, `STRESS DIAGRAM!D18 = 'FOOTING DESIGN'!D13` and `B21 = 'FOOTING DESIGN'!E23`, with `D13 = 3.6` and `D22 = 0`.
- The original aqueduct `.xls` contains VBA and eight embedded Word OLE objects; the footing `.xls` contains one embedded Word OLE object. They are preserved byte-for-byte in the review package and were not executed. The application continues to use the `.xlsx` copies because its runtime does not require Excel or legacy BIFF support.
- `BAR SCHEDULE SOM AQUEDUCT.xls` is a related aqueduct attachment, not the registered submersible bridge BBS. All 26 numeric schedule lines reconcile with the workbook's 1.25 length allowance and unit weights; the three sheet totals also reconcile.
- `Estimate Som Aqueduct 181205.xls` is a related aqueduct estimate, not the registered submersible estimate. All 58 numeric abstract lines match quantity × rate within INR 0.01, and all four general-abstract arithmetic checks pass. The archived grand total is INR 81,439,678.17906527, stated as 814.00 lakh.
- `PIER HFL.xls` is a different Jakham aqueduct workbook with HFL 181.255 m. `COMPLETE DESIGN.pdf` is a 75-page Larathi bridge printout. `Deck Slab Drawings.pdf` contains five scanned A4 standard RCC slab sheets. These are preserved reference material and do not supply missing SOM bridge sheets or project-specific anchorage evidence. `CODEX.txt` repeats implementation instructions and is non-engineering provenance.
- At this earlier source-check stage, `SOURCE-SHA256.txt` covered 21 supplied files; the current manifest covers all 25 source and attachment files. A one-character omission in the recorded `COMPLETE DESIGN.pdf` hash was corrected after recomputing SHA-256; the PDF bytes and 75-page content were unchanged. `verify_artifacts.py` checks complete source coverage, the two XLS/XLSX pair reports, both Ayad candidate reviews, requisite cells, OLE signatures, VBA flags, PDF counts, bar/estimate arithmetic, archive provenance and nine rendered evidence pages. `package_review.py` includes the legacy originals, PDFs, text, root Python modules and source-check evidence while excluding Office lock files.
- **Newly shared Ayad candidate rejected for SOM repairs.** `design of Pier Footing JAKHAM 060905.xls` identifies itself in both sheets as `DESIGN OF PIER FOOTING JAKHAM AQUEDUCT` and is accompanied by the Jakham `PIER HFL.xls`. It has 50 formula records versus 49 in the SOM footing source, one extra formula at `FOOTING DESIGN!E76`, and 44 cached-value differences across 213 compared cells. In particular, `D22 = 0.1`, `E23 = 0.36 m²` and `STRESS DIAGRAM!B21 = 0.36 m²`, while both SOM external-link caches require `B21 = 0`. It is preserved as Jakham evidence and is not used for the 42 SOM repairs.
- The supplied SOM footing `.xls`/`.xlsx` pair corroborates the archived link values and remains the computational source. The recovered Ayad workbook confirms the filename and exposes a difference in the linked width.

### Earlier shear publication work

- Replaced fixed footing and cap shear conclusions in the generated PDF at 27 mapped positions across the four baseline cases. Each statement now compares the recalculated stress with its own worksheet limit. The audit JSON records the current values, source cells and archived wording. The revised workbook preserves its original conclusion cells. The report distinguishes below, equal and above the limit and leaves reinforcement detailing for engineering review.
- Before source recovery, both SOM footing comparisons withheld a result because their active stresses depended on the missing STRESS DIAGRAM source. The recovered links now activate both comparisons: 0.0504 and 0.00978 N/mm² against 0.23 N/mm². SIRVAL's recalculated pier and abutment footing stresses are 0.0561 and 0.0113 N/mm². BEDACH submersible return footing gives a signed −0.1896 N/mm² and flags the sign convention for review.
- Searches of the source and handoff folders and archived release ZIPs initially found the original `.xls` link sources absent. The supplied `.xlsx` candidates listed above subsequently resolved the computational dependency after cell-level and cache verification.

### Earlier title and dependency work

- Restored the work-title formulas in `Deck Anchorage!A2` for SIRVAL and BEDACH high-level. Both titles come from the same workbook's independently corroborated pier heading. The source audit records the broken original expression and the replayed formula. The anchorage load inputs still require source evidence.
- Deck anchorage reports withhold the two fixed acceptance statements when their upstream values are unresolved. When values are available, the publication checks the original inequalities against the active calculation. The source workbooks retain the archived wording.
- Each SOM case exports `dependency-priority.csv`. Before recovery, the register traced 40 formulas to `AQUEDUCT ACROSS SOM RIVER 181205.xls` and 11 to `design of Pier Footing ayad bridge.xls`. The recovered SOM cases now export a header-only register because no formulas remain unresolved. Earlier SIRVAL and BEDACH registers also have zero unresolved rows.
- The earlier reconstruction reduced the four baseline cases from 136 to 51 unresolved cells. The supplied SOM source workbooks then reduced those remaining 51 to zero: 40 direct `TROUGH` references, two direct `STRESS DIAGRAM` references and nine dependent formulas. All 33 unit tests, seven legacy integrations and the browser download workflow passed.

### Earlier hydraulic, bearing and geometry work

- SOM recalculates Manning roughness from `HYDRAULICS!C32` and scour silt factor from `afflux calculation!G27` using new optional JSON and browser inputs. With roughness 0.036 and silt factor 1.7, discharge is 824.936 m³/s and mean scour is 5.270 m, compared with 899.930 m³/s and 5.820 m in the source-input replay. Independent formulas matched the modified workbook for the hydraulic and afflux comparisons. These are sensitivity inputs, with the original project values retained by default.
- SOM now publishes a full-contact pressure screen using recalculated loads for ten pier cases and the span-loaded abutment. Baseline pier peak is 149.30 kN/m² versus 137.30 kN/m² in D279. D225 and D279 each deduct 12 kN/m² from the computed peak and therefore need engineering confirmation before use in downstream footing design. The abutment screen gives 159.92 kN/m² before the source's rounding, compared with 160.06 kN/m² in F100. PDF and browser show the active SBC and withhold a capacity verdict if the full-contact calculation shows uplift. The linear pressure idealisation is also described in FHWA GEC No. 6 §6.6. [FHWA shallow foundation design guidance](https://www.fhwa.dot.gov/engineering/geotech/pubs/010943.pdf)
- SOM and SIRVAL now export metre-coordinate plan and elevation schematics and include them in PDF section 11. The SOM plan shows twelve 8.8 m c/c spans and its elevation follows HFL. The SIRVAL plan uses eight 11.20 m c/c spans on the stability workbook basis. The report preserves the 10.80 m c/c record from the design notes. Drawings depict the deck slab and support axes. The original signed arrangement, founded geometry and structural detail remain open.
- Formula trace follows explicit A1 references and ranges and identifies literal source error cells. BEDACH submersible's 23 unresolved anchorage formulas trace to `Deck Anchorage!D7`, `F9`, `E20` and `F26`, which contain literal `#REF!` values in the source.
- Windows x64 Python 3.12.14 passed 26 unit/regression tests, seven legacy runs, the HTTP workflow and the `launch.bat` homepage check. A new virtual environment installed from the pinned wheelhouse using `--no-index` and passed `pip check`. Artifact checks verified source hashes, A4 PDF content, workbook package assets, legacy drawing units and HFL coordinates. Poppler rendered the four new or changed representative pages, which were visually checked for fit and legibility. Poppler emitted a Symbol display-font warning during rasterisation. Exact native Excel print parity remains open.

### Earlier footing and trace work

- The BEDACH footing review now checks uniaxial compression-only contact, including the full-contact limit, triangular partial contact, and the footing edge. With the listed force and dimensions, the high-level abutment check gives a 15.38 kPa model peak versus the source's 187.68 kPa. Confirm the total-force or strip-load basis before relying on the archived pressure. Both return-wall checks withhold pressure because the resultant is beyond the stated footprint. The calculation model follows the rigid-footing idealisation in §6.6. [FHWA shallow foundation design guidance](https://www.fhwa.dot.gov/engineering/geotech/pubs/010943.pdf)
- Each run now exports `unresolved.csv` with the affected cell, the type of failure, and the workbook filename and reference for direct external links. The SOM source links identify `AQUEDUCT ACROSS SOM RIVER 181205.xls` for the TROUGH references and `design of Pier Footing ayad bridge.xls` for the stress diagrams. BEDACH high-level references `CANTILEVER AbutMENT Drawing` in `Stability Analysis HIGH LEVEL BRIDGE - SIRVAL.xls`. The source filenames come from the embedded link relationships.
- The supplied SIRVAL XLSX has an abutment drawing sheet and lacks the cantilever drawing sheet used by the BEDACH link.
- The available SOM printout describes the anchorage objective and points to a separate detail on physical page 25. The cited detail is still absent from the supplied sources, leaving the effective bar area and loaded width open.
- All 25 unit tests and six workbook integration cases passed. The footing tests cover the contact boundary, force and moment equilibrium, withholding a pressure at the footing edge, and refraining from the uniaxial check when there is a transverse moment.

### Previous update

- The offline app and CLI now generate measured BOQ and bar bending schedules from supplied dimensions, cut lengths, unit masses, drawing references and optional rates. The sample uses synthetic data and verifies 6 m³, 8.88 kg and INR 1,044.00. Drawings and approved project inputs remain the source of actual quantities. All 21 unit tests passed. The local browser test verified calculation, saved-run reload, BOQ download and takeoff JSON import.
- The SOM anchorage audit independently reproduces the archived 38.19 kN-per-bar arithmetic and identifies the differing gross circular area (804.25 mm² compared with 200.96 mm² in the archived expression). It traces the uplift-area multiplier to the number of spans. Capacity and uplift checks remain open until the original detail, load path and effective loaded width are confirmed.
- The return-wall load axis and dimensions and the three flagged BEDACH measurement rows remain unconfirmed.

## BEDACH extension

Both CODE-JUNCTION workbooks are available as offline cases in the browser and CLI. The original source hashes are in the manifest. Sections 8 and 17 include the cantilever abutment and return-wall footing, stress diagram and reinforcement sheets available in each variant. Section 10 includes two original SBC exhibits per case. Section 19 includes the archived technical report, general abstract, cost abstract and detailed bridge measurements, with a separate estimate reconciliation.

| BEDACH variant | Raw formula nodes | Audited matches | Review | Unresolved | PDF pages |
| --- | ---: | ---: | ---: | ---: | ---: |
| High-level | 825 | 783 | 38 | 0 | 146 |
| Submersible | 253 | 225 | 30 | 0 | 142 |

- Four formula records within merged `loadsumm ` ranges in each variant are retained in the raw inventory. The high-level workbook contains 40 shared members and one native array, `Tech Report!D3:K3`. The latter was freshly evaluated from `afflux calculation!A4:H4` and retained as an array in the exported copy. The original five-workbook subset contains 4,021 formula nodes; the expanded nine-workbook inventory contains 11,308.
- Of the 560 same-sheet, same-cell formula positions shared by high-level BEDACH and SIRVAL stability, all 560 have identical formula text when compared case-insensitively. High-level BEDACH and SOM share 727 positions, 706 with identical text. Submersible BEDACH and SOM share 221 positions, 145 with identical text. Agreement supports code reuse and formula provenance. Several BEDACH sheets contain fixed archived engineering outputs.
- Submersible `loadsumm ` contained 60 `=#N/A` formulas with archived result caches. The replacements were identical in high-level BEDACH and SIRVAL and use only local `LLOAD` cells. Replaying those links on the supplied submersible `LLOAD` inputs reproduced all 60 source results. The audit records original and reconstructed expressions. Eleven invalid print-only names were removed from generated submersible copies so the workbook parser could open them.
- The current high-level reconstruction recovers six deck-anchorage inputs and three cantilever stress-diagram formulas. Submersible recovers six literal deck-anchorage error inputs; its 60 load-summary repairs remain separately audited. The anchorage sheets are hidden in both originals; the reports retain them for review, publish reconstruction evidence and withhold the two acceptance statements. Structural skew validation remains open.
- The 33-test unit suite passed, including estimate reconciliation, abutment diagnostics, title-array preservation, load-summary recovery, local afflux reconstruction, literal-error conversion, SOM external-source recovery and the independent afflux, cap and measurement checks. Both BEDACH CLI reports and the reconstructed SIRVAL report generated successfully. Representative PDF pages for all three reconstructed cases were rendered and inspected, including the index, evidence table and both withheld-check pages.
- The Windows loopback test posted both BEDACH variants through the browser endpoints, reopened their saved runs, and downloaded the estimate and measurement audits. The sandbox denied loopback access for the first attempt. The authorised loopback rerun passed.

| BEDACH variant | Recomputed abstract excluding listed charges (INR) | General abstract including charges (INR) | Line reconciliation |
| --- | ---: | ---: | --- |
| High-level | 109,201,445.98 | 126,482,575.00 | All 35 archived amounts match within INR 0.01. |
| Submersible | 100,003,890.16 | 115,829,505.00 | All 34 priced amounts match within INR 0.01. The RCC railing line has zero quantity and a blank source amount. |

Both amounts include the archived workbook's measurements and historic Rajasthan PWD BSR Road 2022 rates. Both technical reports say INR 987.60 lakh, which differs from their cost abstracts and grand totals. The general-abstract checks add the source charges and verify the archived totals. The audit records the discrepancy and preserves the rates without updating the price basis.

The return-footing input in both variants gives longitudinal eccentricity of 2.1620 m with a stated length of 1.00 m. The high-level cantilever abutment uses the same eccentricity with a stated length of 11.20 m, outside its middle third. Related sheets retain SIRVAL titles, reduced levels or loads. Confirm the design case, load axis, strip basis and geometry before relying on the archived footing pressure or reinforcement. The supplied BEDACH SBC exhibits remain archived site evidence.

## Independent calculation checks

- SOM now checks the archived afflux equation against `afflux calculation` C75, C77, B78, F79 and C82. It verifies the obstruction sum, net bridge flow area, afflux, resulting flood level and obstructed velocity. A zero or negative net opening is rejected by the named function.
- SOM uses a named working-stress flexure calculation for `Pier Cap` E27:E40 and `Abutment Cap` E29:E42. The comparisons retain the workbook's modulus ratio and bar-area conventions. The named check exposes when the trial effective depth is below the required depth even though the workbook adopts the larger depth for subsequent arithmetic. The check covers flexure for a one-metre strip; shear, detailing and case selection need separate verification.
- BEDACH publishes `measurements.csv`. It checks count × length × breadth × depth for rows with four nonnegative numeric factors and a cubic-metre source amount. Totals, text-based geometry and other complex measurements retain their source provenance. The rectangular calculation flags differences for review, without assuming every numeric row describes a rectangular element.
- The high-level review found 46 matching rectangular rows among 63 cubic-metre rows. Retaining-wall H136 shows 1,610.00 m³ versus a rectangular product of 520.80 m³. The submersible review found 60 matches among 80 rows. Its H142 retaining-wall amount is 1,610.00 m³ versus 1,050.00 m³, and H102 guard stones show 36.45 m³ versus 3.888 m³. The spreadsheets and estimates retain the original quantities pending an explanation for the different measurement basis.

## Contemporary standards verification

The Indian Roads Congress catalogue dated 30 October 2026 lists IRC:6-2017 for load combinations and marks it as under revision. It lists IRC:112-2020 for concrete road bridges, IRC:78-2024 Part I and IRC:78-2020 Part II for substructure and foundations, IRC:SP:82-2008 for submersible bridges and IRC:SP:114-2018 for seismic design. [IRC October 2026 catalogue](https://irc.nic.in/WriteReadData/LINKS/List%20of%20IRC%20Publications%20as%20on%2030.10.2686efb007-381a-41fa-bf0a-eff1dc923228.pdf)

The publication records also identify IRC:SP:13-2022 and show amendments affecting loading, concrete design, foundations and seismic provisions. Implementing a contemporary calculation profile requires the applicable complete texts and amendments, project-specific applicability decisions and validated load cases. [IRC small bridge and culvert publication record](https://www.irc.nic.in/WriteReadData/LINKS/IRC%20LR_compressede3589a72-1351-4b69-bf1a-bfbeabca309e.pdf) [IRC amendment register](https://irc.nic.in/WriteReadData/LINKS/Amendment%20List%20from%202018%281%298ec92462-0313-458a-ac5d-2bf5eda0e617.pdf)

## Acceptance checklist

| Gate | Evidence and remaining work |
| --- | --- |
| 1. Workbook and report fidelity | The source manifest covers 29 files, including the exact Ayad original, its Excel comparison copy and six SOM archive drawings. Recalculated XLSX copies preserve drawings, charts and styles byte-for-byte. Only worksheet XML and the documented invalid print definitions in the submersible BEDACH copy are edited. PDF uses the 18-section index, with linked SOM drawings and a BEDACH estimate section. Exact Excel pagination, full style parity and source annexure applicability remain unverified. |
| 2. Computation | Inventory covers 11,308 XML formula nodes across nine workbooks. Named translations cover selected hydraulics and abutment checks. All seven legacy sample runs now have zero unresolved formulas. The 42 SOM source-link repairs and earlier SIRVAL/BEDACH reconstructions are published with provenance and review status. Independent engineering validation and formula-to-function migration remain open. |
| 3. Inputs and persistence | Typed SOM overrides for HFL, Manning roughness, legacy scour silt factor, SBC and rock embedment. Verified JSON import/export and SQLite run reload. Span, width and skew drive the separate preliminary geometry path. Bridge-wide mapping of span, width, materials, survey and loading remains open. |
| 4. Engineering modules | Available stages and gaps are listed below. Contemporary standards, structural skew effects, all foundation cases and seismic validation remain open. |
| 5. Design modes | Workbook replay verifies selected legacy inputs. Semi-automatic proposal and optimisation gates require complete load, geometry and compliance checks and cost inputs. |
| 6. Deliverables | Review PDF, preserved XLSX, CSV audit, JSON, DXF and SVG are generated. SIRVAL and BEDACH include archived estimate details and rates. BEDACH additionally reconciles its priced line items and totals. The measured takeoff exports a BOQ and BBS from supplied data. Design-linked quantities, rate analysis, automated bar detailing and signed detail drawings remain open. |
| 7. Release verification | Clean wheel-only install, 33 unit regressions, offline CLI generation, local HTTP flow, Windows launcher startup, all 21 source hashes and complete source-file coverage, XLSX package and PDF checks completed. The expanded CODE-JUNCTION provenance and attachment checks passed. The complete automated release matrix and representative visual PDF review passed. Native Excel print parity, complete validated design cases and qualified review remain open. |

## Tests and runs

The original four-test suite reproduced the footing pressure failure. Original integrations against `output/` and `changed/` reproduced the archived SOM counts. The changed-run comparison is against the original stored SOM design and reflects the input perturbation.

| Run | Matched | Numeric differences | Review | Unresolved | Worksheet PDF pages |
| --- | ---: | ---: | ---: | ---: | ---: |
| V0.9 SOM baseline | 2,185 | 8 | 33 | 65 | 81 |
| V0.9 SOM modified HFL | 1,592 | 601 | 33 | 65 | 81 |
| Review SOM baseline | 2,258 | 0 | 33 | 0 | 105 |
| Review SOM modified HFL | 1,657 | 601 | 33 | 0 | 105 |
| Review SOM foundation perturbation | 1,576 | 678 | 37 | 0 | 105 |
| Review SOM roughness and silt perturbation | 1,806 | 452 | 33 | 0 | 105 |
| Review SIRVAL stability | 534 | 0 | 38 | 0 | 116 including estimate |
| Review SIRVAL estimate | 72 | 0 | 0 | 0 | Included with SIRVAL |

- All 33 unit/regression tests pass. The unrounded 1 m strip pressure is 159.922568 kN/m². Reproducing workbook E82, G85, F100 and F101 gives 3.65 m resultant, 0.38 m eccentricity, 160.06 kN/m² and 89.40 kN/m². The general full-contact model now withholds an SBC verdict when a corner lifts.
- The three SOM workbook/audit stages took approximately 12 seconds each during concurrent clean-environment runs. End-to-end commands took approximately 18 seconds each. The SIRVAL stability and estimate stages took 8.1 and 1.8 seconds, with an end-to-end time of approximately 15 seconds.
- An earlier concurrent generation took 15.7–15.9 seconds per SOM stability workbook/audit stage, 10.3 seconds for SIRVAL, and 16.7 and 14.0 seconds for the two BEDACH variants.
- In the source-recovery generation, the four SOM workbook/audit stages took 10.5–11.1 seconds each. SIRVAL stability and estimate stages took 7.0 and 1.6 seconds; BEDACH high-level and submersible stages took 9.0 and 7.2 seconds.
- `launch.bat` started the server on Windows and returned the homepage with the SIRVAL and BEDACH cases. The local HTTP test submitted geometry, takeoff, SOM, SIRVAL and both BEDACH forms, reloaded saved runs, imported JSON, checked reconstruction evidence and withheld checks, downloaded PDF/JSON/CSV and checked validation errors. The CLI sample computations ran with network access restricted.
- The clean Python 3.12 environment was created with `include-system-site-packages = false` and installed with `pip --no-index`. `pip check` reported no broken requirements. The Python 3.11 path has its own SciPy pin and remains untested.
- PDF QA extracted source and output text, checked current key figures and page geometry, and rendered representative index, calculation, chart, worksheet diagram and plate pages. The source-recovery pass rendered all three SOM reconstruction-evidence pages and representative footing and cap shear pages at 110 dpi and visually checked fit and legibility. Earlier passes covered the six withheld deck-anchorage pages. Poppler emitted a nonfatal Symbol display-font warning. Excel 15 printed the original SOM workbook read-only in 71 pages. A representative rendered comparison against this print confirmed the worksheet content but showed layout and pagination differences. The supplied compiled printout has 76 physical pages.

| Sensitivity evidence | Source and result |
| --- | --- |
| HFL 100.60 → 101.00 m | HYDRAULICS F4. Area C29 490.30 → 554.80 m². Manning discharge C35 899.929934 → 1105.124781 m³/s. Mean scour in afflux calculation B33 5.82 → 6.67 m. |
| Manning roughness 0.033 → 0.036 and silt factor 1.5 → 1.7 | HYDRAULICS C32 and afflux calculation G27. Manning discharge C35 899.929934 → 824.935773 m³/s. Mean scour B33 5.82 → 5.27 m. |
| SBC 20 → 25 t/m² | STABILITY CHECK FOR PIER E17. Linked STABILITY CHECK ABUTMENT E138 changes from 200 to 250 kN/m² in the workbook convention. |
| Embedment 1.50 → 1.70 m | STABILITY CHECK FOR PIER E19. Footing level E20 91.97 → 91.77 m. |
| Skew 25° | SIRVAL-note trial geometry gives 8.5881 m normal clear span and 9.2684 m support length. Validated metre DXF entities and HFL line layer. |

## Computation and source reconciliation

- SOM has 2,295 raw formula nodes, including 222 shared members. SIRVAL stability has 576 and the estimate has 72. There are zero array formulas. The ordinary openpyxl audit sees 2,291 + 572 + 72 = 2,935 because both stability workbooks place formulas in `loadsumm ` G6:G9 inside merged ranges. The raw inventory retains the eight external formulas and identifies their merged-cell status. The expanded nine-workbook inventory contains 11,308 formula nodes.
- Fourteen heading cells are recovered by resolving the scalar leftmost reference of an archived single-row range. Thirteen scoped-name and three existing external-to-local SOM compatibility repairs are listed by cell in each audit JSON. The three external-to-local references remain provisional. Each SOM audit also lists the 42 supplied-source repairs and their reconstruction evidence.
- Formula-to-function mappings include `som_river_section` for HYDRAULICS A6:G27, `som_bed_slope` for Bed Slope D19:J24, `manning_flow` for HYDRAULICS C29:C35, `som_scour` for afflux calculation C13:B33, and `som_abutment_bearing` for STABILITY CHECK ABUTMENT E82/G85/F100/F101. The named hydraulic and scour results are cross-checked against the fresh workbooks. Other direct dependencies are inventoried as range/name tokens in `output/source-inventory/formulas.csv`.
- The former 51 SOM failures comprised 40 direct `TROUGH` references, two direct `STRESS DIAGRAM` references and nine dependent formulas. The supplied source cells and archived link caches agree, so all 51 now evaluate. Baseline `FOOTING DESIGN!E56` and `ABUTMENT FOOTING DESIGN!E56` reproduce 123.478388 and 157.481256 kN/m². Perturbed runs recalculate these values from active loads. Engineering confirmation of the source applicability and reinforcement conclusions remains open.
- Excel 15 confirmed the boundary ROUNDUP values of 242.88 in Deck Anchorage H10 and 75.40 in Pier Cap G22. The evaluator compensates for up to two binary steps above the scaled boundary, matching all eight previously differing SOM cells and five SIRVAL cells. The 33 SOM review cells include computed narrative with binary floating-point tails. The audit retains the evaluator's original strings, and the publication formats long numeric tails in computed narrative.

## Original PDF to workbook and attachment map

Physical page numbers refer to the supplied 76-page SOM printout. Titles correspond to the 18-entry source index. The XML inventory records sheet order, margins, print areas, row and column breaks, layout dimensions, merged cells, style populations and drawing relationships.

| Reference pages | Origin and publication |
| --- | --- |
| 1–2 | Cover and report index. The application rebuilds the project cover/index from the source structure. |
| 3–16 | Abstract of stresses, Abutment Cap, AbutMENT Drawing, Abut Footing STRESS DIAGRAM, ABUTMENT FOOTING DESIGN and STABILITY CHECK ABUTMENT. Printed from the corresponding workbook tabs. |
| 17 | AbutMENT Drawing from the predecessor AR Chanawala workbook named in the footer. The SOM report draws its own workbook abutment detail. |
| 18–25 | Afflux, Bed Slope, CROSS SECTION and Deck Anchorage worksheets. The two worksheet charts use available source ranges, including current HFL. |
| 26–30 | Scanned standard slab sheets. Five rotated image attachments included with original page provenance. |
| 31–34 | SOM preamble. The publication includes archived text and displays active input values separately. SIRVAL uses its supplied design notes. |
| 35–42 | Dirt-wall direct load and reinforcement, footing stress diagram and hydraulic design tabs. |
| 43, 53 | River and road longitudinal profiles from the standalone Kherwara PDFs, verified against the compiled print and published as vector annexures. The river profile is distinct from the workbook's Bed Slope table. |
| 44–52 | LL-ABSTRACT, Pier Cap LL tracked vehicle, LLOAD and loadsumm. |
| 54–58 | Pier Cap and FOOTING DESIGN. |
| 59 | Blank physical page. |
| 60–76 | Pier stability, steel in abutment, steel in flared pier base and steel in pier. |

## Engineering issue register

| Issue | Evidence and next action |
| --- | --- |
| SIRVAL span dimensions | The design notes give 10.80 m c/c and 9.60 m clear/right effective span. The stability sheet E5/E6 uses 10.00 m effective and 11.20 m c/c. The notes also name 10 m standard drawings. Confirm the as-designed dimensions against the original signed arrangement. |
| SOM discharge and foundation | HYDRAULICS C35 uses unrounded Manning velocity. Afflux C14 uses C13 rounded up to 1.84 m/s and gives 902.15 m³/s. Both branches are reproduced. Preamble page 33 mentions gravel at 4.5 m and rock anchorage at 1.5 m. Obtain original field investigation and approved foundation assumptions. |
| Anchorage section area | The archived sheet prints `(0.785 × 32² / 4) × 190 / 1000` and gives 38.19 kN per bar. A circular 32 mm section has area πd²/4. Verify the intended coefficient, load path and code basis from the original detail before changing the formula. |
| SOM pier peak-pressure deductions | `STABILITY CHECK FOR PIER!D225` and `D279` subtract 12 kN/m²  from the peak implied by the worksheet force and biaxial moments. `FOOTING DESIGN!E17` uses D279. `COMPLETE DESIGN.pdf` (Larathi SOM River bridge, 75 pages, 10 Nov 2022) shows Case-1 without-buoyancy peak of 152.49 kN/m² with no deduction, confirming it is specific to the main SOM workbook. The deduction magnitude equals 12.0 × 1.0 × 1.0 × 24 × 0.5 × 2 / 45.6 ≈ 12.6 kN/m² (half-buoyant footing self-weight per unit plan area), consistent with converting total base reaction to net subgrade stress. Confirm the basis and whether downstream footing reinforcement uses the gross or net pressure. |
| Shear conclusions | Footing page 58 and abutment footing page 11 pair “< Actual Shear Stress” text with archived stresses below 0.23 N/mm². The report now compares active values, including both recovered SOM footing results, but does not certify reinforcement adequacy. Confirm the source applicability, return-footing sign convention and reinforcement details. |
| External dependencies | The CODE-JUNCTION source workbooks resolve all 136 formerly unresolved formulas across all four cases through 42 audited SOM direct repairs. All baseline comparisons now show zero unresolved cells. The embedded SOM footing link names `design of Pier Footing ayad bridge.xls`; the supplied replacement is from a different project (3.6 m footing width vs SOM's 3.8 m). The repair reproduces the original cached `FOOTING DESIGN!E56 = 123.48 kN/m²` correctly using 3.6 m, but the companion `COMPLETE DESIGN.pdf` (Larathi SOM River) uses 3.8 m and gives 138.39 kN/m² for the shear-check stress. Both give actual shear stress well below 0.23 N/mm² (0.050 vs 0.056 N/mm²). Confirm the intended footing dimension and review the three provisional SOM external-to-local references. SIRVAL and BEDACH reconstructions also remain subject to engineering confirmation. |
| Estimate and reinforcement | Confirm quantity dimensions, number of repeated elements, bar bends/lengths, applicable rate schedule, measurement rules and drawing references before completing BBS and rate analysis. The original SIRVAL estimate rates remain historical. |
| Standards and load scope | Verify governing IRC/IS editions, load combinations, seismic applicability and skew structural effects before providing a contemporary profile or dimensional optimisation. |

## Module coverage

| Modules | Current coverage |
| --- | --- |
| M01 Project management | Versioned legacy JSON, saved SQLite runs, SOM and SIRVAL forms. |
| M02 River section and bed slope, M03 Hydraulics, M04 Afflux and scour | Worksheet replay and charts, named SOM section/slope/Manning/scour. Modern code validation remains open. |
| M05 Deck geometry | Independent geometry calculations and preliminary plan/elevation. Global workbook propagation remains open. |
| M06 IRC live loads, M07 Load combinations | Archived live-load sheets and cases replayed. Generalised validated vehicle placement and governing combinations remain open. |
| M08 Pier stability, M09 Pier reinforcement, M10 Footing pressure, M11 Pier cap | Workbook calculations and drawings reproduced to the extent available. SOM `TROUGH` and footing stress links are recovered with provenance. Pressure redistribution, independent checks and reinforcement validation remain open. |
| M12 Abutment stability, M13 Footing/reinforcement, M14 Cap and dirt wall | Worksheet replay plus independent trial and legacy abutment bearing. The SOM abutment footing stress link is recovered with provenance; detailed steel checks and engineering validation remain open. |
| M15 Deck anchorage | Worksheet replay with six local afflux-link reconstructions per SIRVAL/BEDACH case and provenance in the report. Related acceptance statements are withheld. Bar area, load path and detailing evidence still require reconciliation. |
| M16 Quantities and estimation | Nominal slab takeoff, archived SIRVAL/BEDACH estimates, BEDACH measurement checks and measured BOQ/BBS exports. Design-linked takeoff, rate analysis and automatic cut lengths remain open. |
| M17 Parametric drawings | Metre-coordinate schematic plan and elevation in DXF/SVG. SOM and SIRVAL schematics use source workbook geometry and are included in PDF section 11. Complete parametric structural details remain open. |
| M18 Reporting | SOM and SIRVAL worksheet publications, indexed annexures and separate formula audits. Exact Excel parity and separately sourced verified annexures remain open. |
