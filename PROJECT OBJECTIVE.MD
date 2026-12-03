# RAJ-DESIGN — Project Objective and Build Record

**Owner:** Rajkumar Singh, Civil & Structural Engineer  


**Repository:** `C:\Users\Rajkumar\RAJ-DESIGN`

**Record date:** 3 December 2026

**Software version:** Windows review build targeting V1.0. All seven acceptance gates are open.


**BEDACH skew benchmark and measurement safeguards (3 December 2026):** The high-level BEDACH archive has a source-gated live-load replay and a report exhibit comparing its archived and recomputed 30-degree cosine. Reproduction of the archived reaction does not qualify structural redistribution or foundation contact. A requested but incomplete footing quantity preserves the measured bars and the priced subtotal, with the estimate total withheld. See [STATUS.md](STATUS.md#bedach-skew-evidence-and-incomplete-takeoffs-3-december-2026).


**Archived load assembly and contact evidence (3 December 2026):** SOM live-load reaction assembly now has a source-cell comparison and perturbation regression. A matched 100-case synthetic rerun confirmed pressure, uplift and BSR pricing outcomes and added explicit settlement withholding. The 15 nominal-deck estimates remain incomplete pending measured footing and reinforcement inputs. See [STATUS.md](STATUS.md#archived-load-assembly-and-contact-evidence-3-december-2026).

**Archived service actions and footing evidence (3 December 2026):** The 453-case replay preserved pressure and pricing outcomes. Eleven archived SOM foundation service cases now carry source-linked signed actions and independently reproduced stress screens. The preliminary report shows demand/SBC ratios where full contact applies, while the query publishes the submitted resultant geometry. Gross measured sections are available when verified input dimensions are supplied. The 15 missing measurement packages, whole-bridge verification, biaxial partial contact, settlement and detailed drawings remain open. See [STATUS.md](STATUS.md#archived-service-actions-and-footing-evidence--3-december-2026).

**Continuous refinement verification (3 December 2026):** The PDF-priced 453-case replay advanced 110 historical trial estimates that lacked an applicable synthetic rate. An archive-linked one-axis foundation diagnostic, dimension-linked gross footing measurement and extended survey and hydraulic evidence are now available in the review workflow. The 15 cases without footing thickness or bar marks and cuts still receive only the nominal deck estimate. Whole-bridge actions, biaxial uplift, settlement, complete workbook reporting and detailed drawing checks remain open. See [STATUS.md](STATUS.md#continuous-refinement--3-december-2026) for verification and case evidence.

**Synthetic refinement verification (3 December 2026):** The same 453 submitted engineering trials passed again. Shared pier/footing corner-pressure logic preserved all 15 signed-moment cases, 30 allowable-bearing exceedance flags and 15 uplift withholdings. Dated partial pricing retains priced subtotals and unpriced quantities. Ten additional trials received a priced nominal gross deck line from the active synthetic geometry. The 18-section preliminary evidence report, 453 footing footprints and 408 exposed pier outlines are linked to case records. The complete workbook-derived report, verified structural demands and checks, detailed drawings, measurement deductions, and current IRC/IS bindings remain open. This verification closes no engineering acceptance gate. See [STATUS.md](STATUS.md#post-suite-refinement--3-december-2026) for the baseline comparison and local evidence.

**Rajasthan PWD BSR pricing verification (3 December 2026):** The review build binds explicit, date-qualified codes for M25 open-foundation concrete, installed HYSD foundation steel and M25 superstructure concrete. All 453 cases executed successfully and all designs remain Partial. The test produced 408 priced trial estimates, including 15 limited to gross deck concrete. It retained the 15 uplift withholdings and 30 footing capacity exceedances. The remaining engineering scope and release checks are unchanged. See [STATUS.md](STATUS.md#rajasthan-pwd-bsr-pricing-replay-3-december-2026).

**Remote integration verification (2 December 2026, upstream `b05caf3` plus staging cleanup):** 174 unit and regression tests, four publish tests, the Windows HTTP end-to-end suite and ten Chrome browser checks passed. All 31 source hashes and the review ZIP passed verification. See [STATUS.md](STATUS.md#remote-sync-and-staging-cleanup--2-december-2026) for results and remaining warnings. Evidence coverage stays at **33/39 items (84.6%)** and release acceptance stays at **0/7 gates (0%)**.

**Previous software verification (29 November 2026, `master`):**

| Check | Command | Result |
|-------|---------|--------|
| Full test suite | `.venv\Scripts\python.exe -m unittest discover` | **162 tests, OK** |
| Original independent tests | `.venv\Scripts\python.exe -m unittest test_design` | **4 tests, OK** — archive footing-pressure failure (159.92 vs 160.06) resolved 29 Nov |
| Structural + Chitorgarh suite | `.venv\Scripts\python.exe -m unittest test_structural` | **28 tests, OK** — the earlier 3 draft failures are closed (rebound to source workbook cells; stale Chitorgarh values corrected to `Bridge Berrruch Revised!K83` = 85,000 INR/t and `I103` = 1,646.295 m³) |
| Browser end-to-end | `.venv\Scripts\python.exe verify_http.py` | **PASS** — intake, geometry, takeoff, SOM/SIRVAL/BEDACH, PDF/JSON/CSV download |
| Source hashes + artifacts | `.venv\Scripts\python.exe verify_artifacts.py` | **PASS** — all manifests verified, 0 unresolved in all four baseline cases |
| Release ZIP integrity | `zipfile.testzip()` on all `output/*.zip` | **PASS** — 5 archives, no corrupt entries |

All checks were run locally on Windows x64 with CPython 3.12.14 against the merged checkout. These confirm the software and artifacts are green; they do **not** close the seven V1.0 acceptance gates, which require engineering evidence (see below).

---

## What this repository builds

The objective is one **offline Windows application** that carries a bridge from site survey through a coordinated report, drawings, quantities and estimate for engineering review. Survey, hydraulic, geometry and foundation inputs should drive their dependent calculations and outputs through a shared project revision. The gate scorecard records where those bindings still need evidence.

The methodology follows the owner's 20 years of Rajasthan PWD bridge design practice, embodied in the SOM River submersible bridge workbook. That workbook is both the computational specification and the report template. Its 2,295 formulas have all been traced cell-by-cell from the original BIFF formula records.

## Full Chittorgarh design and report target

The primary implementation task is to map how the Chittorgarh BEDACH and Viroli sheets depend on one another. Trace each project input through the calculations, drawings, reinforcement, measurement and estimate sheets that consume it. Use the two dispatch collections, `bedach bridge\DISPATCH 21 NOV 2025` and `DISPATCH 06 JAN 2026`, as page-level evidence for dimensions, details, quantities and issue revisions. For a cached-only cell, verify the equivalent formula in an original calculation workbook and bind its operands to the receiving workbook's variables, units and load cases. Record missing evidence and leave any dependent verdict open until its basis is established.

| Dependency to trace | What the shared project revision must drive |
| --- | --- |
| Project particulars, site levels, survey and foundations | Project headings, hydraulic datum, levels, site constraints and all dependent calculations. |
| High-level or submersible | Applicable hydraulic and deck-level criteria, load cases and design details. |
| Square or skew alignment | Geometry, applicable structural effects, drawing dimensions and quantities. |
| Abutment type | Stability checks, footing, cap, dirt wall, wing or return details and the applicable BBS and quantities. |
| Estimate requested or omitted | Calculations and design outputs for both options. With an estimate, include measured quantities, dated rates, BOQ and cost abstract. |

The software must generate the **46-plus-sheet scope** wherever the project requires it and publish the results as a continuous engineering narrative in the style of the archived SOM printout. Sheet selection is implemented in `sheet_composition.py`: one project revision, archived tabs only, combined by bridge type, alignment, abutment type and the estimate option. Do not replace this with a newly authored master workbook. Follow the logic from site conditions and design choices through checks, drawings, quantities and any requested estimate. Use the original 18-section index as the organising structure. Tie each table, drawing, conclusion and heading to the active project revision. The reference printout has 76 physical pages. Report length should follow the applicable content.

The archive inventory found 39 tabs in the BEDACH submersible stability workbook, 41 in the BEDACH high-level stability workbook, 42 in the Viroli stability workbook and 57 in the separate Intali estimate workbook. Use tab counts for source inventory. For release, demonstrate that every applicable sheet or output is mapped, generated and checked. Validate baseline and changed-input runs across bridge type, alignment, abutment type and the estimate option.

---

## Formula recovery rule (confirmed 28 November 2026)

**When a source workbook lacks a formula (e.g. plus\* files are archived cache-only), recover the formula by similarity from a comparable workbook of the same design type, then bind every input, sheet reference, unit and load case to the first workbook's own variables.**

Specifically:
1. The **first workbook retains its own title**, project particulars, survey inputs, calculated levels and load cases.
2. The **comparable workbook supplies the formula pattern** only after every input it references has been mapped to a corresponding cell in the first workbook.
3. Sheet links in the recovered formula point to the first workbook's sheets, not the template workbook's sheets.
4. The repaired sheet heading is linked to the first workbook's project title cell (e.g. `='STABILITY CHECK FOR PIER'!A2`).
5. Every recovery is recorded in `audit.json` under `reconstruction_evidence` with its source workbook, source cell and basis string.

This rule is implemented in `repair.py` (`deck_anchorage_repairs`, `bedach_load_summary_repairs`, `bedach_stress_diagram_repairs`, `som_external_source_repairs`) and verified in `test_workbook.py` and `test_bedach.py`.

---

## Structural build sequence

Work proceeds in this order. Items with ✅ have working, tested code. Items with 🔲 are open.

### Stage 1 — Preserve and read the sources ✅
- Hash all source files (SHA-256). Current manifest: 31 files in `SOURCE-SHA256.txt`, including 25 inputs in `sources/legacy/`.
- Inventory every workbook: sheet order, formula nodes, print areas, drawings, charts, images, row heights, merged cells, external links.
- Keep originals byte-for-byte. All generated output is in separate folders.
- **Completed:** 11,308 formula nodes across 9 workbooks. All 2,295 Kherwara SOM BIFF records traced. Zero unresolved formulas across all four baseline cases (SOM, SIRVAL, BEDACH-high, BEDACH-submersible).

### Stage 2 — Build the project record ✅
- One typed input model (`BridgeProject`) with 30+ fields: survey, geometry, foundation, materials, loads.
- JSON save/load, SQLite run history, schema versioning.
- Intake workbook (4-sheet Excel) imports project, cross-sections, longitudinal profile, unit rates.
- SOM workbook overrides: HFL, Manning roughness, silt factor, SBC, rock embedment — all verified to propagate through 2,258 workbook cells.
- **Eight engineering decisions confirmed by owner** (27 November 2026). Full record: `DESIGN-DECISIONS.md`.

### Stage 3 — Calculate and compare ✅ / 🔲
**Done (workbook replay + named functions):**
- M01: Project management, versioned saves, intake survey, cross-section geometry.
- M02: River cross-section and bed slope — `som_river_section`, `som_bed_slope`.
- M03: Hydraulics — `manning_flow` matches SOM HYDRAULICS!C35 (899.93 m³/s baseline).
- M04: Afflux and scour — `som_scour`, `som_afflux` match worksheet cells.
- M05: Deck geometry — `geometry()`, schematic plan/elevation DXF/SVG.
- M06: IRC live loads — LLOAD I28/I60/I63, loadsumm C13–C17, LL-ABSTRACT H2/K2 (788.27 kN).  
  Governing: 1L 70-R + 1L Class-A for 7.5 m carriageway per IRC:6-1966 Cl. 207.3.
- M07: Load combinations — 5 IRC cases, biaxial pier stability formula from rows 213–229.
- M08: Pier stability — `pier_stability_check`, bearing cases, 11 SOM load cases verified.
- M09: Pier reinforcement — 88 × 25 mm bars at 290 mm spacing; hoop Ash = 35.87 mm² per IS 13920:1993 Cl. 7.4.8.
- M10: Footing pressure — full-contact and partial-contact, confirmed 3.80 m footing width.
- M11: Pier cap — working-stress flexure, shear τ = 0.023 N/mm² < Tc = 0.23 N/mm².
- M12: Abutment stability — `som_abutment_bearing`, legacy 1 m strip, Decimal-matched.
- M13: Abutment footing — shear τ = 0.010 N/mm² < Tc (abutment), confirmed.
- M14: Dirt wall and abutment cap — DIRT WALL REINFORCEMENT formulas F13–F22.
- M15: Deck anchorage — 32 mm bars at 1,500 mm c/c, FOS = 34.59, confirmed.

**Open (independent validated computation):**
- Contemporary IRC profile (IRC:112-2020, IRC:6-2017, IRC:78-2024) — pending code text and owner applicability decision.
- Structural skew effects beyond geometry (skew reinforcement per IS 2502).
- Seismic full analysis per IRC:SP:114-2018.
- Footing reinforcement design chain beyond shear check.

### Stage 4 — Evaluate alternatives ✅ / 🔲
**Done:** Mode A trial verification (`verification.py`), Mode B proposals using Lacey + IRC (`proposals.py`), Mode C span sweep (`optimisation.py`).  
**Open:** Recommendations are blocked until all governing load, foundation and structural checks can be fully evaluated. `optimise_span_arrangement()` currently returns `status: "blocked"` for this reason.

### Stage 5 — Publish coordinated outputs ✅ / 🔲
**Done:**
- M16: BOQ from supplied measurements, rate analysis, bar schedule from BridgeProject. Base estimate framework from Chitorgarh PWD (Berruch 12-span + Viroli 6-span, Intali BHadsoda New.xlsx, 16 BSR rate items).
- M17: Schematic plan/elevation DXF/SVG. Pier section, abutment section, pier cap detail.
- M18: 18-section indexed design report PDF. All four baseline cases, 105–146 pages each. Zero unresolved formulas.

**Open:** Complete detail drawings (reinforcement, sections, GAD with engineer's stamp). Design-linked quantities with auto deductions. Full rate analysis linked to quantities.

### Stage 6 — Verify the combined app ✅ / 🔲
**Done:** 159 tests pass (1 xlrd-only error in separate venv). Clean offline Windows install from pinned wheelhouse. SOM, SIRVAL, BEDACH-high, BEDACH-submersible and four perturbation runs all pass. Browser workflow verified.  
**Open:** Full end-to-end validated design across all 18 modules with engineer-confirmed inputs.

### Stage 7 — Accept the release 🔲
Engineering review by an IRC-qualified engineer is required. See `REVIEW-GATE.md` for the 20-item checklist. No construction-use labelling until that review is complete and all 8 open conflicts in `DESIGN-DECISIONS.md` are confirmed.

---

## Registered task — abutment types and estimation (Chitorgarh PWD, 29 November 2026)

**Source:** `E:\BRIDGE DESIGN\CHITORGARH PWD`  
**Purpose:** bring multiple real abutment types and the project's published estimate framework into the repo as first-class, traced references, using the same evidence discipline as the SOM primary workbook.

The task is registered as a distinct acceptance item under Stages 4–6. It is partly implemented (`chitorgarh.py`, `read_chitorgarh.py`, 10 `test_structural.ChitorgarhAbutmentTests`) and partly open.

| Sub-task | Scope | Status |
|----------|-------|--------|
| A1 Abutment type catalogue | Berruch cantilever RC + Viroli cantilever RC; footing plans, wall dims, return steps, bar dia/spacing from DISPATCH PDFs | ✅ recorded in `ABUTMENT_TYPES` |
| A2 Bar bending schedule marks | Pier J/K/L/M/N/O/P/Q/R/S/T; abutment J1/K1/L1/M1/N1/O1/P1/Q1/R1, from `BAR BENDING SCHEDULE BEDACH BRIDGE.xls` | ✅ recorded in `PIER_BBS_MARKS`, `ABUTMENT_BBS_MARKS` |
| A3 Base estimate framework | BSR Road 2022 rates (16 items) from `Intali BHadsoda New.xlsx` — Bridge Berrruch Revised + Bridge Viroli Revised | ✅ recorded in `BSR_RATES`, `estimate_substructure`, `estimate_foundation` |
| A4 Reference quantities | Berruch 12-span 30° skew and Viroli 6-span square key quantities and BSR totals | ✅ recorded in `BERRUCH_BRIDGE_REF`, `VIROLI_BRIDGE_REF` |
| A5 **Formula recovery from `plus*` workbooks** | `plus Stability Analysis HIGH LEVEL BRIDGE - BEDACH.xls`, `plus Stability Analysis SUBMERSIBLE BRIDGE - BEDACH.xlsx`, `plus Stability Analysis HIGH LEVEL BRIDGE - VIROLI.xls` are cache-only (devoid of live formulae). Recover each formula by **similitude**: take the pattern from the matching Kherwara/SIRVAL stability sheet, rebind every operand to the Chitorgarh workbook's own cells, units and load cases, and link the repaired heading to that workbook's own title cell | 🔲 Open — 3 workbooks queued |
| A6 Latest estimate intake | The owner reports a newer estimate at `INITIAL BASE EXCEL SHARED\`. **This path was not present on this workstation** (`E:\`, `D:\`, `C:\Users\Rajkumar` searched 29 Nov 2026). Obtain the folder, then transcribe its rates/quantities with source cells like A3 | 🔲 Blocked — source not supplied |
| A7 Dispatch PDF evidence | `DISPATCH 21 NOV 2025\` (gad, pier reinf, pier foundation, cantilever abutment 01/02, wingwall, dirt wall) and `DISPATCH 06 JAN 2026\` (ABUT_BEDACH01–04, FOOTING REINFORCEMEN, layout, standard slab set) | 🔲 Partly cited in prose; byte-level annexure capture due |

### Tidbits captured from the Chitorgarh workbooks and drawings

- **Berruch Bridge (submersible, 30° skew):** 12 spans at 10.80 m c/c, 11 piers, 2 abutments. Key quantities: hard-rock excavation 2,288.99 m³; RCC M-25 foundation 1,410.58 m³; RCC M-25 substructure 1,639.77 m³; deck-slab RCC 1,646.295 m³ (Bridge Berrruch Revised `I103`, cost `L103` = ₹92,60,409.375); steel foundation 166.10 MT, substructure 186.65 MT.
- **Viroli Bridge (submersible, square):** 6 spans at 10.80 m c/c, 5 piers, 2 abutments. Abutment wall 12.0 × 1.1 × 3.75 m; 5 return steps (0.5–2.5 m) × 7.0 m long; footing 14.14 × 4.0 m; vertical load **P = 6,531.48 kN**; footing shear **τ = 0.06 N/mm² < Tc = 0.23 N/mm²**. Key quantities: soft-rock excavation 493.99 m³; hard-rock 1,039.17 m³; RCC foundation 596.04 m³; substructure 759.12 m³; deck slab 719.17 m³; anchorage bars 25 mm 1.77 MT.
- **Abutment footing reinforcement:** Berruch footing 15.5 × 7.85 m (marks J1/K1, 16 mm TOR @ 150); Viroli footing per `FOOTING REINFORCEMEN.pdf` (14.14 × 4.0 m). Dirt wall / wing wall: 12 mm TOR @ 100 mm c/c both faces.
- **BEDACH issue check:** the archived submersible workbook, arrangement drawing and bar schedule copies differ in **support spacing by 0.400 m** — flagged as `engineering_review_required` (see `output/bedach-issue/issue.json`).
- **Rate base:** all BSR Road 2022 rates carry **no verified effective date** in the workbook; steel at ₹85,000/MT (foundation 14.13.1, substructure 15.9.1, superstructure 16.2). Steel percentages taken as foundation 1.50%, substructure 1.45%, superstructure 1.50%.

Recorded in `chitorgarh.py`; tests in `test_structural.py::ChitorgarhAbutmentTests`.

---

## Reference projects

| Project | Type | Spans | Span c/c | Use in repo |
|---------|------|------:|----------|-------------|
| SOM River Kherwara | Submersible | 12 | 8.80 m | Primary source — 2,295 formulas, all traced |
| SIRVAL River | High-level | 8 | 11.20 m | M01–M18 reference; span confirmed per stability worksheet |
| BEDACH Bridge Berruch | High-level skew 30° | 12 | 10.80 m | Abutment and estimate reference; BBS marks |
| BEDACH Bridge Submersible | Submersible | 8 | 8.80 m | Submersible comparison workbook |
| Larathi SOM River | Submersible | 11 | 8.80 m | Validation reference — `COMPLETE DESIGN.pdf` |
| Viroli Bridge | Submersible | 6 | 10.80 m | Estimate framework; footing shear τ = 0.06 N/mm² |

### Abutment type catalogue (Chitorgarh PWD)

| Type | Footing plan | Main bars | Dirt wall | Source drawings |
|------|-------------|-----------|-----------|-----------------|
| Cantilever RC (Berruch) | 15.5 m × 7.85 m | 16 mm TOR @ 150 mm | 12 mm TOR @ 100 mm both faces | ABUT_BEDACH01-04.pdf |
| Cantilever RC (Viroli) | 14.14 m × 4.00 m | 16 mm TOR @ 150 mm | 12 mm TOR @ 100 mm both faces | FOOTING REINFORCEMEN.pdf |

### Bar Bending Schedule marks (from BEDACH Bridge BBS)

**Pier:** J (20mm footing long.), K (25mm footing trans.), L/M (12mm footing top), N (16mm stirrups), O (25mm flared slant), P (25mm pier vertical), Q/R (12mm pier lateral), S (12mm closed tie), T (8mm open tie).  
**Abutment:** J1/K1/L1/M1 (16mm footing), N1 (16mm stirrups), O1/P1 (16mm body vertical), Q1/R1 (12mm lateral).

### BSR rate schedule (Intali BHadsoda New.xlsx — latest base estimate)

| Item | Description | Rate (₹/unit) |
|------|-------------|---------------|
| 13.1.1.4 | Earthwork ordinary soil ≤3m | 68/Cum |
| 13.1.3.2 | Earthwork soft rock | 103/Cum |
| 13.1.4.1 | Earthwork hard rock | 364/Cum |
| 14.6.1.6 | RCC M-25 foundation | 4,708/Cum |
| 15.5.1.1.1 | RCC M-25 substructure | 4,596/Cum |
| 15.9.1 | HYSD bars substructure | 85,000/MT |
| 16.1.1.3.1 | RCC deck slab | 5,625/Cum |
| 16.2 | HYSD bars superstructure | 85,000/MT |

---

## Module inventory

| Module | Purpose | Tests |
|--------|---------|-------|
| `design.py` | Core engineering functions: geometry, footing, abutment, IRC loads, combinations, pier stability, skew, quantities | `test_design.py`, `test_items20_27.py` |
| `structural.py` | Workbook-replay verification functions: live-load from LLOAD lookup table, pier reinforcement from STEEL IN PIER, hoop check, dirt wall | `test_structural.py` |
| `chitorgarh.py` | Chitorgarh PWD reference: BSR rates, BBS marks, Berruch + Viroli quantities | `test_structural.py` |
| `hydraulics.py` | Named SOM hydraulic translations (Manning, scour, afflux) | `test_workbook.py` |
| `foundation.py` | Footing contact model, shear strip, SOM bearing cases | `test_foundation.py` |
| `reinforcement.py` | Cap flexure, shear review, min steel, bar schedule | `test_items20_27.py` |
| `anchorage.py` | Deck anchorage arithmetic | `test_workbook.py` |
| `structural.py` | Live-load replay + pier steel replay (see above) | `test_structural.py` |
| `seismic.py` | Zone factor, base shear (IS 1893) | `test_items20_27.py` |
| `sensitivity.py` | 8-parameter sensitivity sweep | `test_items20_27.py` |
| `verification.py` | Mode A trial verification | `test_items28_35.py`, `test_e2e.py` |
| `proposals.py` | Mode B Lacey + IRC proposals | `test_items28_35.py` |
| `optimisation.py` | Mode C span sweep (blocked pending full checks) | `test_items28_35.py` |
| `drawings.py` | Schematic plan/elevation, pier/abutment section DXF+SVG | `test_workbook.py`, `test_e2e.py` |
| `takeoff.py` | BOQ, bar schedule, rate analysis, design-linked quantities | `test_workbook.py`, `test_items28_35.py` |
| `integration.py` | Workbook audit pipeline — repairs, recalculate, PDF, CSV, JSON | `test_workbook.py`, `test_bedach.py` |
| `template_report.py` | 18-section ReportLab design report PDF | — |
| `report.py` | Legacy computation audit PDF and CSV | — |
| `project.py` | LegacyProject, GeometryProject, BridgeProject dataclasses | `test_design.py`, `test_items20_27.py` |
| `app.py` | Offline HTTP server, all routes, SQLite persistence | `test_workbook.py` (HTTP tests) |
| `chitorgarh.py` | BSR rates, BBS, reference quantities | `test_structural.py` |
| `conflicts.py` | 8 engineering conflict records (all closed) | `test_items20_27.py` |
| `annexures.py` | 18-section annexure register | `test_parity.py` |
| `print_parity.py` | OOXML vs PDF page coverage | `test_parity.py` |
| `casebook.py` | 20 archived workbook values, hash-verified | — |
| `intake.py` | 4-sheet Excel intake parser | — |
| `repair.py` | Formula recovery and reconstruction | `test_workbook.py`, `test_bedach.py` |
| `bedach.py` | BEDACH estimate, footing, measurement cross-checks | `test_bedach.py` |
| `workbook.py` | OOXML utilities: load, write, inventory | `test_workbook.py` |
| `engine.py` | Legacy workbook evaluator (formulas library) | `test_workbook.py` |
| `unresolved.py` | External-link dependency tracing | — |
| `archive_drawings.py` | SOM archive PDF drawing publisher | — |
| `REVIEW-GATE.md` | 20-item PE review checklist | App at `/review-gate` |
| `DESIGN-DECISIONS.md` | 27 confirmed engineering decisions | App at `/conflicts` |

---

## Implementation percentage and acceptance

### Whole-repository browser rerun · 30 November 2026

| Check | Observed result |
| --- | --- |
| Initial saved-run browser check | **Fail.** Geometry saved in SQLite, but its result panel was missing from the rendered page. |
| Corrected browser workflows | **Pass.** Geometry results and run-specific DXF link survive reload. Trial verification, proposals, sensitivity and blocked optimisation render in the same workspace. Linked quantities and the synthetic INR 1,044.00 takeoff expose the BOQ, BBS and component-rate exports. |
| Full localhost end-to-end suite | **Pass in 104.175 s.** Complete and Project-only intake, survey, project save/import, four workbook cases, reports, drawing and estimate evidence, downloads and input rejection all exercised. |
| Full Windows unit and regression suite | **164 passed, 0 failed** in 40.746 s, including Project-only intake and the abutment uplift boundary check. |
| Sample and source artifact verifier | **Pass.** Source integrity and checked workbook, PDF, drawing and estimate outputs. |
| Normal Windows launcher | **Pass.** `launch.bat` served the updated workspace on port 8765. |

The dashboard now shows that all seven release gates are open and uses the archived Berruch quantity and rate from the checked source. The latest logs and run history are listed in [STATUS.md](STATUS.md).

Three different numbers matter, and they are not the same thing:

| Measure | Value | Meaning |
|---------|------:|---------|
| Implementation footprint | **94.9%** (37/39) | Original register items with code or artifacts plus two Chittorgarh extensions |
| Register items with evidence | **84.6%** (33/39) | Items with evidence at their documented scope, including preliminary and review-only checks |
| V1.0 acceptance gates closed | **0%** (0/7) | Gates with their required verification and independent review recorded |

The per-gate table counts the original 35 items and the four Chittorgarh extension items exactly once. The extension adds one item to engineering modules and three to deliverables.

### Per-gate progress: done vs due

`Register evidence` counts tested or documented work at its present scope. `Release acceptance` records closure of the whole gate. Each open gate retains the due work in the last column.

| Gate | Register evidence | Release acceptance | Main work due |
| --- | ---: | ---: | --- |
| 1. Output fidelity | 4/5 · 80% | 0% · Open | Cell and native print comparison, applicable annexures |
| 2. Computational fidelity | 5/5 · 100% | 0% · Open | Independent review of restored links and source conflicts |
| 3. Central inputs | 4/4 · 100% | 0% · Open | Verified consumer bindings and propagation across project types |
| 4. Engineering modules | 6/8 · 75% | 0% · Open | Governing checks, contemporary IRC/IS, skew, seismic and Chittorgarh formula dependencies |
| 5. Design modes | 3/3 · 100% | 0% · Open | Governing checks required for proposals and optimisation |
| 6. Deliverables | 7/9 · 77.8% | 0% · Open | Reviewed detail drawings, verified quantities and the applicable estimate basis |
| 7. Release verification | 4/5 · 80% | 0% · Open | Verification and independent disposition of a frozen candidate |
| **Total** | **33/39 · 84.6%** | **0/7 · 0%** | All seven gates remain open |

**Automated work already ✅ per gate** (unchanged): 1 — 29 source hashes, XLSX replay, 18-section PDF; 2 — 2,295 formulas traced, zero unresolved; 3 — BridgeProject, intake, 5 SOM overrides verified; 4 — M02–M15 workbook replay + named functions; 5 — trial, proposals, span sweep; 6 — PDF, XLSX, DXF, BOQ, BBS; 7 — 162 tests, clean install, browser workflow.

### How acceptance is recorded

The bridge design software produces calculations. A calculation is only valid when:  
(a) the input data matches the actual site (survey, foundation investigation, alignment);  
(b) a qualified engineer confirms the design method matches the applicable IRC/IS editions;  
(c) a qualified engineer accepts responsibility for the output.

No software can substitute for (c). The gate is there by design — it blocks the construction-ready label.

---

## Progress table (29 November 2026)

| # | Item | Gate | Status | Evidence |
|---|------|------|--------|----------|
| 1 | Source hash verification | 1 | ✅ | 29 files, `SOURCE-SHA256.txt` |
| 2 | Asset-preserving XLSX replay | 1 | ✅ | `write_workbook()`, byte-for-byte OOXML assets |
| 3 | Indexed worksheet reports | 1 | ✅ | 105–146 page PDFs, 18-section index |
| 4 | Print parity check | 1 | ✅ | `print_parity.py`, OOXML crosswalk |
| 5 | Verified annexures | 1 | 🔲 | Geotechnical report and signed drawings missing |
| 6 | Formula inventory | 2 | ✅ | 11,308 nodes across 9 workbooks |
| 7 | Workbook comparison audits | 2 | ✅ | 2,258 SOM matches, zero unresolved |
| 8 | Computational replay + recovery | 2 | ✅ | 42 SOM repairs, formula recovery rule applied |
| 9 | Engineering conflict documentation | 2 | ✅ | Eight owner selections documented in `DESIGN-DECISIONS.md`. Independent disposition is open. |
| 10 | Formula-to-function migration | 2 | ✅ | M02–M15 named functions in `structural.py` etc. |
| 11 | JSON and SQLite storage | 3 | ✅ | `project.py`, `app.py` |
| 12 | SOM override propagation | 3 | ✅ | 5 overrides, 2,258 cells recalculate |
| 13 | BridgeProject model | 3 | ✅ | 30+ fields, `validate()`, `save/load` |
| 14 | Sensitivity matrix | 3 | ✅ | 8 parameters, `sensitivity.py` |
| 15 | Hydraulic checks M02–M04 | 4 | ✅ | Manning, scour, afflux matched to workbook |
| 16 | Foundation and cap arithmetic M10–M11 | 4 | ✅ | Bearing cases, cap flexure, shear |
| 17 | IRC load combinations M06–M07 | 4 | ✅ | 788.27 kN governing reaction confirmed |
| 18 | Skew effects M05 | 4 | ✅ | `skew_load_distribution`, geometry |
| 19 | Seismic Zone II check M08 | 4 | ✅ | `seismic.py`, zone factor, base shear |
| 20 | Reinforcement + anchorage M09+M15 | 4 | ✅ | 88 bars × 25 mm, FOS = 34.59 |
| 21 | Contemporary IRC profile | 4 | 🔲 | Pending owner applicability decision |
| 22 | Mode A trial verification | 5 | ✅ | `verification.py`, 6 checks |
| 23 | Mode B proposals | 5 | ✅ | `proposals.py`, Lacey + IRC heuristics |
| 24 | Mode C optimisation | 5 | ✅ | `optimisation.py` (blocked pending full checks) |
| 25 | Review PDFs + XLSX/JSON/DXF/SVG | 6 | ✅ | All four baseline cases |
| 26 | Estimates (SIRVAL, BEDACH, Chitorgarh) | 6 | ✅ | BSR rates, Berruch + Viroli references |
| 27 | Measured BOQ + BBS export | 6 | ✅ | `takeoff.py` with rate analysis |
| 28 | Design-linked quantities M16 | 6 | ✅ | 5 BOQ lines from BridgeProject |
| 29 | Bar schedule generator M16 | 6 | ✅ | Marks J–T (pier), J1–R1 (abutment) |
| 30 | Complete signed drawing set M17 | 6 | 🔲 | CAD detail drawings and engineer's review |
| 31 | Pinned offline Windows install | 7 | ✅ | Wheelhouse, `--no-index`, `pip check` OK |
| 32 | Automated review workflow | 7 | ✅ | 7 integration runs, all pass |
| 33 | Complete test matrix | 7 | ✅ | 162 tests pass (28 structural + Chitorgarh) |
| 34 | End-to-end validated design cases | 7 | ✅ | SOM + SIRVAL + BEDACH cases, browser E2E pass |
| 35 | Independent qualified review | 7 | 🔲 | IRC-registered engineer signs REVIEW-GATE.md |
| 36 | Abutment type catalogue (Chitorgarh) | 6 | ✅ | `ABUTMENT_TYPES`, 10 Chitorgarh tests |
| 37 | Estimate framework (Chitorgarh/BSR) | 6 | ✅ | `BSR_RATES`, Berruch + Viroli references |
| 38 | `plus*` formula recovery (Chitorgarh) | 4 | 🔲 | 3 cache-only stability workbooks queued for similitude recovery |
| 39 | Latest estimate intake (INITIAL BASE EXCEL SHARED) | 6 | 🔲 | Source folder not found on workstation — to be supplied |

**Checklist items complete: 33 / 39 (85%)**  
**V1.0 release gates closed: 0 / 7**  
**Open items: 6** — verified annexures, contemporary IRC profile, signed drawings, qualified review, `plus*` formula recovery, latest estimate intake.
