# Reviewer handover page

This page is written for the reviewer. It travels with the appointment letter
(`./REVIEWER-LETTER.md`) and not with the review pack.

## What this is

RAJ-DESIGN is an offline Windows bridge-design application built from the owner's
SOM/SIRVAL/BEDACH workbooks. Its output is a computational aid, not a certified
design document. Seven acceptance gates are open and eight engineering conflicts
(CONF-01…08) are open with a decision recorded for review. The release candidate is
[candidate / RC1]. The software cannot close a conflict — only a reviewer's recorded
disposition can.

## What you are asked to do

- Review the frozen candidate against the seven gates: `./gates/G1.md` …
  `./gates/G7.md`.
- Check each conflict (CONF-01…08), record a disposition, and state the exact edition
  of each cited code you applied.
- Record evidence for every finding: the calculation, drawing or test, and the basis.
- Work from the review pack issued on day 1.

## What you are not asked to do

- Do not fix code.
- Do not redraw.
- Do not re-derive quantities.
- Do not accept output because the tests pass — the tests prove reproduction, not
  design.

## What is expected to pass

Nothing is expected to pass. The programme is issued preliminary, every sheet is
labelled PRELIMINARY and unstamped, and the pack asserts no closed gate. A clean
review that finds nothing is itself a finding.

## How findings are recorded

Every finding is entered, including trivial ones and "not checked" rows. If you are
unsure whether a finding is blocking, record it as blocking and let week 10
(`./W10-DISPOSITION-LOG.md`) argue it down with a reason — never downgrade it
silently. A gate closes on evidence, never because a finding is small.

## Where to write back

Record dispositions in `reviews.json`, consumed by `review_signoff.py` (`../REVIEW-SIGNOFF.md`).
One entry per conflict: reviewer, registration, date, candidate, and disposition
(`accepted`, `accepted_alternative` with the exact listed alternative, or
`rejected`). A review signed against a different candidate counts as stale and stays
open. Run `python review_signoff.py` to see the closed and open counts;
`construction_ready` is true only when all eight close on the current candidate.

## Cross-references

- `./W9-REVIEW-PACK.md` — the pack contents and rules.
- `./W10-DISPOSITION-LOG.md` — where dispositions are logged.
- `./W1-DAY-SHEET.md` — the freeze sequence that produces the candidate.
