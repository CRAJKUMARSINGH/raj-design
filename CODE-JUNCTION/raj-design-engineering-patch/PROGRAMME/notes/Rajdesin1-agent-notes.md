The earlier agent's patch fixed the site's appearance. That was semi-relevant because the repo's actual deficit isn't visual — it's 0/7 gates and six open items that no amount of prompt engineering touches. So this patch is aimed at the register.

The zip is built above. Fifteen markdown files, all under `PROGRAMME/`, all additive, no test impact.

**The week spine, and why it's ordered that way**

- **W1 freeze + reviewer appointed.** The reviewer is engaged in week 1 because their first task is a code decision in week 2, not a signature in week 9. Every register row gets an owner before anything starts.
- **W2 code profile (CONF-08, item 21).** One dated edition per clause. Legacy stays on IRC:21-1987/6-1966/78-1983; the contemporary set runs as a parallel column, never a silent replacement. Everything downstream argues on this.
- **W3 geotech, W4 datum, W5 annexure capture.** The two hardest documents land in the Christmas and New Year weeks deliberately — they're assembly work, not review work.
- **W6 plus\* recovery.** The only week where software is genuinely the blocker, and the row most likely to produce a confident wrong answer, because similitude always yields *something*. Withholding is the control.
- **W7 drawings, W8 quantities.** Sheets go to PRELIMINARY and stay unstamped. The BBS read-back is scheduled knowing it may reopen D-02 — the 2 kg reconciliation was fitted to a total, which proves arithmetic, not counts.
- **W9 review on frozen RC1, W10 disposition.** Code findings become corrective work with re-review, and their gate stays open.

**Three things the programme refuses to do**

1. Move a gate definition to fit the calendar. A slipped item moves its gate.
2. Let a sheet reach SIGNED before W9.
3. Publish a number without its cell, function, test, page and sheet filled in the matrix.

`REPORT-CONTENT-PLAN.md` uses your real 18-section index and marks nine sections withheld, naming the one artefact each needs. Section 14 and 18 have no approved detail in the archive at all — they get issued reference-only, and they stay that way in the signed set.

The end state allows two outcomes: 7/7 closed and construction-ready, or a reviewed preliminary release with the carry list published. The one failure mode is a gate marked closed on a criterion it didn't meet.

Want me to fill `G7.md` with the actual RC1 candidate record from `main` HEAD, or draft the W2 applicability memo as a working template the reviewer edits rather than writes from scratch?

Done. Two files, and one of them found something.

**G7 — the candidate record is filled, but only partly**

`main` HEAD is `ec708a8`, "Publish zero-skew cantilever bridge trial example", committed today. Four fields are digests that don't exist until something produces them, so rather than invent values they carry the exact command: `package_review.py`, then `Get-FileHash`. Until those run, RC1 is a commit reference, not a frozen candidate, and W1's exit criteria aren't met.

Two things fell out of reading HEAD:

- **`ec708a8` adds a zero-skew trial.** Sheet S17 carries the same question — Berruch is 30° skew, the published trial is square. That's a scope decision, and inheriting it silently from HEAD means the set is square by accident rather than by choice.
- **Five commits landed today after `7e99696`**, the last full verification commit. The green suite belongs to `7e99696` until it's re-run here. Also worth noting: `PROJECT OBJECTIVE.MD` records 162 tests in its verification table and 164 in the 30 Nov rerun — the difference is two added tests, not a regression, but only a run on `ec708a8` counts and the numbers need reconciling in that file.

There's a third: `netlify.toml` publishes `main`. Freezing on `main` moves the public download page with the candidate. If that's unwanted, tag the freeze and repoint the branch.

**E02 — the memo template**

Eight clause rows, each with the applicability question already posed. Two do the real work:

- **C-01** — if IRC:112-2020 governs, the WSM checks in sections 5, 6 and 8 die. That's a method change, not a citation change, and it gets its own re-run rather than a swapped string. Same for C-08.
- **C-02** — the 788.27 kN reaction is an IRC:6-1966 product. It does not survive IRC:6-2017.

Section 0 asks for the tender date, because code editions attach to the tender, not to today, and one date settles most rows on its own. If the owner can't give it, the default is the legacy set with the date stated as unknown.

The vocabulary forces a choice instead of a shrug: `LEGACY-GOVERNS`, `CONTEMP-GOVERNS`, `PARALLEL-PUBLISH`, `EDITION-UNCONFIRMED`. An empty row is valid and prints as unconfirmed — which is the point of the template being usable before the reviewer has the code text.

Next useful step would be the same treatment for W3: an E01 geotechnical annexure checklist, since that row is the one most likely to come back empty and the one that blocks gate 1 outright.

Four instruments, one zip. Each is a template with empty rows — none of them asserts a result.

**E01 — provenance comes before any value**

