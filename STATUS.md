# RAJ-DESIGN review build

Verified on Windows x64, 27 November 2026, with CPython 3.12.14. The V1.0 acceptance gate remains open. The generated reports and drawings require independent qualified engineering review before construction.

## V1.0 progress

**42.9% done (15 of 35) and 57.1% due (20 of 35).** Release acceptance remains **0 of 7 complete gates**. Each work item has equal weight and counts when the whole stated scope has verification evidence. Restoring two worksheet headings and ranking the remaining blockers advanced the computation work. Its acceptance items remain open.

| Gate | Done / due | Completed items | Open items |
| --- | ---: | --- | --- |
| 1. Output fidelity | 3 / 5 | Source hash verification; asset-preserving XLSX replay; indexed worksheet-derived reports | Excel print parity; full verified annexures |
| 2. Computational fidelity | 2 / 5 | Raw formula/layout inventory; workbook comparison audits | Unresolved dependencies; remaining engineering conflicts; independent formula-to-function migration |
| 3. Central inputs | 2 / 4 | JSON and SQLite project storage; verified SOM HFL, roughness, silt factor, SBC and embedment propagation | Bridge-wide project model and bindings; required structural sensitivity matrix |
| 4. Engineering modules | 2 / 6 | Independent SOM hydraulic checks; selected source-checked foundation and cap arithmetic | Validated loads and combinations; structural skew, seismic and foundation cases; complete reinforcement and anchorage checks; contemporary IRC profile |
| 5. Design modes | 0 / 3 | — | Complete trial verification; semi-automatic proposals; constrained optimisation |
| 6. Deliverables | 4 / 7 | Review PDFs; XLSX, JSON and DXF/SVG exports at documented scope; archived price/quantity audits; measured BOQ and BBS export from supplied inputs | Design-linked detailed quantities and rate analysis; model-driven bar geometry and detailing; complete drawing set |
| 7. Release verification | 2 / 5 | Pinned offline Windows installation and launch; automated review workflow and sample verification | Complete release test matrix; end-to-end validated design cases; independent qualified review |

### Work advanced in this update

- Restored the work-title formulas in `Deck Anchorage!A2` for SIRVAL and BEDACH high-level. Both titles come from the same workbook's independently corroborated pier heading. The source audit records the broken original expression and the replayed formula. The anchorage load inputs still require source evidence.
- Deck anchorage reports withhold the two fixed acceptance statements when their upstream values are unresolved. When values are available, the publication checks the original inequalities against the active calculation. The source workbooks retain the archived wording.
- Each case exports a ranked `dependency-priority.csv`. The SOM register traces 40 formulas to `AQUEDUCT ACROSS SOM RIVER 181205.xls` and 11 to `design of Pier Footing ayad bridge.xls`. The SIRVAL and BEDACH high-level lists show 12 formulas affected by `Deck Anchorage!F9` in each case. Counts are distinct within each source and can overlap between sources.
- The four baseline cases now contain 136 unresolved cells. There are 45 direct external references, 12 source formulas containing errors, and 79 downstream formulas. All 28 unit tests, seven legacy integrations and the browser download workflow passed.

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
| High-level | 825 | 779 | 9 | 33 | 145 |
| Submersible | 253 | 225 | 1 | 23 | 141 |

- Four formula records within merged `loadsumm ` ranges in each variant are retained in the raw inventory. The high-level workbook contains 40 shared members and one native array, `Tech Report!D3:K3`. The latter was freshly evaluated from `afflux calculation!A4:H4` and retained as an array in the exported copy. The combined five-workbook inventory contains 4,021 formula nodes.
- Of the 560 same-sheet, same-cell formula positions shared by high-level BEDACH and SIRVAL stability, all 560 have identical formula text when compared case-insensitively. High-level BEDACH and SOM share 727 positions, 706 with identical text. Submersible BEDACH and SOM share 221 positions, 145 with identical text. Agreement supports code reuse and formula provenance. Several BEDACH sheets contain fixed archived engineering outputs.
- Submersible `loadsumm ` contained 60 `=#N/A` formulas with archived result caches. The replacements were identical in high-level BEDACH and SIRVAL and use only local `LLOAD` cells. Replaying those links on the supplied submersible `LLOAD` inputs reproduced all 60 source results. The audit records original and reconstructed expressions. Eleven invalid print-only names were removed from generated submersible copies so the workbook parser could open them.
- High-level unresolved results comprise 29 Deck Anchorage formulas and four cantilever stress-diagram formulas tied to an external drawing. Submersible unresolved results are 23 Deck Anchorage formulas. The anchorage sheets are hidden in both originals; the reports retain them for review. Structural skew validation remains open.
- The 17-test unit suite passed, including estimate reconciliation, abutment diagnostics, title-array preservation, load-summary recovery, and the independent afflux, cap and measurement checks. Both CLI reports generated successfully. Representative PDF pages for both variants were rendered and inspected. These include the index, abutment findings, reinforcement and SBC exhibits, estimates and measurement tables.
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
| 1. Workbook and report fidelity | Verified all eight source hashes. Recalculated XLSX copies preserve drawings, charts and styles byte-for-byte. Only worksheet XML and the documented invalid print definitions in the submersible BEDACH copy are edited. PDF uses the 18-section index, with a linked BEDACH estimate section. Exact Excel pagination, full style parity and missing source annexures remain unverified. |
| 2. Computation | Inventory covers 4,021 XML formula nodes, including BEDACH. Named translations cover selected hydraulics and abutment checks. External precedents, text reviews and the rest of the formula-to-function migration remain open. |
| 3. Inputs and persistence | Typed SOM overrides for HFL, Manning roughness, legacy scour silt factor, SBC and rock embedment. Verified JSON import/export and SQLite run reload. Span, width and skew drive the separate preliminary geometry path. Bridge-wide mapping of span, width, materials, survey and loading remains open. |
| 4. Engineering modules | Available stages and gaps are listed below. Contemporary standards, structural skew effects, all foundation cases and seismic validation remain open. |
| 5. Design modes | Workbook replay verifies selected legacy inputs. Semi-automatic proposal and optimisation gates require complete load, geometry and compliance checks and cost inputs. |
| 6. Deliverables | Review PDF, preserved XLSX, CSV audit, JSON, DXF and SVG are generated. SIRVAL and BEDACH include archived estimate details and rates. BEDACH additionally reconciles its priced line items and totals. The measured takeoff exports a BOQ and BBS from supplied data. Design-linked quantities, rate analysis, automated bar detailing and signed detail drawings remain open. |
| 7. Release verification | Clean wheel-only install, unit regressions, offline CLI generation, local HTTP flow, Windows launcher startup, source hashes, XLSX package and PDF checks completed. Native Excel print parity, complete case verification and qualified review remain open. |

