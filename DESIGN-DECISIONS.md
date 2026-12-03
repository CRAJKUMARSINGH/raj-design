# RAJ-DESIGN — Master Engineering Decision Record

**Repository decision record date:** 27 November 2026

**Recorded selection:** Option A for all 27 questions. The merge review verified the repository record. Original approval evidence and independent dispositions are due.

**Status:** Recorded for review. The original workbook replay and alternative calculations retain their source provenance.

**Reference workbook:** `Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1(1).xlsx`  
SHA-256: `1de438cbc312c2924be015cc5264f62077ea1d3d0e695fc8acf5790700c36371`

---

## Section A — SOM Bridge Geometry and Hydraulics

### Q1 — SOM span arrangement
**Selected: A — 12 spans × 8.80 m c/c, 8.00 m right effective span**  
Source: STABILITY CHECK FOR PIER; SOM archive GAD CAD plot.pdf.

### Q2 — SOM design discharge
**Selected: A — 899.93 m³/s** (Manning formula, unrounded velocity, HYDRAULICS!C35)  
Afflux sheet uses 902.15 m³/s (rounded) for downstream calculation. Both branches retained.

### Q3 — SOM foundation condition
**Selected: A — Founding on rock at 88.19 m RL, 1.5 m embedment**  
The merged replay gives 91.97 m RL at `STABILITY CHECK FOR PIER!E20` with 1.50 m embedment at `E19`. Reconcile the recorded 88.19 m RL against the original field investigation and survey datum.

### Q4 — SOM deck level
**Selected: A — 101.60 m RL**  
Source: workbook and SOM archive CAD plot. Alternate label 104.43 m on archived GAD is a stale revision.

### Q5 — SOM safe bearing capacity
**Selected: A — 200 kN/m² (20 t/m²)**  
Source: STABILITY CHECK FOR PIER!E17.

---

## Section B — SOM Footing and Pressure

### Q6 — Pier footing plan dimensions
**Selected: A — 12.0 m longitudinal × 3.80 m transverse**  
Source: STABILITY CHECK FOR PIER!E52/G52; SOM archive pier section drawing.

### Q7 — Pier peak pressure deduction (−12 kN/m²)
**Selected: A — Footing self-weight deducted to get net subgrade contact stress**  
D279 = 149.30 − 12 = 137.30 kN/m² is the net subgrade pressure used for footing reinforcement.  
Physical basis: 12.0 × 3.8 × 1.0 × 24 × 0.5 / (12 × 3.8) ≈ 12 kN/m² (half-buoyant footing).

### Q8 — Footing pressure redistribution factor K
**Selected: A — K = 1 (no redistribution), full contact**  
Source: FOOTING DESIGN!D14. el/lf and eb/lb within middle-third → full contact.

### Q9 — Footing shear-check dimension
**Selected: A — lb = 3.80 m** (the actual SOM pier footing width)  
Engineering note: Original workbook E56 used lb = 3.60 m from an external aqueduct source.  
Corrected to 3.80 m per the pier footing plan and archived drawing.  
Shear stress changes from 0.0504 → 0.0561 N/mm²; both are well below Tc = 0.23 N/mm².  
The software compares 3.80 m against the 3.60 m replay and 4.20 m Ayad scenarios. Accepting the applicable interpolation width requires independent review.

### Q10 — Abutment footing dimensions
**Selected: A — 17.0 m × 8.05 m**  
Source: STABILITY CHECK ABUTMENT; archived abutment section drawing (8,050 mm confirmed).

---

## Section C — SOM Deck Anchorage

### Q11 — Anchorage bar arrangement
**Selected: A — 32 mm bars at 1,500 mm c/c, 18 bars per slab**  
Source: Deck Anchorage!C31=32, C34=18; SOM archive slab anchorage detail PDF.

### Q12 — Anchorage bar capacity formula
**Selected: A — Coefficient 0.785 as written; 38.19 kN/bar retained**  
Workbook: `(0.785 × 32² / 4) × 190 / 1000 = 38.19 kN/bar`. Total = 687.42 kN.  
FOS = 687.42 / 19.88 = 34.59 >> 2.0 — passes check.  
Engineering note: coefficient 0.785 ≈ π/4; the expression is equivalent to `(π/4) × d × d/4` — this appears to be a shorthand convention in the original design. Gross circular area (πd²/4 = 804.25 mm²) gives a different result and must not be substituted without re-checking the uplift force basis.

### Q13 — Uplift force basis
**Selected: A — Uplift calculation as per workbook Deck Anchorage rows 14–36 confirmed**  
Net uplift per slab = 19.88 kN (Molesworth, obstruction areas, water current per IRC:6-1966 Cl. 213.5).

### Q14 — Loaded slab width for anchorage
**Selected: A — Full slab width 8.40 m**  
Total drag per slab = 19.88 kN.

---

## Section D — SIRVAL and BEDACH

### Q15 — SIRVAL span dimension
**Selected: A — 10.00 m effective span, 11.20 m c/c**  
Source: STABILITY CHECK FOR PIER!E5=10.00 m, E6=11.20 m (stability worksheet values govern).  
Design notes value (9.60 m / 10.80 m) is recorded as a provenance discrepancy but does not change the design.

### Q16 — SIRVAL SBC and foundation
**Selected: A — 200 kN/m² confirmed for SIRVAL site**

### Q17 — BEDACH retaining wall quantity
**Selected: A — 1,610 m³ accepted as original approved schedule**  
Non-rectangular section geometry. Retain archived quantities.

