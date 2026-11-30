# W1 day sheet — first morning

Freeze week. The sequence below is the whole start of the release gate: the
candidate is pinned, the suite is re-run on the pin, the four digests are filled,
and the reviewer letter goes out. Base commit `main` @ `ec708a8`; last
full-verification commit `7e99696`.

Until the digests land, RC1 is a commit reference, not a frozen candidate, and W1
has not exited — whatever else the week produces. Every branch keeps the day
moving. A failure is recorded as a gate finding, not a reason to stop.

| Time | Action | Command | Expected result | If not |
| --- | --- | --- | --- | --- |
| 09:00 | Confirm the checkout is clean | `git status --porcelain` | Empty output — clean tree | Non-empty: clean the tree first. Do not freeze on a dirty checkout; record the modified/untracked paths |
| 09:30 | Confirm the commit is the candidate | `git rev-parse HEAD` | `ec708a8` (full hash) | Different hash: do not proceed as RC1. Record the divergence and reset the reference |
| 10:00 | Re-run the suite **on this commit** | `.venv\Scripts\python.exe -m unittest discover` | Suite completes; record the real pass/fail counts | Failures: enter each as a W1 finding against gate 7. Reconcile 162 (29 Nov table) vs 164 (30 Nov rerun) — two added tests, not a regression. Continue |
| 10:40 | **Branch — package the candidate** | `python package_review.py` | Prints `output\RAJ-DESIGN-Windows-Review.zip`; integrity and SHA checks pass | Packaging fails (wheelhouse empty, `SystemExit`, integrity assert): record against gate 7 and keep going. Fly the rest of the morning, return to packaging after the letter |
| 12:00 | Fill the four digests F1–F4 | ZIP hash from 10:40, then three `Get-FileHash` calls | F1–F4 recorded in `./gates/G7.md` | ZIP missing: F1 blank and G7 stays open. State that RC1 remains a commit reference |
| 14:00 | **Branch — issue the letter** (step 4, only after step 3) | See `./REVIEWER-LETTER.md` | Letter issued to [reviewer name], handover page `./HANDOVER.md` enclosed | Reviewer declines or is silent: name the alternate in the same letter and proceed. A withdrawal in week 8 costs the whole of week 9, so the alternate is named now |
| 16:00 | Close the first day | `python review_signoff.py` | `0/8` closed, `construction_ready` false | Anything reports closed: investigate. The software must not close a conflict; record it as a finding |

## Rules for the day

- The letter goes out **with** the handover page and **not** with the review pack. The pack arrives on day 1 so scope lands before work.
- Nothing on this day asserts that a gate has closed. All seven gates stay open (`./gates/G1.md` … `./gates/G7.md`).
- A blank cell is not a pass. "Not checked" is recorded.
- The times are a sequence, not a clock to fail against. If the morning slips, the branches say keep going.

## Cross-references

- `./gates/G7.md` — the candidate record that F1–F4 fill.
- `./W9-REVIEW-PACK.md` — what the pack holds and what it must not.
- `./REVIEWER-LETTER.md`, `./HANDOVER.md` — the step-4 letter and its enclosure.
