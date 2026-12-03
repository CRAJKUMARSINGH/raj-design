# Integration notes (agent completion notes → repo)

Base: `main` @ ec708a8. Applied from the agent notes in `PROGRAMME/notes/`.

- Added 10 asset prompts (01–10) and 10 sheet prompts (s01–s10), SPECS.md, README.md, DECISIONS-ASSETS.md under `assets/prompts/`.
- Added web assets: `deploy/public/assets/{hero,social,ui,drawings}` (elevation SVG, OG card, blend.css, bearing-pressure SVG).
- Wired elevation into `deploy/public/index.html` / `styles.css`; updated `deploy/test_publish.py` (4 tests pass).
- The next upstream commit, `b05caf3`, added the S03 abutment footing, S06 pier cap and S08 bar-bending schedule for review.

Main-app wiring on 30 November 2026 (this workspace, not the Netlify download page):

- `app.py` serves `deploy/public/assets/` at `/assets/`, shows the SOM elevation and bearing-pressure plates on the workspace, and links the programme register, integration notes and reviewer sign-off.
- `GET /signoff.json` reports `review_signoff.release_state()` (0/8 recorded, `construction_ready` false). The software still never records a disposition.
- `POST /governing` runs `structural_governing.from_demands` on caller-supplied loads only. Trial verification withholds that block unless `structural_demands` is supplied. Working-stress and limit-state results stay unranked unless `allow_mixed` is true.
- Parallel untracked work assimilated: `structural_governing.py` and `test_structural_governing.py` (design-path checks beside `structural.py` archive replay). Existing `abutment-footing-reinf.svg`, `pier-cap.svg` and `bar-bending-schedule.html` are linked when present.

Not applied in the first pass (reconciled here where the source notes allowed):
- `abutment-footing-reinf.svg` was supplied as a fragment in the first pass; a later agent supplied the full SVG under `deploy/public/assets/drawings/`, and the S03 drawing is now carried by `b05caf3`.
- One README table hunk (s08/s09 status rows) — its context never existed.
- The 15 `PROGRAMME/` week/gate files were described in the second notes file but their content was not included. Reconstructed on 30 November 2026 as templates bound to the current repo (6 spine registers, gates G1–G7, instruments E01/E02/E04/E06/E13/E16/E18/E30/EV-05, W1/W9/W10, handover/reviewer letter, addenda and demos). All value, count, name, date and signature fields are `—` or bracketed placeholders; all seven gates stay OPEN, all eight conflicts stay OPEN, and no engineering value is invented. See `./notes/Rajdesin1-agent-notes.md` for the source description.
- The 20th checklist item was applied directly to [REVIEW-GATE.md](../REVIEW-GATE.md).

On 2 December, both incoming directories were compared against upstream `b05caf3`. Every standalone file had a canonical counterpart. Of 38 comparable files in the engineering bundle, 35 matched and three documentation files had newer revisions upstream. The older integration bundle matched 31 of 34, with the same documentation differences. The raw bundles are retained locally under `handoff/code-junction-b05caf3/`.
