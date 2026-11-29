# RAJ-DESIGN project objective

Build one offline Windows application that carries a bridge project from survey and design inputs through calculations, engineering checks, drawings, quantities, a bar bending schedule and the complete design report. Use the owner's archived SOM and SIRVAL workbooks as the source for legacy calculations and use the BEDACH workbooks and drawings to extend the abutment, skew and estimate workflows. Use the Chitorgarh PWD project (BEDACH Bridge across Berruch River and Viroli Bridge) as the reference for multiple abutment types, wing wall design, and the base estimate framework.

The SOM Excel workbook is both the calculation specification and the publishing template. Preserve its original sources and follow the 18-section index, retaining the calculation sequence, engineering narrative, units, tables and diagrams. Generate the report from the active calculation results. Keep the formula inventory and cell comparison beside the report as supporting evidence. Record all reconstructions, competing source values and unverified assumptions.

**Formula transfer by similitude.** Treat every workbook as an interconnected calculation model. When a formula is missing in the first workbook, use the equivalent formula in the second workbook as a pattern, rebind every input and sheet reference to the first workbook's own variables and units, and link the repaired sheet title to the first workbook's project title. Check the baseline and change a mapped local input to verify that the restored calculation and its downstream results update. Record the donor formula, the local cell mapping and any dependency still awaiting evidence.

For the Deck Anchorage transfers, the SOM donor uses the adopted design velocity. BEDACH high-level and submersible use their own adopted values at afflux B91 and B92, respectively. SIRVAL's reconstruction uses local discharge divided by local net flow area and remains under review for equivalence to an adopted design velocity. The BEDACH high-level cantilever footing width still needs a verified local dimension. Its 6.45 m archived replay input came from the SIRVAL comparison, while the available BEDACH abutment drawing gives a separate 7.65 m dimension whose applicability to the cantilever case is unconfirmed.

Support high-level and submersible bridges on square and skew alignments. Provide trial verification, semi-automatic dimension proposals and constrained optimisation. Recommendations depend on completion of their governing engineering checks. Distinguish the archived design method from any contemporary IRC/IS method whose editions and applicability have been independently confirmed.

## Archive leads for abutments and estimates

### Abutment types from Chitorgarh PWD (BEDACH Bridge, Berruch and Viroli)

These archive notes identify candidate precedents. Match each drawing, dimension and bar mark to the applicable project and issue before adopting it.

| Type | Description | Key drawings |
|------|-------------|--------------|
| Reinforced concrete cantilever | BEDACH bridge abutment with variable stem height and return walls. Use the January 2026 drawing set for the working geometry. | ABUT_BEDACH01–04.pdf |
| Reinforced concrete with wing walls | Viroli bridge — 6-span version, abutment wall 12.0 m × 1.1 m × 3.75 m, with four return steps (0.5→2.5 m) | WINGWALL.pdf; CANTILEVER ABUTMENT BEDACH BRIDGE01.dwg |

Details to verify against the cited sheets:
- 16 mm TOR bars at 150 mm c/c (vertical main steel, footing bottom/top — ABUT_BEDACH02.pdf)
- 12 mm TOR at 100 mm c/c both faces for dirt wall (DIRT WALL.pdf / ABUT_BEDACH04.pdf)
- AC pipe weep holes 150 mm at 0.95 m spacing (abutment), 0.65 m (returns)
- Footing shear stress 0.06 N/mm², Tc = 0.23 N/mm² (FOOTING REINFORCEMEN.pdf — same workbook method as SOM)
- Footing: lf = 14.14 m, lb = 4.00 m, P = 6,531.48 kN, actual τ = 0.06 N/mm² (BERRUCH bridge)

### Bar Bending Schedule (from BEDACH Bridge BBS, Chitorgarh)

The BBS workbook `BAR BENDING SCHEDULE BEDACH BRIDGE.xls` records these archive bar designations for comparison:

