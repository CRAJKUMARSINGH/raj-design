# RAJ-DESIGN

## Standing order for design runs and test evidence

Save every design request and artifact-producing test run locally under `outputs/` in a unique `YYYY-MM-DD_HHMMSS_IST_<design-or-suite-slug>` folder using Asia/Kolkata time. This is permanent repository policy. Keep submitted inputs and assumptions in `input/` and the answer, report, drawings, estimates and validation evidence in `output/`. Give each suite case and rerun its own folder and record exact inputs, observed results, pass or fail status and errors. Record the revision, environment, totals and any mocked services in the suite summary. Use synthetic inputs for shared test evidence. Keep confidential files and credentials out of deployment and published reports.

Run `python verify_synthetic_bridges.py` from the repository root for 453 deterministic bridge trials or add `--quick` for 30 representative trials. The suite writes `per-engineer.csv` and `summary.json`, with the posted intake XLSX, exact JSON and audit retained under each case folder. Replay one case with `python verify_synthetic_bridges.py --replay <case-folder>/input/submitted.json`. An execution pass means the checks behaved as expected. A partial design means the available preliminary components ran and full bridge design remains open.

Use `python verify_synthetic_bridges.py --bsr` for the Rajasthan PWD 2025-26 rate replay. In the takeoff form, select a saved INR intake with its estimate date and use the exact `rate_item` code for a matching measured line. The registry supports `raj-bsr:11.4-v` for M25 open-foundation concrete, `raj-bsr:11.7` for installed HYSD foundation steel, and `raj-bsr:13.1-ii` for M25 superstructure concrete. Choose a code only when the item scope and schedule apply. The codes resolve from 1 April 2025 to 31 March 2026 for Rajasthan PWD road and bridge works other than NH and PMGSY. The takeoff provenance download records the item, effective date, PDF filename and page, printed rate and unit, and any unit conversion. Unsupported or out-of-period codes stay unpriced.


The localhost **Abutment design query** provides an offline review PDF with an index, technical report and estimate.

For the JSON abutment query, use `footing_measurement` with `item`, `count`, `thickness_m`, and a measurement `reference` to extend `takeoff` with a gross rectangular footing line. The width and length come from the submitted `footing`. Submit reinforcement as measured `takeoff.bars` with drawing references, quantities, cut lengths and unit masses. A missing thickness withholds the concrete line and preserves any valid submitted bar takeoff. Biaxial uplift and settlement decisions remain subject to verified engineering inputs.


RAJ-DESIGN is an offline Windows bridge design review application. It recalculates the supplied SOM, SIRVAL and BEDACH workbook formulas, produces workbook-derived reports, and generates preliminary plan and elevation drawings. The current build is for engineering review. The V1.0 gate is open in [STATUS.md](STATUS.md).

[Project objective and acceptance register](PROJECT%20OBJECTIVE.MD)

The [project objective and scorecard](PROJECT%20OBJECTIVE.MD) record the full scope, all 35 checklist items and the evidence required for release.

## Standing orders

These rules apply to every session on this repository.

1. **Keep folders always, even if empty.** Never delete or drop a folder for being empty. In particular, `Attached_Assets/` and `CODE-JUNCTION/` are preserved folders; each is held by a `.gitkeep` file so it survives in the repository even when it holds no other content.

## Install and open on Windows

