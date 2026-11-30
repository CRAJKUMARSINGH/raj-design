# Risk register

Seeded from the programme notes. `Likelihood`, `Impact` and `Owner` are `—`; likelihood and impact are scored, and ownership assigned, in W1. `Response` is the stated control.

| ID | Risk | Where it bites | Likelihood | Impact | Owner | Response |
|----|------|----------------|:----------:|:------:|:-----:|----------|
| R-01 | Similitude recovery always yields *something*, so a plausible wrong formula can look complete | W6 `plus*` formula recovery | — | — | — | Withhold the reconstruction when a local dependency or equivalence cannot be established; withholding is the control. |
| R-02 | A formula recovered from a recovered formula hides its provenance chain | W6 (second-hand recovery) | — | — | — | Record donor workbook, donor cell and local binding for every recovery; withhold chained recoveries (`W-05`). |
| R-03 | BBS read-back reopens D-02 | W8 quantities read-back | — | — | — | Treat the 2 kg residual as unproven: it was fitted to a total and proves arithmetic, not counts; re-derive rather than defend. |
| R-04 | Stale 987.60 lakh figure reappears in a priced summary | Any estimate summary | — | — | — | Carry it forward only as an annotation; general abstract totals 1,264.83 and 1,158.30 lakh govern (CONF-07). |
| R-05 | A gate closed on a criterion it did not meet | W9/W10 disposition | — | — | — | A gate closes on evidence, never on a finding being small; a change to a confirmed basis reopens that item. |
| R-06 | Reviewer withdraws late | W8–W9 | — | — | — | Name an alternate in the appointment letter; a withdrawal in W8 costs the whole of W9. |
| R-07 | RC1 frozen without its digests, so W1 does not exit | W1 freeze | — | — | — | Run `package_review.py` and the three `Get-FileHash` calls; until then RC1 is a commit reference only. |
| R-08 | Effective span `E5` read as a rival value instead of a bearing assumption | W3, E13/E18 | — | — | — | 7.60 m is the SIRVAL bearing assumption carried across, not a second span; settle it from the `E5` cell (typed = assumption, formula = own basis). |
| R-09 | Mixed datum produces a plausible but wrong foundation depth | W4, founding level | — | — | — | Decide `DATUM ESTABLISHED` or `RELATIVE`, never mixed; the 0.05 m common-chainage flag catches a split datum. |
| R-10 | A sheet reaches `SIGNED` early | W7 drawings | — | — | — | No sheet advances past `PRELIMINARY` before W9 ([`./SHEET-REGISTER.md`](./SHEET-REGISTER.md)). |
| R-11 | A number published without its full matrix row | Any report or summary | — | — | — | Never publish without cell, function, test, page and sheet filled ([`./TRACEABILITY-MATRIX.md`](./TRACEABILITY-MATRIX.md)). |
| R-12 | Freezing on `main` moves the public download page with the candidate | W1 freeze | — | — | — | Tag the freeze and repoint the branch; `netlify.toml` currently publishes `main`. |
| R-13 | A code-edition switch becomes a method change, not a citation change | W2 code profile (CONF-08) | — | — | — | If IRC:112-2020 governs, the working-stress checks in sections 5, 6 and 8 do not survive; they get their own re-run, not a swapped string. |
| R-14 | A live-load reaction carried across editions | W2/M06–M07 | — | — | — | The 788.27 kN reaction is an IRC:6-1966 product and does not survive IRC:6-2017; keep the editions as parallel columns. |
| R-15 | A count read-back closes on a coincidence | W8 sheets E16/E30 | — | — | — | Span count fails at the abutment end; the workbook wins and a 2 kg residual over a wrong count is a coincidence, not a close. |

Scoring convention: `Likelihood` and `Impact` take a stated scale once W1 fixes it. A risk with no scored likelihood or impact is unassessed, not low. Gate-level acceptance depends on the disposition recorded in [`./ACCEPTANCE-LOG.md`](./ACCEPTANCE-LOG.md).
