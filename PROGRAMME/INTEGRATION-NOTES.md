# Integration notes (agent completion notes → repo)

Base: `main` @ ec708a8. Applied from the agent notes in `PROGRAMME/notes/`.

- Added 10 asset prompts (01–10) and 10 sheet prompts (s01–s10), SPECS.md, README.md, DECISIONS-ASSETS.md under `assets/prompts/`.
- Added web assets: `deploy/public/assets/{hero,social,ui,drawings}` (elevation SVG, OG card, blend.css, bearing-pressure SVG).
- Wired elevation into `deploy/public/index.html` / `styles.css`; updated `deploy/test_publish.py` (4 tests pass).

Not applied in the first pass (reconciled here where the source notes allowed):
- `abutment-footing-reinf.svg` — only a 4-line fragment was present.
- One README table hunk (s08/s09 status rows) — its context never existed.
- The 15 `PROGRAMME/` week/gate files were described in the second notes file but their content was not included. Reconstructed on 30 November 2026 as templates bound to the current repo (6 spine registers, gates G1–G7, instruments E01/E02/E04/E06/E13/E16/E18/E30/EV-05, W1/W9/W10, handover/reviewer letter, addenda and demos). All value, count, name, date and signature fields are `—` or bracketed placeholders; all seven gates stay OPEN, all eight conflicts stay OPEN, and no engineering value is invented. See `./notes/Rajdesin1-agent-notes.md` for the source description.
- `patches/REVIEW-GATE-20-items.patch` was not needed: the corresponding 20th checklist item was applied directly to `../REVIEW-GATE.md` (see §"REVIEW-GATE.md" above).
