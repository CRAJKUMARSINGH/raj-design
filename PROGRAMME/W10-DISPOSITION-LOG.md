# W10 disposition log

Week 10 disposes of every finding raised in the W9 review (`./W9-REVIEW-PACK.md`).
The log is the single place a finding is argued down with a reason; it is never
downgraded silently.

Columns: `Finding ID | Source gate | Finding | Blocking? | Disposition | Basis |
Re-opens | Owner | Date`.

Every finding is entered, including trivial ones and "not checked" ones. "Not
checked" is itself a finding, and a trivial finding that surfaces twice stops being
trivial. A finding is recorded as blocking when the reviewer is unsure; it is argued
down here with a reason, not on the Friday and not by size.

| Finding ID | Source gate | Finding | Blocking? | Disposition | Basis | Re-opens | Owner | Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | *Note (W10 rule): a gate closes on evidence, never because a finding is small.* | — | — | — | — | — | — |
| — | — | *Note (W10 rule): a change that touches the basis of a confirmed item re-opens that item.* | — | — | — | — | — | — |

## How the log is used

- **A gate closes on evidence, never because a finding is small.** Downgrading a
  blocking finding on the Friday is the commonest way this kind of review degrades.
  The `Basis` cell states the evidence; the `Disposition` cell does not stand alone.
- **A change that touches the basis of an already-confirmed item re-opens that
  item.** The re-opened item is named in the `Re-opens` cell so that re-review does
  not creep into "just the thing we changed".
- **Code findings become corrective work.** Each code finding is assigned an `Owner`
  and a re-review date; its `Source gate` stays open until the re-review closes it.
- **Nothing is cleared here.** All seven gates and all eight conflicts
  (CONF-01…08) remain open in this log; only a reviewer's disposition in
  `reviews.json` (`../review_signoff.py`) can close a conflict, and the software
  cannot.

## Cross-references

- `./W9-REVIEW-PACK.md` — the findings this log disposes of.
- `./ACCEPTANCE-LOG.md` — the gate-level record the dispositions roll up into.
- `./HANDOVER.md` — the blocking-by-default rule the reviewer works to.
