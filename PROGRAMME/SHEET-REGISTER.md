# Sheet register

The eight drawing sections of the 18-section index (11–18), tracked as sheets. Titles are taken from the 18-section index (`../template_report.py`, `SECTIONS`).

Every sheet is issued `PRELIMINARY` and unstamped until W9. **No sheet reaches `SIGNED` before W9.** `Rev`, `Drawn` and `Checked` are filled in W7; `Stamp` stays `none` until a reviewer applies it in W9 or later.

| Sheet | Title | Rev | Drawn | Checked | State | Stamp |
|:-----:|-------|:---:|:-----:|:-------:|:-----:|:-----:|
| S11 | General Arrangement Drawing | — | — | — | PRELIMINARY | none |
| S12 | Details of Pier Complete Drawing | — | — | — | PRELIMINARY | none |
| S13 | Pier Reinforcement Details | — | — | — | PRELIMINARY | none |
| S14 | Details of Bottom Anchorage of Pier | — | — | — | PRELIMINARY | none |
| S15 | Details of Reinforcement in Pier cap | — | — | — | PRELIMINARY | none |
| S16 | Deck Slab Anchorage Detail | — | — | — | PRELIMINARY | none |
| S17 | Details of Abutment Complete Drawing | — | — | — | PRELIMINARY | none |
| S18 | Details of Approach Slab | — | — | — | PRELIMINARY | none |

States advance in one direction only: `PRELIMINARY` → `CHECKED` → `SIGNED`. A sheet may not skip a state, and may not be stamped while any of its source rows in [`./TRACEABILITY-MATRIX.md`](./TRACEABILITY-MATRIX.md) is unfilled.

Sections 14 and 18 have no approved detail in the archive ([`../annexures.py`](../annexures.py)). S14 and S18 issue **reference-only** and do not advance to `SIGNED` in the signed set.

Sheet ownership follows [`./REGISTER.md`](./REGISTER.md) once W1 assigns it; the drawing sections map to content-plan rows in [`./REPORT-CONTENT-PLAN.md`](./REPORT-CONTENT-PLAN.md).