**Pier footing and pier:**
| Mark | Shape | Dimensions (mm) | Location | Direction | Dia (mm) |
|------|-------|-----------------|----------|-----------|----------|
| J | Straight | 16225 × 750 | Footing bottom | Longitudinal | 20 |
| K | Straight | 3900 × 750 | Footing bottom | Transverse | 25 |
| L | Straight | 16225 × 750 | Footing top | Longitudinal | 12 |
| M | Straight | 3900 × 750 | Footing top | Transverse | 12 |
| N | Stirrup | 900 × 900 | Footing stirrups | Transverse | 16 |
| O | Slant 45° | 2265+1000 | Pier flared bottom | Vertical | 25 |
| P | Straight | 1250 + variable | Pier straight | Vertical | 25 |
| Q | Lateral | 13750 × 1100 | Pier | Lateral | 12 |
| R | Lateral | 13750+variable × 1100-4500 | Pier flared | Lateral | 12 |
| S | Closed tie | 1160 × 1100 | Pier | Closed ties | 12 |
| T | Open tie | 1100 | Pier | Open ties | 8 |

**Abutment footing and abutment:**
| Mark | Shape | Dimensions (mm) | Location | Direction | Dia (mm) |
|------|-------|-----------------|----------|-----------|----------|
| J1 | Straight | 15500 × 750 | Footing bottom | Longitudinal | 16 |
| K1 | Straight | 7850 × 750 | Footing bottom | Transverse | 16 |
| L1 | Straight | 15500 × 750 | Footing top | Longitudinal | 16 |
| M1 | Straight | 3900 × 750 | Footing top | Transverse | 16 |
| N1 | Stirrup | 900 × 900 | Footing stirrups | Transverse | 16 |
| O1 | Slant 45° | 2265+1000 | Abutment flared bottom | Vertical | 16 |
| P1 | Straight | 1250+variable | Abutment straight | Vertical | 16 |
| Q1 | Lateral | 13750 × 1100 | Abutment | Lateral | 12 |
| R1 | Lateral | 13750+variable | Abutment flared | Lateral | 12 |

### Base Estimate Framework (Intali BHadsoda New.xlsx, Chitorgarh)

The `Bridge Berrruch Revised` and `Bridge Viroli Revised` sheets provide a historical item-wise BOQ framework. The rate column requires an approved effective date for use in a new estimate. The source workbook SHA-256 is `7359b8fa3b1b130259138951da19ea09164ccf60541745a4ee973211a13d04b6`.

| BSR Item | Description | Rate (₹/unit) | Unit |
|----------|-------------|---------------|------|
| 13.1.1.4 | Earthwork excavation ordinary soil ≤3m | 68 | Cum |
| 13.1.1.5 | Earthwork excavation ordinary soil ≤5m | 80 | Cum |
| 13.1.3.2 | Earthwork soft rock | 103 | Cum |
| 13.1.4.1 | Earthwork hard rock | 364 | Cum |
| 14.6.1.2 | PCC M-15 (foundation filling) | 3,863 | Cum |
| 14.6.1.3 | PCC M-20 (blinding/levelling) | 4,356 | Cum |
| 14.6.1.6 | RCC M-25 (foundation) | 4,708 | Cum |
| 14.13.1 | HYSD reinforcement in foundation | 85,000 | t |
| 15.5.1.1.1 | RCC M-25 substructure | 4,596 | Cum |
| 15.9.1 | Steel in substructure | 85,000 | t |
| 15.16 | AC pipe weep holes 150 mm | 129 | Rm |
| 15.17.2 | Granular fill | 548 | Cum |
| 15.18 | Filter media | 793 | Cum |
| 16.1.1.3.1 | RCC superstructure (deck slab) | 5,625 | Cum |
| 16.2 | HYSD bars in superstructure | 85,000 | MT (incl. anchorage) |
| 16.4 | RCC wearing coat | 8,743 | Cum |

**Berruch Bridge (12-span, 10.80m skew, 30°):**
- Substructure RCC: 1,639.77 m³ at ₹4,596 → ₹75,36,383
- Foundation PCC M-15: 1,213.74 m³ at ₹3,863, row 47. Foundation RCC M-25: 1,410.58 m³ at ₹4,708, row 60.
- Deck-slab estimate line: 1,646.295 m³ at ₹5,625 → ₹92,60,409.38, row 103.
- Estimate allowance: 166.10 t foundation at 1.50% and 186.65 t substructure at 1.45% (`E63:I63` and `E83:I83`). Validate actual steel against the issued BBS.