Use Windows x64 with Python 3.12 for the verified dependency set. Python 3.11 can use the alternate SciPy pin in `requirements.txt`.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-win-py312.lock
.\launch.bat
```

Open [the local RAJ-DESIGN app](http://127.0.0.1:8765). Keep the command window open during use. Press Ctrl+C in that window to stop the server.

For installation on an offline Windows x64 workstation, download wheels on a connected Windows x64 machine with Python 3.12, then transfer the wheelhouse with the project folder.

```powershell
py -3.12 -m pip download --only-binary=:all: -r requirements-win-py312.lock -d wheelhouse
.venv\Scripts\python.exe -m pip install --no-index --find-links wheelhouse -r requirements-win-py312.lock
```

## Netlify production

The [production download and setup page](https://raj-design.netlify.app/) serves `deploy/public`. Bridge calculations, project storage, and report generation run on the Windows workstation.

Run `py -3.12 -B -m unittest discover -s deploy -v` before publishing. The current site uses a manual Netlify deployment. From the repository root, maintainers with access can deploy the checked files with `netlify deploy --site raj-design --prod --dir deploy/public --no-build`. `netlify.toml` defines the publish directory, build checks and HTTP headers for Git-connected builds.

## Review a case

Download the **User Input template**, fill the **Project** sheet and submit the completed input file. The app loads the archived design workbooks internally. Cross-sections, L-section and Unit Rates are supporting sheets you can supply when the data is available. The app saves the input file, exports normalized project JSON and identifies missing project evidence. Keep the HFL and both surveys on the same datum. Enter a distinct section or profile ID for each line and list offsets or chainages in increasing order.

After upload, **Survey geometry and longitudinal grades JSON** shows wetted width, area and wetted perimeter at the supplied HFL and the signed grade between each pair of longitudinal stations. The review flags cross-section endpoints below HFL and withholds hydraulic radius when the survey does not cover the full wetted section. An adopted hydraulic slope, design discharge and verified structural bindings still require project evidence.

Use **Schematic geometry from intake** after confirming alignment and entering any skew angle. The saved intake provides the deck width, HFL and alignment. Enter the trial span count, spacing, pier width, deck thickness and deck level to download the scheme in DXF and SVG. The linked run records the intake ID and the trial dimensions. The schematic supports skew angles below 60° in magnitude. Governing clearances and structural checks require separate verification.

The **Chittorgarh BEDACH** intake links provide separate high-level and submersible seeds. Each has 35 rates transcribed from its archived estimate, with source cells and any unit conversion in the rate source column. Where the two source records differ, such as pier spacing, both values are preserved for review. Complete the missing survey, datum and abutment inputs. These BSR Road 2022 rates have no verified effective date in the workbook. Enter the approved dated rate revisions and estimate date when you want the schedule to price measured quantities.

For a price revision, add a new row with the same item code and unit and a new effective date. The active rate is the latest one on or before the estimate date. Select the saved intake in **Measured BOQ and bar bending schedule** and put its item code in `rate_item` on the measured line. Use `m3` for concrete volumes and `kg` for bars. Each priced run records the rate, source and date. New-project formula bindings for alignment, surveys, deck width and abutment type still require verification.

**Legacy workbook verification** offers SOM submersible, SIRVAL high-level, BEDACH high-level skew and BEDACH submersible skew. Blank numeric fields retain source values. SOM supports HFL (m), Manning roughness, legacy scour silt factor, SBC in the workbook's t/m² convention, and rock embedment (m). The original workbook converts the SBC by a factor of 10 for the linked kN/m² checks. SIRVAL and BEDACH use archived source inputs.

Open **Bridge archive benchmarks** in the offline workspace to generate the approved Word evidence review. The run includes CHAP hydraulics, Parwan pressures and footing shear, Ayad consistency checks, BEDACH drawing applicability, and a separate Larathi report and historical BOQ. From the command line, run `python word_archive.py`. Each run saves source hashes and exact input files alongside the A4 PDF reports, CSVs and JSON audit. BEDACH workbook reports include the archived drawing applicability exhibit in Section 11. The archived files and generated downloads are for local engineering review.

Download **Unresolved source references CSV** for unresolved cells and their traceable precedents. The register identifies external workbook filenames, literal Excel errors in input cells, and downstream references through explicit cells and ranges. The calculation audit shows the original and replayed formulas and the evaluation status.

**Formula reconstruction evidence** is published for recovered SOM, SIRVAL and BEDACH links. Each record identifies the original error, replayed local formula, source cells and engineering basis. SOM now has 42 records: 40 `TROUGH` literals and two footing `STRESS DIAGRAM` inputs from the supplied workbooks in `sources/legacy/`. These links are computational aids, not independently validated design conclusions. The generated PDF withholds the two deck-anchorage acceptance statements until qualified engineering review. All seven legacy sample runs now evaluate without unresolved formulas.

**Footing and cap shear** in the PDF compares the active worksheet stress with that worksheet's limit. Unavailable stresses withhold the comparison, and negative stresses flag the sign convention for review. The recovered SOM footing stresses are now compared with their worksheet limits. The audit JSON retains the source cells and original statements. Reinforcement and detailing require separate engineering checks.

Use **Dependency recovery priority CSV** to see which source workbook or input cell affects the largest number of unresolved formulas. A formula can appear in several source counts when it has multiple broken inputs.

**SOM foundation bearing** displays the current calculated peak pressure and active SBC. The PDF and audit JSON also show the worksheet peak, the model minimum and the source cells. The model screens full contact for ten pier cases and the span-loaded abutment. Uplift withholds the capacity verdict.

The SOM footing width comparison holds the active worksheet loads fixed and checks the legacy strip arithmetic at three archived widths. See `shear_width_review` in the audit JSON for the source cases and per-cell comparisons. The calculated spacing comes from the legacy expression. Detailing limits still require engineering verification.

**SOM and SIRVAL arrangement drawings** use the workbook span and deck dimensions in the PDF, metre-coordinate DXF and SVG. SOM HFL changes propagate to the elevation. SIRVAL uses the stability workbook's 11.20 m c/c spacing, with the 10.80 m c/c record from the design notes shown alongside it. These schematics show the deck and support axes for review.

The SOM report includes eight archived drawing and survey annexures and embeds their original PDFs. Use the PDF outline to find the river and road profiles and the archived arrangement, pier, slab anchorage and abutment drawings. The arrangement pages show current worksheet levels alongside archival drawing labels.

**Design casebook** shows archived geometry and footing values for SOM, SIRVAL and both BEDACH variants. Each value includes its worksheet cell and unit cell. The view verifies the workbook hash, project title, row label and units. Download JSON from the casebook page for the original precision and source details. [Casebook development plan](CASEBOOK.md)

**SOM flood-level options** compares the workbook baseline with two HFL-only variants drawn from archived Kherwara notes. The comparison links the workbook cells, elevation drawings, PDF reports and review findings. [Build and review the comparison](DESIGN-OPTIONS.md)

**BEDACH drawing issue check** compares the archived submersible workbook, arrangement drawing and bar schedule copies. It flags the support-spacing difference and retains the January abutment sheets with their archive issue provenance. [Build and review the evidence bundle](DESIGN-OPTIONS.md)

**BEDACH review** opens the source-specific abutment, cantilever and return-wall worksheets and their available stress diagrams and reinforcement details. The report includes the technical report, cost abstract, general abstract and bridge measurements. The estimate audit computes each available amount from the archived quantity and rate. Section 8 gives the archived footing pressure alongside a separate longitudinal eccentricity screen. Section 19 shows the cost reconciliation and the archived rate basis. The measurement audit checks rectangular volume rows against the archived quantities.

**Measured BOQ and bar bending schedule** accepts project JSON through the browser. The [synthetic example](samples/takeoff-example.json) shows the input format. Enter rectangular dimensions in metres, bar diameter and cut length in millimetres, and unit bar mass in kg/m. Use the approved cut length including any bend or hook allowances. Each line needs a measurement or drawing reference. Optional rates are per m³ or kg in the stated currency. Any priced line requires a rate basis. A complete total is shown once all lines are priced. Use the project's verified drawings and rates for actual quantities.

The [rate-analysis example](samples/takeoff-rate-analysis.json) shows how to build a unit rate with `rate_components`. Each component lists the input unit, quantity consumed per output unit, input unit cost and source reference. Choose a direct rate or a component build-up on each line. The BOQ uses the resulting unit rate and `rate-analysis.csv` shows the component calculations.

To bring deck concrete into a takeoff, select an existing preliminary geometry, SOM or SIRVAL run from **Deck geometry** and add `"deck": {"item": "DECK-CONCRETE"}` to the takeoff JSON. The line uses span count × centre spacing × deck width × slab thickness and retains the run and worksheet references. Add `rate_item` in that object to select a dated m³ rate, or enter a direct rate or component build-up. Each saved takeoff retains its quantity and rate inputs. Generate a new takeoff to use a revised geometry run. The result is gross slab concrete before joint deductions and other detailing.

**Preliminary geometry** calculates nominal openings, deck area and slab concrete from the displayed inputs. Plan and elevation files use metre coordinates. The defaults use the SIRVAL notes, with a trial 0.75 m slab thickness. Leave the rate at zero for an unpriced quantity or enter a rate in your chosen currency per m³. Skew in this form changes geometric projections only.

**Open a project** lets you reload a recent SQLite run or paste JSON downloaded from a saved run. Each run keeps its own exports in `output/projects/<run-id>/`. Copy that directory and `projects.sqlite` together to retain the saved runs and downloads.

## Build the sample outputs

```powershell
.venv\Scripts\python.exe -m unittest -v
.venv\Scripts\python.exe workbook.py
.venv\Scripts\python.exe integration.py output/verified/som samples/SOM-audit.json
.venv\Scripts\python.exe integration.py output/verified/som-hfl samples/SOM-changed.json
.venv\Scripts\python.exe integration.py output/verified/som-foundation samples/SOM-foundation.json
.venv\Scripts\python.exe integration.py output/verified/som-hydraulic-inputs samples/SOM-hydraulic-inputs.json
.venv\Scripts\python.exe integration.py output/verified/sirval samples/SIRVAL-audit.json
.venv\Scripts\python.exe integration.py output/verified/bedach-high samples/BEDACH-high.json
.venv\Scripts\python.exe integration.py output/verified/bedach-submersible samples/BEDACH-submersible.json
.venv\Scripts\python.exe takeoff.py samples/takeoff-example.json output/verified/takeoff-demo
.venv\Scripts\python.exe verify_artifacts.py
.venv\Scripts\python.exe verify_http.py
```

Generated engineering PDFs use A4 landscape with a 15 mm content margin on each edge. Running headers and review footers sit in the margin bands. Preserved source PDFs retain their original page geometry.

`design-report.pdf` is the landscape worksheet publication. `recalculated.xlsx` retains the original workbook parts and writes fresh values to worksheet formula caches. `legacy.csv` and `legacy.pdf` contain the cell audit. `audit.json` records input overrides, compatibility edits, counts, reconstruction evidence, withheld checks and selected named-function results. SIRVAL also exports its historical estimate workbook and audit. Formula inventory and print settings appear under `output/source-inventory/`.

The original files in `sources/` and the preserved legacy inputs in `sources/legacy/` are covered by `SOURCE-SHA256.txt`. The original SOM `.xls` workbooks are preserved as authoritative legacy sources; their `.xlsx` copies remain the machine-readable runtime inputs. The original/converted pairs have identical sheet names, formula-record counts and cached values across 7,698 aqueduct cells and 213 footing cells. All 20 `TROUGH` references are literals, and the footing `STRESS DIAGRAM` chain is directly corroborated.

In the Git checkout, use `CODE-JUNCTION/` for incoming patches and temporary integration work. Promote accepted changes to the application, tests or documentation and keep permanent source evidence in `sources/`.

The non-runtime attachments remain preserved evidence: the bar schedule and estimate belong to the SOM aqueduct, `design of Pier Footing JAKHAM 060905.xls` and `PIER HFL.xls` belong to the Jakham aqueduct, `COMPLETE DESIGN.pdf` belongs to the Larathi bridge, and `Deck Slab Drawings.pdf` contains five scanned standard slab sheets. The six SOM archive drawing PDFs are project-specific KHERWARA annexures and are byte-identical to files in `E:\BRIDGE DESIGN`, including six files preserved locally under renamed filenames. The Jakham footing does not resolve the SOM link to `design of Pier Footing ayad bridge.xls`: its internal title is Jakham and its `STRESS DIAGRAM!B21` is 0.36 m² versus the SOM cache's 0. The original aqueduct workbook contains VBA and embedded OLE objects; these are preserved byte-for-byte and are never executed. See `output/verified/code-junction/source-check.json` and [STATUS.md](STATUS.md) for cell-level evidence and open provenance issues. Office `~$` lock files are excluded from inventories and packaging.

`bridge_archive_check.py` audits `E:\BRIDGE DESIGN` read-only. It inventories 236 workbooks and matches 20 local source or attachment files to archive files by SHA-256. The original SOM `.xls` and registered `.xlsx` have the same 26 sheets and all 2,295 raw formula positions. The ordinary parser exposes 2,291 formula cells because four formulas are merged members; the five ordinary-parser cache differences are four merged `#REF!` caches and one unreferenced conversion-text cell at `LLOAD!Q195`. No formula references Q195.

