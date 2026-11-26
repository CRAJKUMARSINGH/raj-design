# RAJ-DESIGN review build

Verified on Windows x64, 26 November 2026, with CPython 3.12.14. The V1.0 acceptance gate remains open. The generated reports and drawings require independent qualified engineering review before construction.

## Acceptance checklist

| Gate | Evidence and remaining work |
| --- | --- |
| 1. Workbook and report fidelity | Verified the six original SHA-256 hashes. Recalculated XLSX copies preserve every package member outside the sheet XML byte-for-byte, including original drawings, charts, styles and print settings. The landscape PDFs use the 18-section index and available workbook assets, and the SOM copy includes two reconstructed longitudinal profiles and five archived slab plates. Exact Excel pagination, full style parity and the missing investigation and drawing annexures remain unverified. |
| 2. Computation | Inventory covers 2,943 XML formula nodes. SOM and both SIRVAL workbooks have per-cell comparisons. Named translations cover selected hydraulics and the SOM abutment bearing check. External precedents, text reviews, numeric differences and the rest of the formula-to-function migration remain open. |
| 3. Inputs and persistence | Typed SOM overrides for HFL, legacy SBC and rock embedment. Verified JSON import/export and SQLite run reload. Span, width and skew drive the separate preliminary geometry path. Bridge-wide mapping of span, width, materials, survey and loading remains open. |
| 4. Engineering modules | Available stages and gaps are listed below. Contemporary standards, structural skew effects, all foundation cases and seismic validation remain open. |
| 5. Design modes | Workbook replay verifies selected legacy inputs. Semi-automatic proposal and optimisation gates require complete load, geometry and compliance checks and cost inputs. |
| 6. Deliverables | Review PDF, preserved XLSX, CSV audit, JSON, DXF and SVG are generated. SIRVAL includes the archived estimate and rates. A project-specific detailed BOQ, rate analysis, BBS and signed detail drawings remain open. |
| 7. Release verification | Clean wheel-only install, unit regressions, offline CLI generation, local HTTP flow, Windows launcher startup, source hashes, XLSX package and PDF checks completed. Native Excel print parity, complete case verification and qualified review remain open. |

## Tests and runs

The original four-test suite reproduced the footing pressure failure. Original integrations against `output/` and `changed/` reproduced the archived SOM counts. The changed-run comparison is against the original stored SOM design and reflects the input perturbation.

| Run | Matched | Numeric differences | Review | Unresolved | Worksheet PDF pages |
| --- | ---: | ---: | ---: | ---: | ---: |
| V0.9 SOM baseline | 2,185 | 8 | 33 | 65 | 81 |
| V0.9 SOM modified HFL | 1,592 | 601 | 33 | 65 | 81 |
| Review SOM baseline | 2,207 | 0 | 33 | 51 | 93 |
| Review SOM modified HFL | 1,611 | 596 | 33 | 51 | 93 |
| Review SOM foundation perturbation | 1,536 | 667 | 37 | 51 | 93 |
| Review SIRVAL stability | 534 | 0 | 8 | 30 | 114 including estimate |
| Review SIRVAL estimate | 72 | 0 | 0 | 0 | Included with SIRVAL |

- Ten unit/regression tests pass. The unrounded 1 m strip pressure is 159.922568 kN/m². Reproducing workbook E82, G85, F100 and F101 gives 3.65 m resultant, 0.38 m eccentricity, 160.06 kN/m² and 89.40 kN/m². The general full-contact model now withholds an SBC verdict when a corner lifts.
- The three SOM workbook/audit stages took approximately 12 seconds each during concurrent clean-environment runs. End-to-end commands took approximately 18 seconds each. The SIRVAL stability and estimate stages took 8.1 and 1.8 seconds, with an end-to-end time of approximately 15 seconds.
- `launch.bat` started the server on Windows. The local HTTP test submitted geometry and SOM forms, reloaded a saved run, imported its JSON, downloaded PDF/JSON and checked error responses. The loopback request ran with permission because sandbox networking blocked it. The CLI sample computations ran with network access restricted.
- The clean Python 3.12 environment was created with `include-system-site-packages = false` and installed with `pip --no-index`. `pip check` reported no broken requirements. The Python 3.11 path has its own SciPy pin and remains untested.
- PDF QA extracted source and output text, checked current key figures and page geometry, and rendered representative index, calculation, chart, worksheet diagram and plate pages. Excel 15 printed the original SOM workbook read-only in 71 pages. A representative rendered comparison against this print confirmed the worksheet content but showed layout and pagination differences. The supplied compiled printout has 76 physical pages.

| Sensitivity evidence | Source and result |
| --- | --- |
| HFL 100.60 → 101.00 m | HYDRAULICS F4. Area C29 490.30 → 554.80 m². Manning discharge C35 899.929934 → 1105.124781 m³/s. Mean scour in afflux calculation B33 5.82 → 6.67 m. |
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
| M16 Quantities and estimation | Separate nominal slab concrete takeoff and archived SIRVAL estimate. Detailed quantity propagation, rate analysis, BOQ and BBS remain open. |
| M17 Parametric drawings | Metre-coordinate schematic plan and elevation in DXF/SVG. Complete parametric structural details remain open. |
| M18 Reporting | SOM and SIRVAL worksheet publications, indexed annexures and separate formula audits. Exact Excel parity and separately sourced verified annexures remain open. |