---

## Section E — Design Standards and Load Cases

### Q18 — Governing IRC design code
**Selected: A — Original working-stress basis**  
IRC:21-1987 (concrete), IRC:6-1966 (loads), IRC:78-1983 (foundations).  
Contemporary codes (IRC:112-2020, IRC:6-2017, IRC:78-2024) are reference only for this project.

### Q19 — Seismic zone
**Selected: A — Zone II, seismic forces do not govern; wind governs**  
Consistent with COMPLETE DESIGN.pdf (Larathi bridge, same region).

### Q20 — Live load class
**Selected: A — Class AA Tracked + Class A** (per IRC:6-1966, as in workbook)

### Q21 — Number of live load lanes
**Selected: A — One Class AA Tracked lane governs over two Class A**  
Carriageway 7.5 m; two adjacent slabs factor × 2 applied.

---

## Section F — Reinforcement and Detailing

### Q22 — Pier reinforcement basis
**Selected: A — M-25 concrete, Fe-415 steel** (as per STEEL IN PIER sheets)

### Q23 — Minimum pier steel percentage
**Selected: A — 0.8% minimum per IRC:21-1987 Cl. 306.2**  
Lateral ties: 12 mm dia at 100 mm c/c per IS 13920:1993 Cl. 7.4.6.

### Q24 — Abutment cap and dirt wall reinforcement
**Selected: A — Use workbook reinforcement directly**  
Abutment Cap and DIRT WALL sheets are the design record.

---

## Section G — Quantities, Rates and Estimates

### Q25 — Estimate rate basis
**Selected: A — Rajasthan PWD BSR Road 2022 rates confirmed**

### Q26 — BEDACH measurement anomalies
**Selected: A — Accept as original approved schedule**  
Non-rectangular geometry; retain archived quantities as-is.

### Q27 — BEDACH technical report cost discrepancy
**Selected: A — General abstract totals are correct**  
BEDACH high-level: INR 1,264.83 lakhs; BEDACH submersible: INR 1,158.30 lakhs.  
INR 987.60 lakh figure in the technical report text is a stale draft value.

---

## Recorded choices for the eight conflicts

| Conflict ID | Description | Decision |
|---|---|---|
| CONF-01 | SIRVAL span: 10.80 vs 11.20 m c/c | **RECORDED FOR REVIEW** — 11.20 m c/c (Q15-A) |
| CONF-02 | SOM discharge: unrounded vs rounded | **RECORDED FOR REVIEW** — 899.93 m³/s governs (Q2-A) |
| CONF-03 | Anchorage bar area coefficient | **RECORDED FOR REVIEW** — 0.785 coefficient retained (Q12-A) |
| CONF-04 | Pier pressure −12 kN/m² deduction | **RECORDED FOR REVIEW** — net subgrade stress basis confirmed (Q7-A) |
| CONF-05 | Shear conclusion legacy wording | **RECORDED FOR REVIEW** — 3.80 m footing confirmed; actual shear 0.056 N/mm² < 0.23 N/mm² (Q9-A) |
| CONF-06 | Footing width 3.6 vs 3.8 vs 4.2 m | **RECORDED FOR REVIEW** — 3.80 m (Q9-A); original E56 used 3.60 m (external error, documented) |
| CONF-07 | Estimate vs technical report total | **RECORDED FOR REVIEW** — general abstract totals govern (Q27-A) |
| CONF-08 | IRC edition applicability | **RECORDED FOR REVIEW** — IRC:21-1987 / IRC:6-1966 / IRC:78-1983 basis (Q18-A) |

**Owner binding 1 December 2026.** The project owner directed that the following resolutions bind the software and the team. They are the computational basis. They do **not** close construction review, do not write `reviews.json`, and do not certify the design.

| ID | Binds the software to |
| --- | --- |
| CONF-01 | SIRVAL **11.20 m c/c** and **10.00 m** effective (E6/E5). Notes 10.80/9.60 are provenance only. |
| CONF-02 | Published discharge **899.93 m³/s** (HYDRAULICS!C35). Afflux C14 = 902.15 is replay-only rounding. |
| CONF-03 | **E33 as written:** `0.785 × d² / 4`. Not πd²/4. Do not drop the `/4`. |
| CONF-04 | SOM submersible pier **net** contact = biaxial **− 12 kN/m²**. Not applied to high-level cases. |
| CONF-05 | **Computed** shear verdict. D65 template sentence is not the conclusion. |
| CONF-06 | SOM pier footing **3.80 m** for design. 3.60 m = foreign aqueduct link (replay). 4.20 m = Ayad (rejected). |
| CONF-07 | Abstract **1,264.83 / 1,158.30** lakh. **987.60** is stale text. |
| CONF-08 | **IRC:21-1987 / IRC:6-1966 / IRC:78-1983** WSM. IRC:112 is a parallel column, never a silent replacement. |
| BIND-E5 | SOM **E5 from the worksheet**. 8.00 m (Q1 prose) and 7.60 m (8.80−1.20) are not independent surveys. |
| BIND-E20 | Calculation uses **E20 = 91.97 m RL**, **E19 = 1.50 m**. **88.19 m** is withheld as an unconfirmed-datum field record. |

Independent PE disposition of `reviews.json` remains open for all eight conflicts. Construction-ready stays false.

---

See [the acceptance procedure](REVIEW-GATE.md) for evidence requirements and engineering sign-off.