The exact Ayad footing filename occurs once, in Navratna Complex; the older Sisarama path named by one SOM BIFF link is absent. Its local formula chain is internally consistent, but its 4.2 m footing width conflicts with the original SOM cache's 3.6 m. The archived SOM pier drawing gives a third record of 3.8 m. The runtime source selection is unchanged pending engineering confirmation. The precedent scan read 234 of 236 workbooks and found no match for the four required Ayad load, moment and pressure cells; one encrypted workbook and one invalid-XML BEDACH workbook are explicitly recorded as unreadable. Similarly named high-level and submersible files fail project, worksheet, value or unit checks, so none is accepted for automatic repair substitution.

To regenerate the evidence when the archive is available, run:

```powershell
.venv\Scripts\python.exe code_junction_check.py
.venv\Scripts\python.exe bridge_archive_check.py "E:\BRIDGE DESIGN"
```

To assemble the Windows review ZIP from the Git checkout, prepare the wheelhouse and sample outputs above, then run `.venv\Scripts\python.exe package_review.py`. The archive includes the review source, all source workbooks and PDFs in `SOURCE-SHA256.txt`, pinned wheels, sample outputs, formula inventory and source-check evidence. Packaging verifies archive integrity and every source hash in the manifest, excludes Office lock files, and replaces the final ZIP only after those checks pass.
