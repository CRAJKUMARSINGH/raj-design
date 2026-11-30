# Programme register

Source: the 39-item progress table in [`../PROJECT OBJECTIVE.MD`](../PROJECT OBJECTIVE.MD) (29 November 2026). Base commit `main` @ `ec708a8`; last full-verification commit `7e99696`.

All seven release gates are open (0/7). Items with evidence: 33/39 (84.6%). Implementation footprint: 37/39 (94.9%). The register counts the original 35 items plus four Chitorgarh extensions, once each.

**Ownership.** Every row requires a named owner before W1 exits; ownership is assigned in W1. Until then, `Owner` is `—`. No work starts on an unowned row.

`Left open by` records the blocking evidence named in the source table; a completed item carries `—`. A blank cell is a gap, not a pass. Gate definitions are fixed — a slipped item moves its gate, not the definition ([`../REVIEW-GATE.md`](../REVIEW-GATE.md)).

| # | Item | Gate | Owner | Left open by |
|---|------|:----:|:-----:|--------------|
| 1 | Source hash verification | 1 | — | — |
| 2 | Asset-preserving XLSX replay | 1 | — | — |
| 3 | Indexed worksheet reports | 1 | — | — |
| 4 | Print parity check | 1 | — | — |
| 5 | Verified annexures | 1 | — | Geotechnical report and signed drawings |
| 6 | Formula inventory | 2 | — | — |
| 7 | Workbook comparison audits | 2 | — | — |
| 8 | Computational replay + recovery | 2 | — | — |
| 9 | Engineering conflict documentation | 2 | — | — |
| 10 | Formula-to-function migration | 2 | — | — |
| 11 | JSON and SQLite storage | 3 | — | — |
| 12 | SOM override propagation | 3 | — | — |
| 13 | BridgeProject model | 3 | — | — |
| 14 | Sensitivity matrix | 3 | — | — |
| 15 | Hydraulic checks M02–M04 | 4 | — | — |
| 16 | Foundation and cap arithmetic M10–M11 | 4 | — | — |
| 17 | IRC load combinations M06–M07 | 4 | — | — |
| 18 | Skew effects M05 | 4 | — | — |
| 19 | Seismic Zone II check M08 | 4 | — | — |
| 20 | Reinforcement + anchorage M09+M15 | 4 | — | — |
| 21 | Contemporary IRC profile | 4 | — | Owner applicability decision |
| 22 | Mode A trial verification | 5 | — | — |
| 23 | Mode B proposals | 5 | — | — |
| 24 | Mode C optimisation | 5 | — | — |
| 25 | Review PDFs + XLSX/JSON/DXF/SVG | 6 | — | — |
| 26 | Estimates (SIRVAL, BEDACH, Chitorgarh) | 6 | — | — |
| 27 | Measured BOQ + BBS export | 6 | — | — |
| 28 | Design-linked quantities M16 | 6 | — | — |
| 29 | Bar schedule generator M16 | 6 | — | — |
| 30 | Complete signed drawing set M17 | 6 | — | CAD detail drawings; engineer's review |
| 31 | Pinned offline Windows install | 7 | — | — |
| 32 | Automated review workflow | 7 | — | — |
| 33 | Complete test matrix | 7 | — | — |
| 34 | End-to-end validated design cases | 7 | — | — |
| 35 | Independent qualified review | 7 | — | Qualified reviewer signature |
| 36 | Abutment type catalogue (Chitorgarh) | 6 | — | — |
| 37 | Estimate framework (Chitorgarh/BSR) | 6 | — | — |
| 38 | `plus*` formula recovery (Chitorgarh) | 4 | — | `plus*` similitude recovery (withholding is the control) |
| 39 | Latest estimate intake (INITIAL BASE EXCEL SHARED) | 6 | — | Latest estimate source folder (not supplied) |

Open items (6): verified annexures, contemporary IRC profile, signed drawings, qualified review, `plus*` formula recovery, latest estimate intake. Each maps to an unowned row above until W1 assigns it.

Section deliverables that depend on these rows: [`./REPORT-CONTENT-PLAN.md`](./REPORT-CONTENT-PLAN.md), [`./TRACEABILITY-MATRIX.md`](./TRACEABILITY-MATRIX.md), [`./SHEET-REGISTER.md`](./SHEET-REGISTER.md).
