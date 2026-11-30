# Engineering Review Gate

## Status: OPEN — Not cleared for construction use

This document records what a qualified engineering review must cover before this software output is used for construction procurement, tender, or execution.

---

## What "qualified engineering review" means

A qualified review is an independent check by a bridge engineer appointed by the project owner or responsible authority. The reviewer needs the competence and authority applicable to the project and should:

1. Has read and verified the full text of all cited codes (IRC:6, IRC:21, IRC:78, IRC:112, IS 1893, IRC:SP:114) in the specific editions applicable to this project.
2. Has independently verified all numerical values in the source workbooks against the original field survey and investigation reports.
3. Has confirmed that the structural design methodology, load cases, material grades and safety factors are appropriate for the site, traffic class and return period.
4. Has reviewed and accepted the resolution of each of the eight open engineering conflicts listed below.
5. Has signed and stamped the final design drawings and calculations in accordance with applicable professional practice rules.

Software output from RAJ-DESIGN is a computational aid, not a certified design document.

## How to process V1.0 acceptance

1. Freeze one release candidate and record its version, ZIP hash, source manifest, dependencies and test logs. Repeat the Windows installation and the offline workflow using that candidate.
2. Assemble the original project evidence for SOM, SIRVAL and the skew case. Include the source workbook and printout, survey datum, field and foundation records, applicable code editions, approved details and rate basis where needed. Record unavailable evidence against the affected gate.
3. Review each gate against the criteria below. Record each finding with the specific calculation, drawing or test, the reviewer and the evidence for the decision. Assign any corrective work to an owner. A changed source file or calculation requires a fresh comparison for the affected checks.
4. Record acceptance only when the evidence for that gate meets its criteria. Release V1.0 when all seven gates close. Project-specific design approval also needs review of the actual site's inputs and package.

| Gate | What must be demonstrated | Evidence for the decision |
| --- | --- | --- |
| 1. Output fidelity | The complete workbook-derived report preserves the intended engineering content and print order, with legible tables, diagrams and applicable annexures. | Baseline and changed-input PDFs, source-to-output page map and reviewed print differences. |
| 2. Computational fidelity | The legacy calculations reconcile with independent checks, and each provisional link or source discrepancy has a documented disposition. | SOM/SIRVAL comparisons, named calculation checks, conflict decisions and validated input provenance. |
| 3. Central inputs | Project values and units propagate as intended and survive save/load. A changed input refreshes all supported dependent results. | Input mapping, archived JSON/SQLite cases and controlled tests of HFL, span, width, SBC, materials and skew. |
| 4. Engineering modules | Applicable design cases and checks are independently validated for the supported bridge and foundation types. | Reviewed load combinations, hydraulic and structural results, reinforcement, serviceability, skew and seismic evidence as applicable. |
| 5. Design modes | Trial verification, proposals and optimisation honour the verified checks, overrides and constraints. | Boundary and failure cases, governing checks and cost comparisons using a common basis. |
| 6. Deliverables | Drawings, quantities, rates and BBS trace to the reviewed design and revisions. | Reconciled XLSX, PDF, JSON, DXF and SVG exports, issue records and takeoff checks. |
| 7. Release verification | The frozen bundle installs and works offline on the supported Windows system. | Clean installation, launcher and app tests, end-to-end benchmark runs, ZIP integrity and a qualified review record. |

For each gate, record **candidate ID and hash**, **gate ID**, **reviewer and date**, **evidence references**, **findings and disposition**, and **accepted or open**. See [current gate status](STATUS.md).

---

## Eight open engineering conflicts requiring resolution before construction

| ID | Location | Description | Status |
|----|----------|-------------|--------|
| CONF-01 | SIRVAL notes vs workbook | Span dimension: 10.80 m c/c (design notes) vs 11.20 m c/c (workbook cell E6) | **Open** |
| CONF-02 | afflux calculation!C13/C14 | Scour discharge: rounded vs unrounded approach velocity branch | **Open** |
| CONF-03 | Deck Anchorage!E33 | Bar area coefficient: 0.785 vs π/4 ≈ 0.7854; effective vs gross area | **Open** |
| CONF-04 | STABILITY CHECK FOR PIER!D225/D279 | −12 kN/m² pier pressure deduction — engineering basis not documented | **Open** |
| CONF-05 | FOOTING DESIGN!D65 | Shear conclusion: fixed legacy text does not update with computed values | **Open** |
| CONF-06 | FOOTING DESIGN!D18 | Footing width: 3.6 m vs 3.8 m vs 4.2 m across source files | **Open** |
| CONF-07 | Detailed estimate workbook | Cost abstract total vs general abstract total discrepancy | **Open** |
| CONF-08 | All workbooks | IRC code edition year not confirmed for all cited clauses | **Open** |