The first block asks for the report's *internal* title, because the repo already knows how this goes wrong: the Jakham footing file was being used to resolve an Ayad link, and its internal title is Jakham. Filenames lie. If the internal title names another bridge, the report becomes corroboration and stops being an annexure.

The partial-evidence ladder is the useful part. Boreholes with no SBC derivation is not a pass — an SPT correlation is only a derivation when the report shows the correlation and its factors. Items 1–4 close the annexure; items 5–9 close gate 4. A report with only 1–4 closes section 10 and leaves the gate open, and the split gets recorded rather than rounded up.

**E13 — the width record**

CONF-06 chose 3.80 m. A choice is not a confirmation, and the three records are not equal: 3.60 is the reproduction target, 3.80 is an unsigned drawing, 4.20 is from a file that can't yet prove it belongs to this pier.

One thing worth surfacing early: shear is below Tc at all three widths — 0.023 and 0.010 against 0.23. The verdict doesn't turn on the choice. That belongs on the page, not discovered by the reviewer in week 9.

**E04 — datum, decided explicitly**

`DATUM ESTABLISHED` or `RELATIVE`, with the six rows that always get skipped. Mixed datums produce a wetted area that looks right and isn't, which is worse than a withheld one. The 0.05 m common-chainage disagreement flag catches it.

**EV-05 — reject on the first lost figure**

Six figure classes counted per page, and a page never passes with a "minor" loss, because the reviewer has no way to know which dimension was minor. The fix table maps each common loss to a rescan setting rather than a redraw.

Next in the spine is W6 recovery record, W7 sheet preflight, W8 BBS read-back — the last one is the highest risk, since it's the row that can reopen D-02. Say go and I'll write all three in one pass.

Reading `DESIGN-DECISIONS.md` turned up two things that change earlier files.

**Q3 — a 3.78 m founding-level gap.** The record says founding on rock at 88.19 m RL; the replay gives 91.97 m at `STABILITY CHECK FOR PIER!E20`. The decision text already flags it for reconciliation against the investigation and datum. That makes it a datum problem, not a footing dimension, so it lands in E04 before W4 can close — a founding level on one datum and a bed profile on another gives a foundation depth that is plausible and wrong, exactly the mixed-datum failure one step further down.

**Q9 — E13 had the wrong shear pair.** It quoted the cap (0.023) and abutment (0.010) figures. The check the width actually changes is the pier footing: 0.0504 at 3.60 m rising to 0.0561 at 3.80 m, both under Tc 0.23. The addendum carries the corrected line rather than editing the template silently.

**The three instruments**

- **E06** — one row per formula, the five binding steps, a perturbation test, and six withhold codes. `W-05` is the one to watch: second-hand recovery compounds, and a formula recovered from a recovered formula carries both sets of assumptions. The record has to show the chain.
- **E30** — four count classes checked on the sheet, by hand. Span count is the one that fails, always at the abutment end. The founding-level row now reads 88.19 with the 91.97 replay noted.
- **E16** — marks J–T and J1–R1 read back against the source. The workbook wins, and the 2 kg residual gets re-derived rather than defended: a 2 kg residual over a wrong count is a coincidence, not a close.

Also worth knowing: Q27 puts the BEDACH totals at 1,264.83 and 1,158.30 lakhs, with 987.60 lakh flagged stale in the report text. That stale figure will reappear in any priced summary unless it is carried forward as an annotation.

W9 review pack and W10 disposition log are the last two, and then the programme is complete as documents. Say go.

Spine closed. The `REVIEW-GATE.md` count is the last thing worth knowing: it calls the list a 20-item checklist and lists 19. Item 20 is reconstructable from its own preamble — "signed and stamped the final design drawings and calculations" — so the pack uses that and flags it rather than quietly renumbering to 19. A reviewer handed a miscounted checklist starts by distrusting it, so correct the file first.

**The two rules that carry W9 and W10**

W9: `CONFIRM-WITH-NOTE` is not a pass. It carries a finding. No blank rows — "not checked" is itself a finding, and a trivial finding that surfaces twice stops being trivial.

W10: a gate closes on evidence, never on a finding being small. Downgrading a blocking finding on the Friday is the single most common way this kind of review degrades. And a change that touches the basis of an already-confirmed item re-opens that item — otherwise re-review scope creeps into "just the thing we changed".

**Where the deliverable stands**

Five zips, twenty-five files. All ten weeks have an instrument: candidate record, code memo, geotech, width, datum, figure diff, recovery, preflight, read-back, review, disposition. Plus the register, report plan, traceability matrix, sheet register, risk register, acceptance log, seven gate sheets, and two addenda.

Nothing more can be written in advance now. What's left is fieldwork — a name, boreholes, a benchmark, scans, counts, signatures.

**First hour of W1, in order**

1. `git status --porcelain` clean, `git rev-parse HEAD` = `ec708a8`.
2. Run the suite on that commit and record the real numbers.
3. `package_review.py`, then the three `Get-FileHash` calls, fill F1–F4.
4. Send the reviewer letter.

