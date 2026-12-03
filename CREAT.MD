# Offline design query records

The local app exposes **Abutment design query** in the project workspace. Enter the question and available values. The app uses the selected abutment type and the six explicitly entered footing inputs for a trial contact and bearing check. Submit measured items, bar marks and rates in the existing takeoff JSON format for the estimate. A question with incomplete inputs still produces a review PDF and a list of the evidence needed.

Each request runs in Python using local dependencies. The local app requires no login, paid service, or AI assistant. The requested one-month period from 3 December 2026 to 3 January 2027 requires no configuration or account. The bundled app binds to localhost.

| File | Purpose |
| --- | --- |
| `outputs/YYYY-MM-DD_HHMMSS_IST_<design-slug>-<id>/input/query.json` | Submitted question, assumptions and values |
| `output/answer.json` inside the run | Computed results, missing evidence and review status |
| `output/design-report.pdf` inside the run | A4 landscape cover, index, technical report and estimate |
| `output/boq.csv`, `bar-schedule.csv`, `rate-analysis.csv` inside the run | Measured estimate and supporting exports when supplied |

## Test matrix

Run `python verify_design_queries.py` in the pinned environment. It sends 151 synthetic requests for each of three profiles through the actual local HTTP app. The six scenarios cover missing data, partial data, complete trial and estimate inputs, unpriced items, uplift, and bearing above the supplied limit. The three profiles use different question wording and the same input validation.

The suite writes one timestamped folder per request with `input/query.json` and `output/test-result.json`. The enclosing dated suite folder holds the reproducible input specification and an output summary with the revision, working-tree state, environment, counts and any errors. The reports and checks support engineering review. Full load generation and combinations, sliding, overturning, settlement, scour, reinforcement, detailing and independent approval are due for a complete design. The existing workbook replay remains available for detailed legacy case reports.

## Results on 3 December 2026

| Profile | Queries | Passed endpoint checks | Trial with priced estimate | Inputs or checks due |
| --- | ---: | ---: | ---: | ---: |
| Beginner | 151 | 151 | 25 | 126 |
| Intermediate | 151 | 151 | 25 | 126 |
| Advanced | 151 | 151 | 25 | 126 |
| Total | 453 | 453 | 75 | 378 |

The local evidence is in `outputs/2026-12-03_052850_IST_design-query-matrix/`. The earlier run at `052803` recorded a test-client setup failure. The corrected run verified the numerical contact and bearing results, the priced estimate totals, HTTP downloads, the A4 landscape page size, and the index and technical report text.

The Windows repository regression passed 174 tests, with zero failures, errors or skips. Its evidence is in `outputs/2026-12-03_052905_IST_repo-regression/`. Headless Edge loaded the synthetic example, submitted the form, displayed the trial status, and downloaded the PDF. That run is in `outputs/2026-12-03_053242_IST_abutment-browser-smoke/`.

The query report cites the SOM abutment calculation and the November and January BEDACH dispatch evidence when selected. The archive file survey found 300 PDFs, 248 DWGs and 236 Excel workbooks. File counts establish available material. Applying additional archive formulas and details requires mapping their sheet and drawing references, identifying revisions and load cases, and validating the result in the applicable project configuration.
