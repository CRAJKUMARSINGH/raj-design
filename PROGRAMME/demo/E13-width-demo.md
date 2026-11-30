# E13 width record — demonstration

> **DEMO — SYNTHETIC.** Illustrative only. The values below are synthetic and exist to show a FAILURE mode, not to record a result. They close no gate, resolve no conflict and must not be copied into the record.

## 1. Purpose

This demo shows the E13 record confirming a width **with a named weakness**, which is what EV-13 asks for. Three of five rows pass. A demo where every row matches would teach the pass state and nothing else.

## 2. Five-row check table

| # | Check | Value | Source | Result |
|---|---|---|---|---|
| 1 | Reproduction target width | 3.60 m | SYNTHETIC `FOOTING DESIGN!E56` | PASS |
| 2 | Pier footing plan width | 3.80 m | SYNTHETIC `STABILITY CHECK FOR PIER!G52` | PASS |
| 3 | Pier footing shear vs capacity | 0.0504 / 0.0561 < 0.23 N/mm² | SYNTHETIC shear pair | PASS |
| 4 | Archived pier section detail signature | blank | SYNTHETIC drawing set | **FAIL — detail unsigned** |
| 5 | Ayad 4.20 m provenance | 4.20 m | SYNTHETIC `design of Pier Footing ayad bridge.xls` | **FAIL — unexplained** |

## 3. Reading of the table

- Rows 1–3 pass: the repro target, the plan width and the shear check agree.
- Row 4 fails because the detail that carries the width is unsigned.
- Row 5 fails because the Ayad 4.20 m cannot be shown to belong to this pier.

## 4. Outcome

The width is confirmed **with a named weakness**. The weakness is recorded against the row, not averaged away. `CONFIRM-WITH-NOTE` carries the finding forward; it is not a pass.

## 5. Standing

This demo does not close CONF-05 or CONF-06, does not close any gate, and does not substitute for the reviewer's independent disposition. All seven gates remain OPEN.