**Viroli Bridge (6-span, 10.80m):**
- Substructure RCC: 759.12 m³ at ₹4,596 → ₹34,88,916
- Foundation PCC M-15: 574.41 m³ at ₹3,863, row 35. Foundation RCC M-25: 596.04 m³ at ₹4,708, row 48.
- Deck slab: 719.17 m³ at ₹5,625 → ₹40,45,345
- Anchorage bars (25 mm, 204 Nos.): 1.77 MT at ₹85,000 → ₹1,50,450

The steel estimate uses 7,850 kg/m³ for quantity calculations and ₹85,000/t for pricing. See columns G and K in Berruch rows 63 and 83 and Viroli rows 51 and 71.

### Workbook evidence

Use the formula inventory for each exact workbook and revision. Record any cached-only variant separately and verify any reconstructed formula against project-specific source cells. `Intali BHadsoda New.xlsx` in `E:\BRIDGE DESIGN\CHITORGARH PWD` adds a historical BOQ reference. The app's dated rate selection continues to require an approved effective date.

### Abutment and estimate implementation task

| Work | Source anchor and acceptance check |
| --- | --- |
| Multiple abutment configurations | Catalogue the BEDACH cantilever abutment, stepped returns and dirt wall, and the VIROLI abutment and wing-wall workbook evidence. Record each type, load path, support and foundation assumptions and drawing revision before binding it to M12–M14. Distinguish the separate November 2025 and January 2026 BEDACH dispatches. |
| Drawing-to-workbook checks | Adopt the **06 January 2026 BEDACH dispatch** as the sole working drawing set for the abutment. Use `ABUT_BEDACH01.pdf` page 1 as the geometry source and sheets 02–04 for the corresponding details. Use 14,300 mm as the provisional base plan dimension and record 16,510 mm from the same callout as its approximately 30° skew projection for review. Compute the projected quantity dimension from the confirmed axis convention. November drawings remain archive evidence. Use January drawing details or a BBS confirmed against that set for bar lengths and quantities. |
| Recover workbook logic | The local archives contain live formulas in several `plus*` revisions. The high-level BEDACH XLSX contains 825 worksheet formula nodes, the submersible BEDACH XLSX 253, and the VIROLI high-level XLS has 726 BIFF formula records. Inventory the exact sheet and cell first. Where a target stores only results, use a matching formula-bearing precedent, map units and load cases and test the reconstructed dependency with changed inputs. Label reconstruction separately from original formulas and archived values. |
| Estimate and rate basis | Use the Intali Berruch and Viroli revised sheets for measurement and abstract structure, and retain the initially supplied `sources/plus Detailed HL Bridge SIRVAL.xlsx` as a separate estimate reference. That workbook contains 72 formula nodes across a five-sheet workbook and includes `Bridge Detail`, `Abstract` and `General Abs. `. Reconcile component measurements, BOQ, bar masses, rounded amounts and abstracts independently for each bridge. Confirm the applicable issue date and rate schedule before pricing a new project. |
| Integrated acceptance | Trace the selected abutment geometry from calculations to drawing and BBS and from quantity deductions to the priced BOQ and report. Verify a changed footing or stem dimension through all supported outputs. Keep open any comparison with an unconfirmed axis, revision, design input or rate basis. |

The Intali formulas provide concrete precedents for an estimate rebuild. Berruch `I47 = I40-I45` deducts one measured quantity from another, `I63` and `I83` round percentage-based reinforcement allowances to tonnes, and `L103 = I103*K103` prices a measured item. Viroli `I91 = SUM(I88:I90)` aggregates deck measures before pricing. In the initial SIRVAL estimate, all 72 formula nodes are on `Abstract`. For example, `C9` links to `'Bridge Detail'!H14`, and `G11` prices the sum in `C11`. `Bridge Detail` and `General Abs. ` store values in that copy. Audit the abstract total range and all transferred values before adopting them in a new estimate.

## Build in structural order