Until step 3 lands, RC1 is a commit reference and W1 has not exited — whatever else the week produces.

Master bundle built. Five preloads merged into one, superseded apply notes dropped, and the two corrections baked in where they belong — E04 now carries the founding-level row in §4, E13 carries the 0.0504/0.0561 pair. The addendum stays so the change is visible rather than silent.

**One more discrepancy, found in the traceability pass**

`annexures.py` describes `STABILITY CHECK FOR PIER!E5` as 7.60 m effective span. `DESIGN-DECISIONS.md` Q1 records the same cell as 8.00 m right effective span. Same cell, two values, and the difference is a 0.40 m shift in every span-dependent check.

The matrix now carries 8.00 m from Q1 with CONF-01 attached. It should go in the E06/E13 family as its own row — E5 is the effective span, E6 the 8.80 m c/c, and the two have been conflated at least once already.

**The patch**

`patches/REVIEW-GATE-20-items.patch` adds the missing bullet and the count line. Line numbers in the hunk are approximate because the file was read, not cloned — `git apply --check` first, `patch -p1 -F3` as fallback, and the manual three-line edit in `REVIEW-GATE-CORRECTION.md` if both refuse. The correction is worth doing before anything else, because E35 already works to twenty items and an uncorrected gate document leaves the pack and the document arguing.

**State of the deliverable**

Thirty-two files across five earlier zips, now twenty-eight in one. Every week has an instrument. The register, the report plan, the matrix, the sheet register, the risk register, the acceptance log and the seven gate sheets are all in place.

What is left cannot be written in advance: a reviewer's name, borehole logs, a benchmark, 400 dpi scans, read-back counts, four digests, and signatures. The programme is complete as documents; the rest is fieldwork starting with `git status --porcelain`.

The arithmetic reframes it. 8.80 − 7.60 = 1.20 m, and Q15's SIRVAL pair is 10.00 / 11.20 — also 1.20. So 7.60 is what a 1.20 m bearing gives you, and 8.00 implies 0.80 m. The source note isn't a rival span reading, it's the SIRVAL bearing assumption carried across. That makes it a bearing-width question, and it settles itself the moment a bearing seat is dimensioned.

It's not a small difference: deck moment goes with the square, so 8.00 against 7.60 is +10.8% into every span-dependent moment, then straight into pier stability and footing pressure.

**Ordering consequence** — E18 runs before E13 in W3. If the effective span is wrong, the footing pressure and shear strip are computed against the wrong lever arm, and you'd be asking the width question of a number that has already moved.

The decisive test is #3: read `E5`. If it's a typed figure it's an assumption; if it's a formula it names its own basis and answers the question itself. That's the first thing worth doing in W3, ahead of the boreholes.

**The handover page** is written for the reviewer, not about them. The "not asked to do" list does the work: don't fix code, don't redraw, don't re-derive quantities, don't accept output because tests pass — the tests prove reproduction, not design. And the closing rule: if unsure whether a finding is blocking, record it as blocking and let week 10 argue it down with a reason.

Ten weeks, all instrumented. The next thing after this is genuinely fieldwork — but if you want one more, the useful pair is a drafted reviewer appointment letter and a printed W1 day-sheet, so the first morning has a sequence on paper instead of in a chat log.

Built. Twelve files, and the demo set is deliberately imperfect — that's the design point.

**Why the demos carry failures**

E13 shows 3/5 passes: the detail is unsigned and the Ayad 4.20 m is unexplained, so the width is confirmed *with a named weakness*, which is what EV-13 actually asks for. E06 shows one of three evaluating, with the second-hand donor withheld even though it binds and moves — the tempting wrong answer. EV-05 rejects a page and shows the rescan. The read-back CSV leaves `P` eight bars light and a −47 kg residual, so the totals don't close.

A demo where every row matches teaches the pass state and nothing else.

**The letter**

Placeholders in brackets for name, registration, fee, dates, and the sender's authority. It goes out with the handover page and *not* with the review pack — the pack arrives on day 1 so scope lands before work. It names an alternate in the same letter, because a withdrawal in week 8 costs the whole of week 9. The line that sets the tone is "nothing is expected to pass."

**The day sheet**

Hour by hour with the actual commands, and a branch at 10:40 and 14:00 for when packaging fails or the reviewer declines. Both branches say keep going rather than stop the day.

One caveat: the intake JSON is a sketch. Confirm the keys against `intake.py` before loading it — the demo schema is illustrative, not the real one.

**State**

Thirty-two programme files across seven zips, one master bundle, and now the execution layer: letter, day sheet, demo data. Ten weeks instrumented end to end.

What's left is a person, a borehole rig, a benchmark and a signature. Nothing further can be pre-written without inventing site fact — which is exactly what the `DEMO — SYNTHETIC` line exists to keep honest.
