# Acceptance log

One row per acceptance event, recorded per the fields set in [`../REVIEW-GATE.md`](../REVIEW-GATE.md): candidate ID and hash, gate ID, reviewer and date, evidence references, findings and disposition, accepted or open.

The log is filled during W9 (review on frozen RC1) and W10 (disposition). Until then every value is `—` and every gate is `open`. The candidate ID and hash are produced by `package_review.py` and `Get-FileHash` at W1; until the digests exist, RC1 is a commit reference, not a frozen candidate.

A finding is recorded even when it is trivial: no blank rows. "Not checked" is itself a finding, and a trivial finding that surfaces twice stops being trivial. `CONFIRM-WITH-NOTE` is not a pass — it carries a finding.

| Candidate ID | Candidate hash | Gate | Reviewer | Date | Evidence references | Findings and disposition | State |
|--------------|----------------|:----:|----------|:----:|---------------------|--------------------------|:-----:|
| — | — | 1 Output fidelity | — | — | — | — | open |
| — | — | 2 Computational fidelity | — | — | — | — | open |
| — | — | 3 Central inputs | — | — | — | — | open |
| — | — | 4 Engineering modules | — | — | — | — | open |
| — | — | 5 Design modes | — | — | — | — | open |
| — | — | 6 Deliverables | — | — | — | — | open |
| — | — | 7 Release verification | — | — | — | — | open |

A gate closes on evidence, never on a finding being small. Downgrading a blocking finding to fit the calendar is the failure mode; a change that touches the basis of an already-confirmed item reopens that item. Candidate and gate state feed the disposition published in [`./REGISTER.md`](./REGISTER.md); the eight conflicts remain recorded-for-review until a reviewer's `reviews.json` closes them ([`../conflicts.py`](../conflicts.py)).

Two end states are allowed: all 7 gates closed and construction-ready, or a reviewed preliminary release with the carry list published. The one failure mode is a gate marked closed on a criterion it did not meet. Section-level status for the accepted set is held in [`./REPORT-CONTENT-PLAN.md`](./REPORT-CONTENT-PLAN.md) and [`./SHEET-REGISTER.md`](./SHEET-REGISTER.md).