| Stage | Work and handoff |
| --- | --- |
| 1. Preserve and read the sources | Hash the six owner originals and the relevant CODE-JUNCTION sources. Map workbook sheets, formula types, links, print metadata and report sections. Keep the original files available for comparison. |
| 2. Build the project record | Register type, alignment, datum, survey, HFL, flow inputs, geometry, materials, foundation, loads and trial dimensions with units and provenance. Save revisions in JSON and SQLite. |
| 3. Calculate and compare | Run M01–M05 for project setup, survey, hydraulics, afflux/scour and deck geometry. Run M06–M15 for live loads, combinations, pier stability and steel, footing, cap, abutment stability and footing, abutment cap/dirt wall and deck anchorage. Retain the workbook replay alongside independent checks. |
| 4. Evaluate alternatives | Run trial and proposal modes against the same project revision. Report governing cases, withheld checks and missing inputs. Compare costs only on a stated quantity and rate basis. Enable optimisation when its engineering constraints can all be evaluated. |
| 5. Publish coordinated outputs | Use M16–M18 for quantities, rates, BBS, drawings and the full landscape report. Export XLSX, PDF, JSON, DXF and SVG with traceable inputs, dimensions and revision references. |
| 6. Verify the combined app | Use original SOM, SIRVAL and skew cases plus controlled changes to HFL, span, width, SBC, materials and skew. Compare figures and review statuses across the browser, workbook, PDF, drawings and estimate. Repeat the tests on a single frozen offline Windows candidate. |
| 7. Accept the release | Close each gate on recorded evidence, with qualified independent review wherever engineering judgement is required. A project issued for use also needs approval of the actual site inputs, calculations and drawings. |

## Progress recorded on 29 November 2026

The combined Windows suite passed **162 tests in 44.632 seconds**. Four SOM sample reports and the SIRVAL and two BEDACH cases regenerated. The SIRVAL perturbation test changes local afflux and the local title on a disposable copy and checks the repaired heading and dependent formulas. The BEDACH reports retain engineering-review status.

| Measure | Done | Due | What it measures |
| --- | ---: | ---: | --- |
| App implementation coverage | 35/35 · **100%** | 0/35 · **0%** | Checklist items with code or a review artifact. Some implementations have preliminary or limited scope. |
| V1.0 release acceptance | 0/7 · **0%** | 7/7 · **100%** | Complete gates with their required evidence and disposition. |

The combined Windows regression run on 29 November passed **162 tests in 43.091 seconds**. The two SOM regeneration runs each produced **105 A4 landscape pages**, mapped **76 original physical pages** and found all **25 expected worksheets** in order. The source-backed handoff tests reconcile drawings and nominal deck quantities at **665.28 m³ for SOM** and **564.48 m³ for SIRVAL**. These volumes use the respective workbook span records. The SIRVAL design notes differ from its workbook, and the conflicting record remains open.

Parallel contributions are checked at their shared interfaces. The combined review corrected report-index numbering, recovered worksheet superscripts and subscripts, and replaced the synthetic SOM test geometry with archived SOM workbook geometry. Compatibility between intake, saved projects, trial modes, report, quantities and drawings remains a measured acceptance requirement.

### Merge review on 28 November 2026

| Seam checked | Finding and disposition |
| --- | --- |
| Decision record → browser and calculation audit | The repository records 27 selections. The browser conflict register and the SOM audit now retain independent review status for those selections. The footing comparison still runs the three source widths with the same active loads. |
| Source choices → workbook and verified output | The selected SOM founding level is recorded as 88.19 m RL. The baseline replay gives 91.97 m RL at `STABILITY CHECK FOR PIER!E20`. Both records remain visible for geology and datum review. The packaging check also caught an incompatible footing-scenario order, which was restored to replay, pier-plan and Ayad. |
| Archive estimate → price and quantity | Berruch and Viroli source rows identify 7,850 kg/m³ as a quantity input and ₹85,000/t as the archived steel rate. PCC M-15 and RCC M-25 have distinct quantities and rates. |
| Structural formulas → SOM app audit | The three reported discrepancies were checked against the original workbook cells. `LLOAD!I28` gives 60.359281 t, `LL-ABSTRACT!K2` gives 788.266347 kN from the four H2 cases, and `STEEL IN PIER!D87/D88` give 35.874892/113.04 mm². The browser download and package verifier check those equations against active worksheet values. The separate preliminary reaction and reinforcement helpers still need independent engineering validation. |

### Gate scorecard and parallel work

