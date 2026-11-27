# Engineering Review Gate

## Status: OPEN — Not cleared for construction use

This document records what a qualified engineering review must cover before this software output is used for construction procurement, tender, or execution.

---

## What "qualified engineering review" means

A qualified review in this context means independent check by a Chartered/Registered Engineer holding a valid IRC or equivalent licence for bridge design in India, who:

1. Has read and verified the full text of all cited codes (IRC:6, IRC:21, IRC:78, IRC:112, IS 1893, IRC:SP:114) in the specific editions applicable to this project.
2. Has independently verified all numerical values in the source workbooks against the original field survey and investigation reports.
3. Has confirmed that the structural design methodology, load cases, material grades and safety factors are appropriate for the site, traffic class and return period.
4. Has reviewed and accepted the resolution of each of the eight open engineering conflicts listed below.
5. Has signed and stamped the final design drawings and calculations in accordance with applicable professional practice rules.

Software output from RAJ-DESIGN is a computational aid, not a certified design document.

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

---

## Software disclaimer

> RAJ-DESIGN output is generated from workbook reproductions and preliminary engineering functions. All results carry the label "ENGINEERING REVIEW REQUIRED | NOT FOR CONSTRUCTION". The software does not perform independent structural analysis, does not verify geotechnical parameters, and does not substitute for qualified engineering judgement. Never use this output for construction, procurement or tender without a qualified engineer's independent review and stamp.

---

## Reviewing engineer's checklist

The reviewing engineer should confirm and sign off each item before clearing this design for construction use:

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

---

*This document was generated by RAJ-DESIGN. It records open items only — it is not a release certificate.*
