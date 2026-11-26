# RAJ-DESIGN

RAJ-DESIGN is an offline Windows bridge design review application. It recalculates the supplied SOM, SIRVAL and BEDACH workbook formulas, produces workbook-derived reports, and generates preliminary plan and elevation drawings. The current build is for engineering review. The V1.0 gate is open in [STATUS.md](STATUS.md).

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

## Review a case

**Legacy workbook verification** offers SOM submersible, SIRVAL high-level, BEDACH high-level skew and BEDACH submersible skew. Blank numeric fields retain source values. SOM supports HFL (m), Manning roughness, legacy scour silt factor, SBC in the workbook's t/m² convention, and rock embedment (m). The original workbook converts the SBC by a factor of 10 for the linked kN/m² checks. SIRVAL and BEDACH use archived source inputs.

Download **Unresolved source references CSV** for unresolved cells and their traceable precedents. The register identifies external workbook filenames, literal Excel errors in input cells, and downstream references through explicit cells and ranges. The calculation audit shows the original and replayed formulas and the evaluation status.

Use **Dependency recovery priority CSV** to see which source workbook or input cell affects the largest number of unresolved formulas. A formula can appear in several source counts when it has multiple broken inputs.

**SOM foundation bearing** displays the current calculated peak pressure and active SBC. The PDF and audit JSON also show the worksheet peak, the model minimum and the source cells. The model screens full contact for ten pier cases and the span-loaded abutment. Uplift withholds the capacity verdict.

**SOM and SIRVAL arrangement drawings** use the workbook span and deck dimensions in the PDF, metre-coordinate DXF and SVG. SOM HFL changes propagate to the elevation. SIRVAL uses the stability workbook's 11.20 m c/c spacing, with the 10.80 m c/c record from the design notes shown alongside it. These schematics show the deck and support axes for review.

**BEDACH review** opens the source-specific abutment, cantilever and return-wall worksheets and their available stress diagrams and reinforcement details. The report includes the technical report, cost abstract, general abstract and bridge measurements. The estimate audit computes each available amount from the archived quantity and rate. Section 8 gives the archived footing pressure alongside a separate longitudinal eccentricity screen. Section 19 shows the cost reconciliation and the archived rate basis. The measurement audit checks rectangular volume rows against the archived quantities.

**Measured BOQ and bar bending schedule** accepts project JSON through the browser. The [synthetic example](samples/takeoff-example.json) shows the input format. Enter rectangular dimensions in metres, bar diameter and cut length in millimetres, and unit bar mass in kg/m. Use the approved cut length including any bend or hook allowances. Each line needs a measurement or drawing reference. Optional rates are per m³ or kg in the stated currency. Any priced line requires a rate basis. A complete total is shown once all lines are priced. Use the project's verified drawings and rates for actual quantities.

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

`design-report.pdf` is the landscape worksheet publication. `recalculated.xlsx` retains the original workbook parts and writes fresh values to worksheet formula caches. `legacy.csv` and `legacy.pdf` contain the cell audit. `audit.json` records input overrides, compatibility edits, counts and selected named-function results. SIRVAL also exports its historical estimate workbook and audit. Formula inventory and print settings appear under `output/source-inventory/`.

The source files in `sources/` and the two BEDACH workbooks in `CODE-JUNCTION/` are covered by `SOURCE-SHA256.txt`. Use the outputs with the acceptance matrix, source map and issue register in [STATUS.md](STATUS.md).

To assemble the Windows review ZIP from the Git checkout, prepare the wheelhouse and sample outputs above, then run `.venv\Scripts\python.exe package_review.py`. The archive includes the tracked source, wheels, sample outputs and formula inventory.