| Gate | Implementation done / due | Acceptance done / due | Work that can advance now | Evidence needed to close |
| --- | ---: | ---: | --- | --- |
| 1. Output fidelity | 5/5 · 100% / 0% | Open · 0% / 100% | Compare whole reports against the workbook print, including page order, active values and attachments. | Reviewed differences and the applicable approved annexures, including the SOM geotechnical record. |
| 2. Computational fidelity | 5/5 · 100% / 0% | Open · 0% / 100% | Reconcile the 33 SOM review cells and audit the dependency changes behind the modified inputs. | Independent dispositions for the restored links, source conflicts and governing code provisions. |
| 3. Central inputs | 4/4 · 100% / 0% | Open · 0% / 100% | Extend save, reload and input-change checks from the browser through drawings, quantities and reports. | A verified consumer map and revision tests across project types, materials and alignments. |
| 4. Engineering modules | 6/6 · 100% / 0% | Open · 0% / 100% | Benchmark available hydraulic, bearing and reinforcement computations against the supplied references. | Independently checked governing cases for skew, seismic, foundations, serviceability and detailing. |
| 5. Design modes | 3/3 · 100% / 0% | Open · 0% / 100% | Test trial failure paths, proposal inputs and the condition that withholds optimisation. | Validated engineering checks and cost assumptions before any optimum is issued. |
| 6. Deliverables | 7/7 · 100% / 0% | Open · 0% / 100% | Reconcile workbook dims, PDF, drawings, nominal slab quantities and each dated rate used. | Coordinated approved drawings, measured quantities, rate analysis and BBS. |
| 7. Release verification | 5/5 · 100% / 0% | Open · 0% / 100% | Run the Windows unit, browser and package tests against the merged build. | One frozen candidate with clean install evidence and all gate decisions recorded. |

Acceptance percentages count a whole gate once its evidence is reviewed and signed. An open gate can have passing software checks.

**Formula transfer.** Treat each workbook as one connected project model. Use the equivalent calculation in the donor workbook to establish the formula pattern. Validate each receiving-workbook input, unit and load-case basis before binding it. The SIRVAL and BEDACH anchorage audits record the donor formula, local dependency map and output unit. The repaired heading points to the receiving workbook's pier-sheet project title. Check the baseline and vary a mapped local input to confirm dependent results recalculate.

Run report comparisons, formula benchmarks, input and interface tests, and drawing and estimate checks in parallel. Use one case ID, project revision and unit convention for comparisons at shared boundaries. Join the evidence before accepting the engineering modules or ranking alternatives. Final package verification runs after the source, dependency list and generated outputs are fixed. When a change lands during verification, rerun the affected checks against the new revision.

On 29 November, the audit replaced a SOM minimum-steel comparison that could fall back to historical loads. The revised audit checks the active two-criterion worksheet arithmetic at D45, D49 and D50, and withholds the comparison when a source input is unavailable. It also reconciles two stale Berruch assertions against the archived estimate, including 1,646.295 m³ at I103 and ₹85,000/t at K83. An overlapping Windows run ran out of memory, so workbook regeneration and the release matrix are run sequentially on this host while the workstreams advance independently.

The Windows loopback run verified intake, saved geometry, BOQ, legacy report generation for SOM, SIRVAL and both BEDACH variants, and download and validation routes. The first run encountered a Windows file lock during the SIRVAL request. A sequential retry passed. The cause of that lock remains unconfirmed.

## Work the due gates in parallel

| Workstream | Gates served | Next output that moves acceptance | Evidence needed to close |
| --- | --- | --- | --- |
| Archive and publication | 1, 2, 6 | Regenerate all four canonical SOM samples with the 76-page reference crosswalk and annexure register. Carry the BEDACH spacing discrepancy into the drawing issue record. | Visual and cell-level comparison, confirmed geotechnical and detail sources, and a recorded revision decision. |
| Inputs and engineering calculations | 2, 3, 4, 5 | Route the same confirmed project revision, units and overrides through the available design modes. Exercise each changed input and label withheld checks where a dependency is missing. | Authoritative standards and verified site records, plus independent hydraulic, load, structural and quantity benchmarks. |
| Application integration and release | 1–7 | Run the common model/HTTP/artifact tests on the frozen Windows candidate. Reopen saved projects and compare outputs linked to the same inputs and revision. | Clean offline installation of that exact ZIP, reproducible results, and a recorded disposition for every affected gate. |

