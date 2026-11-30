# E06 recovery record — demonstration

> **DEMO — SYNTHETIC.** Illustrative only. The cells and donors below are synthetic and exist to show a FAILURE mode, not to record a result. They close no gate and resolve no conflict.

## 1. Purpose

This demo shows one of three formulas evaluating, with the second-hand donor **withheld even though it binds and moves** — the tempting wrong answer. Recovery by similitude always yields *something*; withholding is the control.

## 2. Three-row recovery table

| # | Target cell | Donor | Chain depth | State | Note |
|---|---|---|---|---|---|
| 1 | SYNTHETIC `SOM!C40` | SYNTHETIC first-hand `HYDRAULICS!C35` | 1 | **EVALUATES** | Binds and moves under perturbation. |
| 2 | SYNTHETIC `SOM!C41` | SYNTHETIC second-hand donor (donor is itself a recovery) | 2 | **WITHHELD — W-05** | Donor binds and moves, but it is a recovered formula. |
| 3 | SYNTHETIC `SOM!C42` | none identified | — | **WITHHELD — no equivalence** | No equivalent calculation found in the donor workbook. |

## 3. Why row 2 is withheld

A formula recovered from a recovered formula carries both sets of assumptions. Even though the donor binds and moves under a perturbation test, the chain compounds: the reconstructed formula is only as sound as the recovery beneath it. Withhold code **W-05** applies, and the record shows the chain rather than hiding it.

## 4. Perturbation test

A recovered formula is perturbed on a mapped input to confirm the target binds and its downstream cells move. "Binds and moves" is necessary but not sufficient: row 2 passes that test and is still withheld, because the test proves the wiring, not the provenance.

## 5. Standing

The evaluated row is a reconstruction, not an original. The withheld rows are findings, not gaps to be filled by a confident guess. This demo closes no gate; the results stay in the register pending independent review. All seven gates remain OPEN.