---

## Specific workbook cells / calculations requiring independent check

### SOM workbook (Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER)

| Sheet | Cells | Issue |
|-------|-------|-------|
| HYDRAULICS | C31, C34, C35 | Manning velocity and discharge — confirm survey datum and roughness |
| afflux calculation | C13, C14, B33 | Rounded velocity branch in scour calculation (CONF-02) |
| STABILITY CHECK FOR PIER | E5, E6 | Span dimensions — confirm effective vs c/c (CONF-01) |
| STABILITY CHECK FOR PIER | D225, D279 | Buoyancy deduction − 12 kN/m² (CONF-04) |
| FOOTING DESIGN | D18, D65 | Footing width and shear conclusion (CONF-05, CONF-06) |
| Deck Anchorage | E33, M33, H35 | Bar area coefficient 0.785 (CONF-03) |
| All sheets | External links | Provisional repairs not independently validated |

### SIRVAL workbook

| Sheet | Cells | Issue |
|-------|-------|-------|
| STABILITY CHECK FOR PIER | E6 | 11.2 m vs design notes 10.8 m (CONF-01) |
| Deck Anchorage | H16, H37 | Withheld — reconstructed inputs require engineering review |

### BEDACH workbooks

| Issue | Location |
|-------|----------|
| Abutment footing bearing | CAN-ABUTMENT FOOTING DESIGN — verify load path |
| Estimate vs abstract total | Detailed estimate — CONF-07 |
| Support spacing | Review `STABILITY CHECK FOR PIER!E6` against the November GAD sectional elevation and confirm the relationship to the January abutment drawings. See the [BEDACH issue check](DESIGN-OPTIONS.md). |

---

## Software disclaimer

> RAJ-DESIGN output is generated from workbook reproductions and preliminary engineering functions. All results carry the label "ENGINEERING REVIEW REQUIRED | NOT FOR CONSTRUCTION". The software does not perform independent structural analysis, does not verify geotechnical parameters, and does not substitute for qualified engineering judgement. Never use this output for construction, procurement or tender without a qualified engineer's independent review and stamp.

---

## Reviewing engineer's checklist

The reviewing engineer should confirm and sign off each of the twenty items below before clearing this design for construction use. Item 20 restates item 5 of "What qualified engineering review means" above; it was absent from the list and is restored here rather than renumbering the list to nineteen.

- [ ] Confirmed applicable IRC/IS code editions for all cited clauses
- [ ] Independently verified HFL, discharge and roughness from field records
- [ ] Confirmed soil investigation report and SBC value
- [ ] Resolved CONF-01: span dimension (10.80 m vs 11.20 m c/c)
- [ ] Resolved CONF-02: scour discharge rounding basis
- [ ] Resolved CONF-03: bar area coefficient 0.785 vs π/4
- [ ] Resolved CONF-04: −12 kN/m² pier pressure deduction
- [ ] Resolved CONF-05: shear conclusion formula vs text
- [ ] Resolved CONF-06: footing width 3.6/3.8/4.2 m
- [ ] Resolved CONF-07: estimate total discrepancy
- [ ] Resolved CONF-08: IRC edition year for all clauses
- [ ] Independently checked all external link repairs in SOM, SIRVAL, BEDACH
- [ ] Confirmed pier reinforcement — full load case analysis, not minimum-steel estimate
- [ ] Confirmed abutment reinforcement and anchorage detail
- [ ] Confirmed deck anchorage load path and bar area
- [ ] Reviewed and signed all drawings (GAD, pier, abutment, footing, reinforcement)
- [ ] Reviewed and accepted BOQ and estimate for procurement
- [ ] Confirmed seismic zone and full IRC:SP:114-2018 analysis where required
- [ ] Confirmed skew effects analysis where skew ≠ 0°
- [ ] Signed and stamped the final design drawings and calculations (item 5 of "What qualified engineering review means")

---

*This document was generated by RAJ-DESIGN. It records open items only — it is not a release certificate.*