Work on each row proceeds while other rows await evidence. Changes to a common input, calculation or source file trigger retests of every affected output. When reporting progress, update implementation coverage, actual verification results and release acceptance separately. A test count, report page count or newly added feature does not by itself change the release acceptance percentage.

## The 35-item register

Items 01–17 follow the order of the earlier review-build checklist. Items 18–35 retain their existing identifiers. The evidence column records the current implementation and the extent of verification. The last column records the condition for acceptance. A closed gate requires every applicable due condition in its group to be addressed.

| Gate and item | Evidence in the review build | Acceptance work due |
| --- | --- | --- |
| **1 · 01 — Original sources** | The source hash manifest verifies. | Record the verified manifest with the frozen candidate. |
| 1 · 02 — Preserved XLSX replay | The regenerated SOM workbook passed OOXML package and non-worksheet asset comparison. | Repeat across the release case matrix and document any intended compatibility changes. |
| 1 · 03 — Indexed design report | SOM has 25 expected worksheets in a landscape report organised by the original index. | Verify complete narrative, active values and diagram coverage across supported cases. |
| 1 · 18 — Print parity | The SOM audit maps all 76 reference pages. The afflux page was visually compared after restoring source script formatting. | Review cell content, layout, tables, diagrams and clipping across the entire output. |
| 1 · 19 — Annexures | The SOM register follows all 18 original index sections. Eight attached archive files match their original bytes. | Obtain the missing geotechnical record and applicable approved details, and decide which archive revisions apply. |
| **2 · 04 — Formula inventory** | Raw OOXML and ordinary-cell counts are reconciled, including shared formulas and merged ranges. | Confirm all applicable named, shared, array and external dependencies across the candidate. |
| 2 · 05 — Cell comparison | Baseline SOM recorded 2,258 matches and 33 review items. | Verify intentional changed-input differences and independently disposition unresolved review findings. |
| 2 · 06 — Workbook replay | Original, freshly computed and reconstructed values are distinguished in the audits. | Independently verify the source and applicability of each reconstruction. |
| 2 · 20 — Named live-load and combination functions | Preliminary reaction and combination functions have automated checks. | Verify applicable IRC provisions, traffic cases and combinations against authoritative editions and a benchmark. |
| 2 · 21 — Source conflicts | The review register records eight open conflicts, including SIRVAL span and SOM footing width. | Resolve each case on its own source evidence and record the decision. |
| **3 · 07 — Project persistence** | Intake and project runs persist through JSON and SQLite and can be reloaded. | Verify migrations, revision identity and downstream invalidation across all modes. |
| 3 · 08 — Legacy input bindings | SOM bindings include HFL, Manning roughness, silt factor, bearing capacity and embedment. | Verify all supported consumers and units across the release cases. |
| 3 · 22 — Bridge-wide project data | Typed inputs and the intake survey review collect geometry, survey, foundation, material and load data. | Route a common confirmed project revision through all intended design modes and outputs. |
| 3 · 23 — Sensitivity | Parameter screens identify supported computations and withhold unbound results. | Test coordinated propagation of span, width, SBC, materials and skew through calculations and artifacts. |
| **4 · 09 — Hydraulics** | SOM hydraulic and afflux comparisons and intake cross-section calculations are available. | Confirm site datum, survey extent, governing discharge, roughness, slope and scour criteria. |
| 4 · 10 — Footing and cap arithmetic | Source-checked SOM footing and cap arithmetic and footing-width scenarios are available. | Confirm the foundation basis, governing cases and structural checks; resolve the width conflict. |
| 4 · 24 — Pier stability | Biaxial bearing arithmetic is available for the documented full-contact screen. | Verify loads, contact conditions and the complete bearing, sliding and overturning checks. |
| 4 · 25 — Skew effects | Skew geometry and preliminary distribution are implemented. | Verify structural skew effects against independent benchmarks and applicable provisions. |
| 4 · 26 — Seismic | Preliminary zone and base-shear calculations are available. | Confirm applicability, input parameters and the governing seismic analysis. |
| 4 · 27 — Reinforcement and anchorage | Minimum-steel, tie and anchorage calculations are available at limited scope. | Complete demand, resistance and detailing checks for pier, abutment, caps, dirt wall and anchorage. |
| **5 · 28 — Verification mode** | Trial geometry passes eligible checks and withholds foundation and other unverified conclusions. | Exercise complete governing checks and failures using verified project inputs. |
| 5 · 29 — Proposal mode | Candidate dimensions are presented on a preliminary basis. | Verify the applicable rules and engineering override propagation. |
| 5 · 30 — Optimisation mode | Unranked span and cost comparisons are available. The recommendation is withheld. | Complete required constraints and verify ranking and governing cases on a common cost basis. |
| **6 · 11 — Review PDFs** | SOM, SIRVAL and both BEDACH variants regenerate. | Approve the complete report and reconcile it with the final calculations and drawings. |
| 6 · 12 — Digital exports | Recalculated XLSX, JSON and schematic DXF/SVG are available. | Verify format, dimensions, units and provenance for the final supported scope. |
| 6 · 13 — Archive estimates | BEDACH price and measurement comparisons exist. Historical rate seeds retain their source and date limitations. | Resolve estimate-total differences and establish the applicable dated rate schedule. |
| 6 · 14 — Measured BOQ and BBS | Supplied measurements and bar data produce quantities and schedules. | Confirm measurement rules and reconcile the issued figures with the checked design. |
| 6 · 31 — Design-linked quantities | Workbook-linked gross slab quantities and preliminary substructure quantities are available. | Verify deductions, foundation and abutment measurements, and itemised rate analysis. |
| 6 · 32 — Model-driven bar schedule | A preliminary bar schedule is generated. | Validate design demand, bar shapes, bends, laps, cover, lengths and callouts against approved details. |
| 6 · 33 — Drawing set | Schematic GAD and preliminary pier, abutment and cap details are available. | Complete and reconcile the working drawing set, including footing, anchorage and reinforcement details. |
| **7 · 15 — Clean offline Windows install** | Pinned dependencies, local wheelhouse workflow and Windows launcher are available. | Install and run the exact frozen release candidate without internet access. |
| 7 · 16 — Repeatable build | Package and verification scripts exist. | Build a fresh candidate from one committed tree and record the ZIP hash and test evidence. |
| 7 · 17 — Release test matrix | Windows unit, artifact and route checks are available. | Run the complete matrix on the frozen candidate, including intentional boundary failures. |
| 7 · 34 — Integrated design cases | Source-backed SOM/SIRVAL trial and export regressions pass. BEDACH issues have traceable comparisons. | Complete independently validated end-to-end cases across the supported bridge and alignment matrix. |
| 7 · 35 — Independent acceptance | Gate criteria and conflict review requirements are recorded. | Qualified reviewers close applicable findings and record acceptance against the candidate. |

