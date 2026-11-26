# RAJ-DESIGN

RAJ-DESIGN is an offline Windows bridge design review application. It recalculates the supplied SOM and SIRVAL workbook formulas, produces workbook-derived reports, and generates preliminary plan and elevation drawings. The current build is for engineering review. The V1.0 gate is open in [STATUS.md](STATUS.md).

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

**Legacy workbook verification** offers SOM submersible or SIRVAL high-level. Blank numeric fields retain source values. SOM supports HFL (m), SBC in the workbook's t/m² convention, and rock embedment (m). The original workbook converts the SBC by a factor of 10 for the linked kN/m² checks. SIRVAL uses archived source inputs and documents both span-dimension records.

**Preliminary geometry** calculates nominal openings, deck area and slab concrete from the displayed inputs. Plan and elevation files use metre coordinates. The defaults use the SIRVAL notes, with a trial 0.75 m slab thickness. Leave the rate at zero for an unpriced quantity or enter a rate in your chosen currency per m³. Skew in this form changes geometric projections only.

**Open a project** lets you reload a recent SQLite run or paste JSON downloaded from a saved run. Each run keeps its own exports in `output/projects/<run-id>/`. Copy that directory and `projects.sqlite` together to retain the saved runs and downloads.

## Build the sample outputs

```powershell
.venv\Scripts\python.exe -m unittest -v
.venv\Scripts\python.exe workbook.py
.venv\Scripts\python.exe integration.py output/verified/som samples/SOM-audit.json
.venv\Scripts\python.exe integration.py output/verified/som-hfl samples/SOM-changed.json
.venv\Scripts\python.exe integration.py output/verified/som-foundation samples/SOM-foundation.json
.venv\Scripts\python.exe integration.py output/verified/sirval samples/SIRVAL-audit.json
.venv\Scripts\python.exe verify_artifacts.py
.venv\Scripts\python.exe verify_http.py
```

`design-report.pdf` is the landscape worksheet publication. `recalculated.xlsx` retains the original workbook parts and writes fresh values to worksheet formula caches. `legacy.csv` and `legacy.pdf` contain the cell audit. `audit.json` records input overrides, compatibility edits, counts and selected named-function results. SIRVAL also exports its historical estimate workbook and audit. Formula inventory and print settings appear under `output/source-inventory/`.

The source files in `sources/` are covered by `SOURCE-SHA256.txt`. Use the outputs with the acceptance matrix, source map and issue register in [STATUS.md](STATUS.md).

To assemble the Windows review ZIP from the Git checkout, prepare the wheelhouse and sample outputs above, then run `.venv\Scripts\python.exe package_review.py`. The archive includes the tracked source, wheels, sample outputs and formula inventory.
