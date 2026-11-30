# E06 — Formula recovery record

Purpose: record every formula recovered into the target workbook, with its perturbation test and its withhold decision.
Owning week: W6.

**Status: template — no result asserted**

## Binding steps

One row per formula. Each recovery is bound in five steps:

1. Identify the donor calculation.
2. Rebind each operand, sheet reference and named range to the target workbook's own variable.
3. Preserve the target's units and load-case basis.
4. Link the repaired sheet heading to its own project title cell.
5. Record the perturbation test.

Rule: withhold the reconstruction when a required local dependency or equivalence cannot be established. Withholding is the control, because similitude always yields something.

## Records

| Formula | Target cell | Donor workbook | Donor cell | Local dependency mapping | Binding steps done | Perturbation result | Withhold code |
| --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — |
| — | — | — | — | — | — | — | — |
| — | — | — | — | — | — | — | — |
| — | — | — | — | — | — | — | — |
| — | — | — | — | — | — | — | — |

## Withhold codes

| Code | Meaning |
| --- | --- |
| W-01 | No equivalent donor calculation identified. |
| W-02 | A donor operand has no corresponding variable in the target workbook. |
| W-03 | A sheet reference or named range cannot be rebound to the target. |
| W-04 | Target units or load-case basis cannot be preserved. |
| W-05 | Second-hand recovery — the donor is itself a recovered formula, so both sets of assumptions compound; the record must show the chain. |
| W-06 | Perturbation test produces no response in the bound formula or its downstream sheets. |

W-05 is the one to watch: a formula recovered from a recovered formula carries both sets of assumptions, and the record must show the chain.

## Cross-references

`./E18-effective-span.md` — span formula basis.
`../DESIGN-DECISIONS.md` — source cell provenance.
`../gates/G2.md` — computational fidelity.
`../../conflicts.py` — provisional external-link repairs.