## Acceptance record

1. Freeze the candidate by commit and package SHA-256. Retain the source manifest, environment, installation evidence and test logs.
2. Give the reviewer the source-to-output crosswalk, unexplained differences, withheld checks and the project's input and revision records. Retest affected calculations and artifacts after each disposition.
3. For each gate, record the candidate, evidence, reviewer, date, findings and decision. Keep gates open while their criteria remain unmet.
4. Release V1.0 after all seven gates close. Process project-specific engineering approval separately against the actual project's evidence.

Use one row per gate or reopened item. Owner selections establish the intended design basis. Independent acceptance records whether the evidence supports that basis for the applicable scope.

| Gate or finding | Candidate ID and ZIP SHA-256 | Applicable projects and evidence | Reviewer and date | Finding and required correction | Decision |
| --- | --- | --- | --- | --- | --- |
| G01–G07 | Record when the candidate is frozen | Link source cells, drawing issue, output and test log | Record the person accountable for the decision | Record any open work and how it will be verified | Open, accepted or reopened |

For each gate, the maintainer assembles the evidence and runs the checks. The appointed reviewer records which criteria the evidence satisfies and signs off the engineering findings within their remit. Keep one decision record per gate tied to the candidate SHA-256.

| Gate | Candidate commit and ZIP SHA-256 | Evidence references | Findings and disposition | Reviewer and date | Decision |
| --- | --- | --- | --- | --- | --- |
| 1–7, one record per gate | Record at freeze | Link to the comparison, output or test | Record corrections and retest results | Enter on review | Open until accepted |

[Implementation mandate](AGENTS.md) · [Current project status](STATUS.md) · [Detailed acceptance procedure](REVIEW-GATE.md)