## Tests and runs

The original four-test suite reproduced the footing pressure failure. Original integrations against `output/` and `changed/` reproduced the archived SOM counts. The changed-run comparison is against the original stored SOM design and reflects the input perturbation.

| Run | Matched | Numeric differences | Review | Unresolved | Worksheet PDF pages |
| --- | ---: | ---: | ---: | ---: | ---: |
| V0.9 SOM baseline | 2,185 | 8 | 33 | 65 | 81 |
| V0.9 SOM modified HFL | 1,592 | 601 | 33 | 65 | 81 |
| Review SOM baseline | 2,207 | 0 | 33 | 51 | 95 |
| Review SOM modified HFL | 1,611 | 596 | 33 | 51 | 95 |
| Review SOM foundation perturbation | 1,536 | 667 | 37 | 51 | 95 |
| Review SOM roughness and silt perturbation | 1,760 | 447 | 33 | 51 | 95 |
| Review SIRVAL stability | 534 | 0 | 9 | 29 | 115 including estimate |
| Review SIRVAL estimate | 72 | 0 | 0 | 0 | Included with SIRVAL |

- Ten unit/regression tests pass. The unrounded 1 m strip pressure is 159.922568 kN/m². Reproducing workbook E82, G85, F100 and F101 gives 3.65 m resultant, 0.38 m eccentricity, 160.06 kN/m² and 89.40 kN/m². The general full-contact model now withholds an SBC verdict when a corner lifts.
- The three SOM workbook/audit stages took approximately 12 seconds each during concurrent clean-environment runs. End-to-end commands took approximately 18 seconds each. The SIRVAL stability and estimate stages took 8.1 and 1.8 seconds, with an end-to-end time of approximately 15 seconds.
- In the latest concurrent generation, each SOM stability workbook/audit stage took 15.7–15.9 seconds. The SIRVAL stability stage took 10.3 seconds. BEDACH high-level and submersible workbook/audit stages took 16.7 and 14.0 seconds.
- `launch.bat` started the server on Windows. The local HTTP test submitted geometry and SOM forms, reloaded a saved run, imported its JSON, downloaded PDF/JSON and checked error responses. The loopback request ran with permission because sandbox networking blocked it. The CLI sample computations ran with network access restricted.
- The clean Python 3.12 environment was created with `include-system-site-packages = false` and installed with `pip --no-index`. `pip check` reported no broken requirements. The Python 3.11 path has its own SciPy pin and remains untested.
- PDF QA extracted source and output text, checked current key figures and page geometry, and rendered representative index, calculation, chart, worksheet diagram and plate pages. Excel 15 printed the original SOM workbook read-only in 71 pages. A representative rendered comparison against this print confirmed the worksheet content but showed layout and pagination differences. The supplied compiled printout has 76 physical pages.

| Sensitivity evidence | Source and result |
| --- | --- |
| HFL 100.60 → 101.00 m | HYDRAULICS F4. Area C29 490.30 → 554.80 m². Manning discharge C35 899.929934 → 1105.124781 m³/s. Mean scour in afflux calculation B33 5.82 → 6.67 m. |
| Manning roughness 0.033 → 0.036 and silt factor 1.5 → 1.7 | HYDRAULICS C32 and afflux calculation G27. Manning discharge C35 899.929934 → 824.935773 m³/s. Mean scour B33 5.82 → 5.27 m. |
| SBC 20 → 25 t/m² | STABILITY CHECK FOR PIER E17. Linked STABILITY CHECK ABUTMENT E138 changes from 200 to 250 kN/m² in the workbook convention. |
| Embedment 1.50 → 1.70 m | STABILITY CHECK FOR PIER E19. Footing level E20 91.97 → 91.77 m. |
| Skew 25° | SIRVAL-note trial geometry gives 8.5881 m normal clear span and 9.2684 m support length. Validated metre DXF entities and HFL line layer. |

