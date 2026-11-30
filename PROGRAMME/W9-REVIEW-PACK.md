# W9 review pack — contents and rules

Week 9 reviews the frozen release candidate RC1. The pack is the evidence set the
reviewer works from, issued on day 1 so scope lands before work begins. It asserts
that nothing has passed.

## What the pack contains

- **Fingerprint digest (F1–F4)** — the four digests from `./gates/G7.md`. Until these
  exist, RC1 is a commit reference, not a frozen candidate.
- **Source-to-output page map** — every printed page traced to its source cells or
  external attachment.
- **Conflict register** — CONF-01…08, all open, each with the decision recorded for
  review and no closure asserted.
- **Seven gate sheets** — `./gates/G1.md` … `./gates/G7.md`, each open.
- **Annexure register** — one row per annexure with its provenance.
- **Instruments** — one per week: `./instruments/E01-geotech.md`,
  `./instruments/E02-code-memo.md`, `./instruments/E04-datum.md`,
  `./instruments/E06-formula-recovery.md`, `./instruments/E13-width.md`,
  `./instruments/E16-bbs-readback.md`, `./instruments/E30-count-classes.md`,
  `./instruments/EV-05-figure-diff.md`. Each is a template with empty rows; none
  asserts a result.

## What the pack must not contain

- **The reviewer letter.** It goes out **with the handover page** (`./HANDOVER.md`)
  and **not** with the pack. The pack arrives on day 1; the letter is issued with the
  appointment.
- **Demo or synthetic data presented as real.** A synthetic row carries a
  `DEMO — SYNTHETIC` line, or it does not travel.

## Rules that carry W9

1. `CONFIRM-WITH-NOTE` is not a pass. It carries a finding.
2. No blank rows. "Not checked" is itself a finding, and a trivial finding that
   surfaces twice stops being trivial.

## Before the pack is issued

Confirm the reviewing engineer's checklist in `../REVIEW-GATE.md` reads twenty items
and that the stated count agrees with the list. A reviewer handed a checklist whose
count and contents disagree starts by distrusting the pack.

## Pack contents table

| Item | In pack? | Note |
| --- | --- | --- |
| Source-to-output page map | Yes | Maps each printed page to its source cell |
| Conflict register | Yes | CONF-01…08, all open |
| Seven gate sheets | Yes | `./gates/G1.md` … `./gates/G7.md`, all open |
| Annexure register | Yes | One row per annexure, with provenance |
| Reviewer letter | No | Goes with the handover page (`./HANDOVER.md`) |
| Demo/synthetic data | No | Excluded unless labelled `DEMO — SYNTHETIC` |

## Cross-references

- `./ACCEPTANCE-LOG.md` — the record the reviewer's findings flow into.
- `./W10-DISPOSITION-LOG.md` — where week 10 dispositions are logged.
- `./HANDOVER.md`, `./REVIEWER-LETTER.md` — issued separately from the pack.
