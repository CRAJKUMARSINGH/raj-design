# Reviewer appointment letter

Fill-in template. Replace every bracketed field, including the sender's own. Do not
send with any placeholder left in place. Second person is used throughout, as the
letter is addressed to the reviewer.

---

[date]

Dear [reviewer name],

**Appointment — independent engineering review of the frozen release candidate**

On behalf of [sender authority], you are appointed to carry out the independent
review of the RAJ-DESIGN release candidate [candidate / RC1].

1. **Appointment.** [reviewer name], [registration no.], is appointed as the
   reviewing engineer for the independent review of the frozen release candidate.
2. **Scope.** The review covers the seven acceptance gates and the eight open
   conflicts (CONF-01…08). The review pack arrives on day 1, so scope lands before
   work begins.
3. **Fee.** The fee for the appointment is [fee].
4. **Dates.** The review runs from [start] to [end].
5. **Alternate.** Should you be unable to complete the review, [alternate name],
   [alternate registration no.], is named as alternate and will take over, so that a
   withdrawal near the end does not cost the final week.
6. **Expectation.** Nothing is expected to pass. The programme is issued
   preliminary and unstamped; a review that finds nothing is itself a finding.

Dispositions are recorded in `reviews.json` (see the handover page). The software
cannot close a conflict; only your recorded disposition can.

Yours faithfully,

[sender authority]
[sender authority title]
[date]

**Enclosures**

- Handover page (`./HANDOVER.md`).
- Review pack (delivered on day 1, not with this letter).

---

Placeholders to fill: [reviewer name], [registration no.], [fee], [start], [end],
[alternate name], [alternate registration no.], [candidate / RC1],
[sender authority], [sender authority title], [date].