## Computation and source reconciliation

- SOM has 2,295 raw formula nodes, including 222 shared members. SIRVAL stability has 576 and the estimate has 72. There are zero array formulas. The ordinary openpyxl audit sees 2,291 + 572 + 72 = 2,935 because both stability workbooks place formulas in `loadsumm ` G6:G9 inside merged ranges. The raw inventory retains the eight external formulas and identifies their merged-cell status.
- Fourteen heading cells are recovered by resolving the scalar leftmost reference of an archived single-row range. Thirteen scoped-name and three existing external-to-local SOM compatibility repairs are listed by cell in each audit JSON. The three external-to-local references remain provisional.
- Formula-to-function mappings include `som_river_section` for HYDRAULICS A6:G27, `som_bed_slope` for Bed Slope D19:J24, `manning_flow` for HYDRAULICS C29:C35, `som_scour` for afflux calculation C13:B33, and `som_abutment_bearing` for STABILITY CHECK ABUTMENT E82/G85/F100/F101. The named hydraulic and scour results are cross-checked against the fresh workbooks. Other direct dependencies are inventoried as range/name tokens in `output/source-inventory/formulas.csv`.
- The 51 SOM failures include 40 direct references to the missing TROUGH workbook, two direct STRESS DIAGRAM references and nine dependent formulas. The related external-link caches show 3.6 m and 0 for D18 and B21 in both archived stress sources. Internal diagrams instead have different widths or meanings. The failed pressures remain unresolved pending the original link sources and engineering confirmation.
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
| 43, 53 | Original printed river and road longitudinal profiles. Replotted from annotated reference chainages and levels. The river profile is distinct from the workbook's simplified Bed Slope table. |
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
| SOM pier peak-pressure deductions | `STABILITY CHECK FOR PIER!D225` and `D279` subtract 12 kN/m² from the peak implied by the worksheet force and biaxial moments. `FOOTING DESIGN!E17` uses D279. Confirm the reason for the adjustment and approved footing input before validating the redistribution calculation. |
| Shear conclusions | Footing page 58 and abutment footing page 11 pair “< Actual Shear Stress” text with computed stresses below the stated 0.23 N/mm² limit. Confirm the intended checks and detail requirements, then replace fixed conclusions with computed statements. |
| External dependencies | Seek the original TROUGH, STRESS DIAGRAM, load-summary precedent files and SIRVAL links. Audit formulas with these sources present and confirm the three provisional SOM references. |
| Estimate and reinforcement | Confirm quantity dimensions, number of repeated elements, bar bends/lengths, applicable rate schedule, measurement rules and drawing references before completing BBS and rate analysis. The original SIRVAL estimate rates remain historical. |
| Standards and load scope | Verify governing IRC/IS editions, load combinations, seismic applicability and skew structural effects before providing a contemporary profile or dimensional optimisation. |

## Module coverage

| Modules | Current coverage |
| --- | --- |
| M01 Project management | Versioned legacy JSON, saved SQLite runs, SOM and SIRVAL forms. |
| M02 River section and bed slope, M03 Hydraulics, M04 Afflux and scour | Worksheet replay and charts, named SOM section/slope/Manning/scour. Modern code validation remains open. |
| M05 Deck geometry | Independent geometry calculations and preliminary plan/elevation. Global workbook propagation remains open. |
| M06 IRC live loads, M07 Load combinations | Archived live-load sheets and cases replayed. Generalised validated vehicle placement and governing combinations remain open. |
| M08 Pier stability, M09 Pier reinforcement, M10 Footing pressure, M11 Pier cap | Workbook calculations and drawings reproduced to the extent available. Missing dependencies, pressure redistribution and independent checks remain open. |
| M12 Abutment stability, M13 Footing/reinforcement, M14 Cap and dirt wall | Worksheet replay plus independent trial and legacy abutment bearing. Footing external links and detailed steel checks remain open. |
| M15 Deck anchorage | Worksheet replay. Bar area and detailing evidence require reconciliation. |
| M16 Quantities and estimation | Nominal slab takeoff, archived SIRVAL/BEDACH estimates, BEDACH measurement checks and measured BOQ/BBS exports. Design-linked takeoff, rate analysis and automatic cut lengths remain open. |
| M17 Parametric drawings | Metre-coordinate schematic plan and elevation in DXF/SVG. SOM and SIRVAL schematics use source workbook geometry and are included in PDF section 11. Complete parametric structural details remain open. |
| M18 Reporting | SOM and SIRVAL worksheet publications, indexed annexures and separate formula audits. Exact Excel parity and separately sourced verified annexures remain open. |
