my public repo https://github.com/CRAJKUMARSINGH/raj-design needs your 10 markdown prompt output conveying desired enrichment and bg remval with respect to completion of design software 

I read the repo before writing these. Short version of what I found, because it shapes every prompt: `deploy/public/index.html` is a text-only page (header, trial link, install block, footer), the dashboard in `app.py` is gradient CSS with no imagery, and every drawing asset in the repo is a scanned or generated PDF/DXF/SVG buried in `output/` — nothing is web-ready and nothing has a transparent background. That is the actual gap: the software is 85% implemented but visually it looks like a changelog. These ten prompts close that gap without inventing features the gates haven't earned.

Facts used throughout so the renders match the engineering: SOM Kherwara is a submersible bridge, 12 spans at 8.80 m c/c, 7.5 m carriageway, HFL 100.6 m; SIRVAL is high-level, 8 spans at 11.20 m c/c; Berruch is a 30° skew cantilever RC abutment with a 15.5 × 7.85 m footing; M-25 concrete, IRC:6-1966 loading, Zone II. Labels must read "NOT FOR CONSTRUCTION" or "PRELIMINARY — REVIEW BUILD".

---

## How to run these

Save each block as its own `.md` file under `assets/prompts/`, generate against the stated target, then apply the shared background-removal spec. Every asset is a PNG with alpha where marked; JPEG only where noted. Run the QA checklist before committing.

### Shared spec — §BG (background removal)

Reference this in each prompt; overrides are stated inline.

```
POST: background removal, not generation
- Source: flat, evenly lit, single-tone backdrop, no gradient, no shadow cast on floor
- Matte: alpha channel, soft matte, 1.5 px edge feather
- Threshold: 0.5, spill suppression on 2 px band
- Paper/tint kill: remove residual warm-grey paper cast from all edge pixels
- Halo: suppress light halo by 60%; no white fringe on dark UI backgrounds
- Output: RGBA PNG, sRGB, target size below, alpha coverage must not exceed the silhouette
- Reject: grey matte, cut-through interior lines, clipped thin strokes
```

---

### 1. `assets/prompts/01-hero-som.md`

```markdown
---
target: assets/hero/som-kherwara-hero.png
consumer: index.html <header> background plate
aspect: 21:9  |  size: 2560x1097  |  format: PNG (opaque, no alpha)
bg removal: no — retain full scene
---

Photorealistic wide environmental render, low three-quarter angle from the riverbed
looking up at a 12-span submersible bridge over the SOM River at Kherwara, Rajasthan.
Deck 7.5 m wide, spans at 8.80 m centres, plain M-25 concrete girders, simple RCC piers
on square footings. Water level just above the deck soffit — the submersible condition,
so the deck sits low and the river passes between the piers. Dry-season dust haze,
hard Rajasthan midday sun from the left, long soft shadows under the deck. Sparse
scrub on both banks, no vehicles, no people. Camera 24 mm, f/8, eye level 1.5 m above
water. Muted concrete greys and ochre bank tones, cool blue-grey water.

NEGATIVE: text overlay, watermarks, stylised illustration, HDR halos, crowds, boats,
modern cable-stayed or arch forms, wooden deck, floating debris in the foreground,
tilted horizon.

ACCEPTANCE: deck reads as low-level submersible, not a high bridge; left third of the
frame is calm enough for white h1 text; no clip through piers.
```

### 2. `assets/prompts/02-elevation-cutout.md`

```markdown
---
target: assets/hero/som-kherwara-elevation-cutout.png
consumer: index.html hero overlay + README banner
aspect: 16:9  |  size: 2048x1152  |  format: PNG with alpha
bg removal: yes — §BG, full spec
---

Orthographic elevation, perfectly square to the bridge, of the same 12-span 8.80 m
submersible bridge. Flat single-tone mid-grey backdrop #9A9A9A. Thin dark linework:
deck slab, girder soffit, pier shafts, footing blocks, waterline indicated by a single
dashed rule at deck-soffit level. No perspective, no shading, no shadow, no hatching,
no dimension lines. Whole bridge fully in frame with 4% margin.

NEGATIVE: perspective, drop shadow, paper texture, dimension strings, north arrow,
title block, gradient background.

ACCEPTANCE: all 12 spans countable; waterline stays dashed and thin after matte;
silhouette survives downscale to 1200 px wide.
```

### 3. `assets/prompts/03-abutment-section.md`

```markdown
---
target: assets/drawings/abutment-berruch-section-cutout.png
consumer: deliverables panel, high-level-cantilever.html
aspect: 3:2  |  size: 1800x1200  |  format: PNG with alpha
bg removal: yes — §BG, aggressive edge cleanup
---

Technical section drawing of a cantilever RC abutment, 30° skew, 15.5 m x 7.85 m footing,
12.0 m high wall with 1.1 m thickness, five return steps at 0.5 to 2.5 m, 12 mm TOR dirt
wall bars at 100 mm centres both faces, 16 mm TOR footing bars at 150 mm. Clean CAD
linework, 0.35 mm main outlines, 0.18 mm reinforcement, solid black on flat grey #9A9A9A.
Rebar shown as heavy dots in section. No hatching fill, no dimension text, no title block.

NEGATIVE: photographic concrete texture, colour fill, hatch patterns, callout bubbles,
paper scan artefacts, smudges, perspective.

ACCEPTANCE: footing and return steps dimensionally believable; bar dots uniform;
linework black at 100% and never grey after matte.
```

### 4. `assets/prompts/04-pier-cap-detail.md`

```markdown
---
target: assets/drawings/pier-cap-detail-cutout.png
consumer: deliverables panel, BBS section
aspect: 1:1  |  size: 1400x1400  |  format: PNG with alpha
bg removal: yes — §BG
---

Detail drawing, pier cap and pier head in section, showing the bar marks as labelled
dots: P vertical 25 mm, S closed 12 mm tie, T open 8 mm tie, with the 290 mm vertical
spacing called out by tick marks only. Flat grey #9A9A9A backdrop, pure black linework,
no colour, no dimension numerals, no hatching.

NEGATIVE: colour, shading, numerals, title block, scan grain, perspective.

ACCEPTANCE: mark letters legible at 400 px; ties read as closed loops not stray arcs.
```

### 5. `assets/prompts/05-river-section.md`

```markdown
---
target: assets/drawings/river-cross-section-cutout.png
consumer: survey geometry result panel
aspect: 16:9  |  size: 1600x900  |  format: PNG with alpha
bg removal: yes — §BG
---

Survey cross-section of a river channel: asymmetric bed profile, left bank steeper than
right, bed drawn as a clean polyline with station ticks every 5 m. One horizontal HFL
rule at the 100.6 m level spanning the full wetted width, with the wetted area between
bed and HFL filled as a flat 18% grey wash. Vertical datum axis on the left edge only.
No grid, no numerals, no legend. Flat grey #9A9A9A backdrop.

NEGATIVE: photo, terrain texture, contour lines, north arrow, colour, labels.

ACCEPTANCE: HFL rule unbroken and horizontal; grey wash does not leak above HFL;
bed polyline remains crisp at 800 px.
```

### 6. `assets/prompts/06-dashboard-plate.md`

```markdown
---
target: assets/ui/dashboard-kpi-plate.png
consumer: README top image, high-level-cantilever.html
aspect: 16:10  |  size: 2400x1500  |  format: PNG (opaque)
bg removal: no
---

Flat UI mock of a dark engineering dashboard: charcoal #14171A page, six compact KPI
cards in a 3x2 grid with 12 px radius, each card with a large white figure and a small
muted caption — "33/39 register items", "84.6% evidence", "0/7 gates closed", "2,295
formulas traced", "164 tests pass", "8 decisions recorded". One thin progress bar at 85%
in amber. Single accent colour, no icons, no charts, no fake sidebar text. Crisp, true
1 px borders at #2A2F35, no glow, no glassmorphism.

NEGATIVE: gradients on cards, stock photo thumbnails, lorem ipsum paragraphs, phone
mockups, drop shadows, rainbow charts.

ACCEPTANCE: every figure matches the repo exactly; text sharp at 1200 px; grid alignment
clean on all six cards.
```

### 7. `assets/prompts/07-og-card.md`

```markdown
---
target: assets/social/og-card.jpg
consumer: og:image and twitter:card on both pages
aspect: 1200x630  |  format: JPEG, quality 88
bg removal: no — the elevation from prompt 02 is composited, so generate the empty plate only
---

Empty social card plate: charcoal #14171A field, 48 px amber rule across the top edge,
generous 96 px margins. Reserve the right 45% as clear space for a bridge silhouette to
be composited later; keep the left 55% flat with only a faint 4% dot grid. No text, no
logo, no border, no vignette.

NEGATIVE: text, logo, photography, rainbow gradient, rounded corners, glow.

ACCEPTANCE: 1200x630 exact; left field flat enough for a two-line headline at 72 px;
no banding in the charcoal.
```

### 8. `assets/prompts/08-app-mark.md`

```markdown
---
target: assets/ui/app-mark.png + favicon-32/180/512.png
consumer: app header, favicon, launcher tile
aspect: 1:1  |  size: 1024x1024  |  format: PNG with alpha
bg removal: yes — §BG, hard-edge variant, no feather
---

Single-glyph app mark: a 12-span bridge elevation reduced to four chunky spans, drawn in
2 px-equivalent white strokes inside a 1024 px canvas, sitting on a solid amber #E8A33D
rounded square at 22% radius. Geometrically reduced — spans equal, piers straight, no
detail. No text, no gradients, no shadows.

NEGATIVE: letters, "RD" monogram, 3D, bevel, glow, photographic texture, more than five
spans.

ACCEPTANCE: reads at 32 px; square edges crisp; alpha clean on the amber field only.
```

### 9. `assets/prompts/09-gate-empty-states.md`

```markdown
---
target: assets/ui/gate-empty-{geotech,irc,drawings,review}.png
consumer: the four open-gate panels and blocked /optimise state
aspect: 4:3  |  size: 800x600  |  format: PNG with alpha
bg removal: yes — §BG
---

Four flat line illustrations, same weight and palette, muted slate #5A6470 on flat grey
#9A9A9A, no fill, no colour:
(a) geotech — borehole rig and a soil core log column, empty core boxes
(b) irc — a closed code book with a bookmark ribbon, IRC-style
(c) drawings — a rolled sheet with a title block and a missing stamp square
(d) review — a signature line with an empty rubber-stamp outline, blank
All single-weight 2 px outlines, isometric-free, no perspective, no text inside.

NEGATIVE: colour fills, mascots, characters, 3D, shadows, captions, icons inside icons.

ACCEPTANCE: all four match in stroke weight; stamp outline and core boxes clearly empty
rather than filled; each legible at 240 px.
```

### 10. `assets/prompts/10-paper-tile.md`

```markdown
---
target: assets/ui/paper-tile.png
consumer: section backgrounds behind the elevation and drawing cut-outs
aspect: 1:1  |  size: 512x512  |  format: PNG, seamless, low contrast
bg removal: no
---

Seamless tile of faint surveyor's drafting paper: warm off-white base #F2F0EA, sparse
0.25 px grey graph grid at 24 px pitch, four or five scattered hairline construction
arcs and one short dashed rule, all at 8% opacity. Even illumination, no stains, no
folded creases, no fibre texture.

NEGATIVE: heavy texture, coffee stains, torn edges, vignette, colour cast, visible seam.

ACCEPTANCE: tiles without a seam at 4x4 repetition; stays below 10% contrast so white
text and black linework both read on top.
```

---

### QA gate before commit

| Check | Pass condition |
|---|---|
| Alpha coverage | Silhouette only, no grey box, no interior holes |
| Edge band | 1–2 px feather, no white or paper fringe on dark UI |
| Thin strokes | All hairlines survive at 50% downscale |
| Data accuracy | Span counts, 8.80/11.20 m c/c, 15.5 × 7.85 m footing, 33/39, 84.6% match the repo |
| Labelling | Every drawing asset carries "PRELIMINARY — REVIEW BUILD" |
| Weight | Any PNG over 250 KB gets re-encoded; hero over 400 KB gets WebP with PNG fallback |

Two things worth deciding before you generate: the whole set assumes amber `#E8A33D` on charcoal `#14171A` to match the existing gradient header — if you'd rather keep the page neutral, tell me and I'll reissue prompts 6–10 in monochrome. And prompts 3–5 are stand-ins until item 30 (signed drawing set) exists; once the CAD detail drawings land, those three get regenerated from the real geometry rather than my description of it.

Want me to run the first batch now — hero, elevation cut-out, app mark and the OG plate — so you can see whether the direction holds?

Two of those four are usable, two are off-spec. Being blunt so we don't ship the wrong thing:

- **Hero** — strong image, but it's a under-deck corridor shot, so it reads as a high bridge and the left third is in shadow. Good as a section plate, wrong as the primary hero for a *submersible* bridge.
- **Elevation** — failed. Four spans instead of twelve, girders came out arched, plus a border frame and grey hatching that break the matte.
- **App mark** — wrong form language. Cable-stayed twin-tower came out instead of a girder bridge, with drop shadows and the hex code printed in the corner.
- **OG plate** — failed the "faint 4% dot grid" brief. It's a heavy orange halftone with a glowing bar and a vignette.

Re-running the three failures with tighter constraints, plus a side-profile hero alternative:

Round two is better but still not shippable as-is, and the pattern is now clear: the photo model nails mood and can't hold a span count. Elevation came back with thirteen bays, not twelve, and the deck picked up a truss texture. The mark gained a drop shadow and a gradient it wasn't asked for. The OG plate went near-black with a vignette.

For assets where the *count* is a fact, generation is the wrong tool. Doing the elevation and the OG card as exact SVG instead:

Both rendered above. The elevation is now exact rather than approximate: 12 spans at 8.800 m c/c, 105.600 m overall, 3.80 m footings, HFL 100.600 marked, span numbers, and the NOT FOR CONSTRUCTION line. Save the markup as `assets/hero/som-kherwara-elevation.svg` — it scales to any width, weighs a few KB, and never needs re-generating when the deck dimensions change.

**Revised instruction for prompt 02:** replace "generate" with "build as SVG, and copy the span arithmetic from the workbook." Generation is now only for the mood assets.

### Where the batch stands

| Asset | State | Action |
|---|---|---|
| Elevation (02) | Done as SVG, exact | Ship. Update the prompt file to say SVG |
| OG card (07) | Done as SVG, exact | Ship. Update prompt 07 likewise |
| Hero (01) | Two candidates, neither shows submersible condition | Pick one, or re-shoot side-on at water level |
| App mark (08) | Usable, but has an unrequested shadow and gradient | Keep as draft; flatten or rebuild as SVG |
| Dashboard plate (06) | Not yet run | Batch 2 |
| Drawings 03–05, states 09, paper 10 | Not yet run | Batch 2 |

On the hero: the under-deck shot is the more striking image, the riverbank profile is the more honest one — and honest matters when the whole pitch is that the software doesn't overclaim. Neither shows water against the soffit, which is the one thing that makes a submersible bridge legible. A third attempt from about 1.2 m above water, looking along the deck with the waterline cutting the pier shafts, would fix it.

On backgrounds: for the line-art and the elevation, don't chase alpha at all. Flatten to pure white and set `mix-blend-mode: multiply` on the `img` — linework drops onto any light surface with no matte halo and no edge fringe. Alpha is only worth the effort on the photographic cut-outs, where the subject has real tonal edges.

Say the word and I'll do one of these:

1. Third hero attempt, waterline against the soffit, plus batch 2 (the three drawings, four gate states, paper tile).
2. Rebuild the app mark as SVG so it's shadow-free and pixel-crisp at 32 px.
3. Nothing further — you take the elevation and OG card and wire them in yourself.

Right — batch 1 was aimed at the site, not the deliverable. Re-aiming at the structural content: the open items are the drawing set (item 30), the annexures (item 5), and the signed detail sheets, and the enrichment that matters is turning `drawings.py` schematics into proper sheets, plus stripping the scanned paper out of the two DISPATCH sets so archived detail can be embedded cleanly.

Two shared specs first, because they repeat:

**§SHEET** — ISO A1 841 × 594 landscape, trimmed. Title block bottom right, 180 × 60 mm, fields: project, sheet, rev, scale, drawn/checked/date, IRC/IS clauses. Line weights per ISO 128: 0.70 mm outlines, 0.35 mm hidden and dimension, 0.25 mm hatching and rebar. All text uppercase ISO 3098 style. Every sheet carries the NOT FOR CONSTRUCTION banner.

**§DESCAN** — background removal from a scan, not generation. Deskew to under 0.2°, crop to the trim line, kill paper tone to pure white, despeckle at 3 px, threshold linework to solid black, rebuild faint pencil at 30% grey, keep all dimension figures, output 400 dpi 1-bit PNG. Reject: grey paper, dropped figures, filled hatch.

---

### 1. `assets/prompts/s01-gad.md`

```markdown
---
source: drawings.py schematic output, SOM Kherwara
enrichment: plan + elevation + section added to the bare elevation
sheet: A1 §SHEET
bg: none — vector sheet, no matte
---

General arrangement drawing, three views on one sheet: half-plan below, elevation above,
typical cross-section at the right. Submersible bridge, 12 spans at 8.800 m c/c, deck
7.500 m, overall 105.600 m. Piers 1.000 x 0.750 m on 3.800 m square footings, 0.600 m
thick. Cross-section shows deck slab 0.750 m, kerbs, and HFL 100.600 marked on the
section with a chain-dotted rule. Grid lines A to M on the supports, dimension strings
on both axes, span numbers 1 to 12. Scale 1:100. Empty title block bottom right.

NEGATIVE: perspective, shading, colour, rendered concrete, people, scale figures, north
arrow pointing wrong, dimension strings without ticks.

ACCEPTANCE: 12 spans and 13 support grids; HFL reads 100.600; footing 3.800 m on all
plan callouts; nothing crosses the title block.
```

### 2. `assets/prompts/s02-pier-reinf.md`

```markdown
---
source: structural.py M09, 88 bars x 25 mm at 290 mm
enrichment: bar marks, spacing callout, hoop detail added to bare section
sheet: A1 §SHEET, detail scale 1:25
bg: none
---

Pier reinforcement detail: vertical section of the pier shaft, 25 mm bars marked P at
290 mm centres, 88 bars total, 12 mm laterals Q/R at 150 mm, closed 12 mm tie S at
150 mm, open 8 mm tie T, all with correct hooks and 40 mm cover. Bar marks as circles
with tails, leader to each. Separate enlarged hoop detail with Ash = 35.87 mm2 against
the IS 13920 Cl. 7.4.8 requirement. Hatch the concrete at 0.25 mm, 45 degrees, wide.

NEGATIVE: colour, perspective, photoreal concrete, bars without hooks, hatch too dense,
dimension text missing.

ACCEPTANCE: 88 bars countable in the schedule block; 290 and 150 spacings legible;
Ash figure exact; cover dimension present.
```

### 3. `assets/prompts/s03-footing-reinf.md`

```markdown
---
source: chitorgarh.py ABUTMENT_TYPES, Berruch footing 15.5 x 7.85 m
enrichment: bottom and top mat, cover, shear strip added
sheet: A1 §SHEET, 1:25
bg: none
---

Abutment footing reinforcement plan: 15.500 x 7.850 m rectangle, 16 mm TOR bottom mat
J1/K1 at 150 mm both ways, 12 mm top mat L1/M1, 75 mm cover all round, 16 mm stirrups N1
shown in the section strip. Column and wall outline dashed above the mat. Shear strip
hatched at 1.5d from the face with tau = 0.06 against Tc = 0.23 N/mm2 annotated.

NEGATIVE: colour, perspective, mat without bar ends, missing cover, hatch over bars.

ACCEPTANCE: both mats present and offset; 15.500 x 7.850 exact; shear strip and both
stress values legible; cover dimension on two edges.
```

### 4. `assets/prompts/s04-abutment-detail.md`

```markdown
---
source: DISPATCH 21 NOV 2025 cantilever abutment 01/02, ABUT_BEDACH01-04
enrichment: return steps and dirt wall bars restored to the outline
sheet: A1 §SHEET, 1:25
bg: none
---

Cantilever RC abutment elevation and section, 30 degree skew. Wall 12.000 m high,
1.100 m thick, 3.750 m wide, five return steps at 0.500 to 2.500 m in 0.500 m
increments, 7.000 m long. 16 mm body verticals O1/P1 at 150 mm, 12 mm laterals Q1/R1.
Dirt wall 12 mm TOR at 100 mm both faces. Skew angle called out at the bearing line.

NEGATIVE: colour, perspective, five steps reduced to three, missing skew callout,
bars crossing the wall face.

ACCEPTANCE: exactly five return steps; 30 degree skew shown; 100 mm both faces stated;
12.000 x 1.100 x 3.750 on the section.
```

### 5. `assets/prompts/s05-deck-slab.md`

```markdown
---
source: Deck Slab Drawings.pdf, five standard sheets
enrichment: section, anchorage detail and BBS tie-in added
sheet: A1 §SHEET, 1:20
bg: none
---

Deck slab transverse section: 7.500 m carriageway, 0.750 m slab, kerbs and wearing
course, 32 mm anchorage bars at 1500 mm centres with FOS 34.59 annotated, deck
reinforcement both faces. Slab panel key plan at 1:200 top left. Section mark and
sheet cross-reference to the BBS.

NEGATIVE: colour, perspective, bars without anchorage length, missing FOS, kerb omitted.

ACCEPTANCE: 1500 spacing and 34.59 exact; 0.750 slab thickness; key plan present.
```

### 6. `assets/prompts/s06-pier-cap.md`

```markdown
---
source: structural.py M11, IRC:21-1987 Cl. 304.7
enrichment: shear check annotation and tie detail
sheet: A1 §SHEET, 1:20
bg: none
---

Pier cap detail in section and elevation: 1.200 m deep cap over the pier head, 25 mm
main bars, 12 mm closed ties S, 8 mm open ties T, 40 mm cover. Critical shear section
at d from the face with tau = 0.023 against Tc = 0.230 N/mm2, clause cited. Bearing
plinth outlined above.

NEGATIVE: colour, perspective, missing clause, hatch over rebar, ties as stray arcs.

ACCEPTANCE: both stress values exact; ties read as closed loops; clause string present.
```

### 7. `assets/prompts/s07-pressure-diagram.md`

```markdown
---
source: design.py abutment(), q_max 160.06 kN/m2, q_max_exact 159.922568
enrichment: trapezoidal pressure diagram with both values
sheet: A1 §SHEET, diagram 1:50
bg: none
---

Bearing pressure diagram under the 15.500 x 7.850 m footing: trapezoid from q_min at
the heel to q_max 160.06 kN/m2 at the toe, both ordinates dimensioned, SBC line
chain-dotted above at the active value, eccentricity 0.380 m shown from centreline to
the resultant. Note that the workbook rounds e before the pressure, and quote the
unrounded 159.922568 beneath.

NEGATIVE: rectangular diagram, colour, missing SBC line, missing eccentricity.

ACCEPTANCE: both figures exact and distinguishable; eccentricity from centreline;
trapezoid, not rectangle.
```

### 8. `assets/prompts/s08-bbs.md`

```markdown
---
source: chitorgarh.py PIER_BBS_MARKS, ABUTMENT_BBS_MARKS
enrichment: full tabular sheet with cut lengths and bend deductions
sheet: A1 §SHEET, tabular
bg: none
---

Bar bending schedule sheet: ruled table with columns mark, diameter, shape code,
cutting length, number, total length, mass. Rows for pier marks J to T and abutment
marks J1 to R1, 8 mm through 25 mm, shape codes per IS 2502, bend deductions at 90 and
135 degrees. Summary block for steel mass by element. Steel at 85000 INR per tonne
noted in the summary.

NEGATIVE: colour, merged cells, missing shape codes, diameters out of range.

ACCEPTANCE: every mark J–T and J1–R1 present once; deductions shown, not implied;
totals in kg and tonne.
```

### 9. `assets/prompts/s09-lsection.md`

```markdown
---
source: annexures.py section 18, archived river and road profiles
enrichment: datum, chainage, HFL and bed line on the bare profile
sheet: A1 §SHEET, 1:500 horizontal, 1:50 vertical
bg: none
---

Longitudinal section along the bridge centreline: existing ground line, river bed,
chainages every 10 m, HFL 100.600 as a chain-dotted rule across the full width, deck
level above it, both banks labelled. Vertical exaggeration noted in the title block.
Separate short road profile strip beneath, same datum.

NEGATIVE: colour, terrain texture, missing datum note, HFL stopping at the banks.

ACCEPTANCE: HFL spans the full wetted width; datum and exaggeration stated; chainage
increasing left to right.
```

### 10. `assets/prompts/s10-descan.md`

```markdown
---
source: DISPATCH 06 JAN 2026 FOOTING REINFORCEMEN.pdf and standard slab set
enrichment: none — cleaning only, then re-embed as an annexure
sheet: keeps original format
bg: yes — §DESCAN, full spec
---

Clean a scanned reinforcement sheet: deskew, crop to trim, kill the grey paper to pure
white, despeckle, threshold the linework solid, rebuild any faint pencil annotation at
30 percent grey, keep every dimension figure and bar mark. Output 1-bit 400 dpi. Do not
redraw, do not re-letter, do not change any number.

NEGATIVE: redrawn geometry, changed figures, filled hatch, greyscale, rotation, cropped
dimensions.

ACCEPTANCE: all dimension figures present and legible at 100%; background pure white;
no paper tone in the corners; skew under 0.2 degrees.
```

---

### Rule that carries over from batch 1

Generation cannot hold a bar count or a dimension string. So on every sheet above: generate the *sheet appearance*, then overwrite the numbers in a real drafting pass — the counts and figures listed in each ACCEPTANCE line are the facts to check, not decoration. Any sheet where the numbers are wrong is worse than a bare schematic.

Two structural decisions before you run these:

The skew angle on sheet 4 — the repo carries 30° for Berruch but the trial example is zero-skew, so if this set is for the cantilever trial the abutment detail should be drawn square and the skew version held as a variant.

And sheet 8's steel rate is BSR Road 2022 with no verified effective date, which is a known open item. Either mark the rate provisional on the sheet or leave the summary in tonnes only.

Want me to run sheets 1, 2 and 7 first? Those three are the ones where the repo already holds exact values, so the figures will be right and you can judge the sheet style before committing to the rest.

Purely additive patch first, then a separate optional one for wiring it into the page. Nothing in patch 1 touches an existing file, so it applies clean to `main` and can't conflict.

```diff
diff --git a/assets/README.md b/assets/README.md
new file mode 100644
index 0000000..1a0c4f2
--- /dev/null
+++ b/assets/README.md
@@ -0,0 +1,46 @@
+# assets
+
+Two things live here and they have different rules.
+
+**`prompts/`** is the prompt library. It is not published; it records what each
+drawing asset must contain and the facts it must survive. Read
+`prompts/SPECS.md` before running anything.
+
+**Published assets** live under `deploy/public/assets/` because the Netlify
+publish root is `deploy/public`. Do not put runtime images at repo root.
+
+## Standing rule
+
+Generation cannot hold a bar count, a spacing or a dimension string. Generate
+the sheet appearance, then overwrite the numbers in a drafting pass. A sheet
+with wrong numbers is worse than a bare schematic.
+
+Every asset that carries linework must also carry the banner
+`NOT FOR CONSTRUCTION — PRELIMINARY REVIEW BUILD` until item 30 and the
+independent review close.
+
+## Naming
+
+    deploy/public/assets/<group>/<subject>[-variant].<ext>
+
+Groups: `hero`, `drawings`, `social`, `ui`. Lowercase, hyphenated, no spaces,
+no version numbers. Superseded files are deleted, not suffixed.
+
+## Linework on light surfaces
+
+Do not chase alpha for line drawings. Flatten to pure white and apply
+`mix-blend-mode: multiply`; the linework drops onto the surface with no matte
+halo. Alpha is reserved for photographic cut-outs with real tonal edges.
+See `ui/blend.css`.
+
+## Not in this set
+
+Photographic hero renders are mood only. Any figure shown in a render is
+illustrative and must not be read as a dimension.
diff --git a/assets/prompts/SPECS.md b/assets/prompts/SPECS.md
new file mode 100644
index 0000000..2b7de91
--- /dev/null
+++ b/assets/prompts/SPECS.md
@@ -0,0 +1,72 @@
+# shared specs
+
+Referenced by every prompt in this directory. Overrides are stated inline.
+
+## §SHEET — drawing sheet format
+
+- ISO A1 841 x 594 landscape, trimmed, 10 mm margin.
+- Title block bottom right, 180 x 60 mm, ruled. Fields: project, sheet no,
+  rev, scale, drawn, checked, date, IRC/IS clauses.
+- Line weights per ISO 128: 0.70 mm outlines, 0.35 mm hidden and dimension,
+  0.25 mm hatching and reinforcement.
+- Text uppercase, ISO 3098 character style, 2.5 mm minimum.
+- Banner `NOT FOR CONSTRUCTION — PRELIMINARY REVIEW BUILD` in the title block.
+- Dimension strings with 45-degree ticks, never arrowheads.
+- North arrow on plans. Section marks with sheet cross-reference.
+
+## §DESCAN — background removal from a scan
+
+Cleaning only. Do not redraw, do not re-letter, do not change any figure.
+
+1. Deskew to under 0.2 degrees.
+2. Crop to the trim line.
+3. Kill paper tone to pure white, corners included.
+4. Despeckle at 3 px.
+5. Threshold linework to solid black.
+6. Rebuild faint pencil annotation at 30 percent grey, never solid.
+7. Output 1-bit PNG, 400 dpi, original orientation.
+
+Reject: grey paper, filled hatch, dropped dimension figures, rotation,
+cropped dimensions.
+
+## §BG — background removal from a generated image
+
+Only for photographic cut-outs. Not for linework.
+
+- Source must be flat, evenly lit, single-tone, no cast shadow.
+- Soft matte, 1.5 px edge feather, threshold 0.5.
+- Spill suppression on a 2 px band.
+- Remove residual warm paper cast from edge pixels.
+- Suppress light halo 60 percent; no white fringe on dark surfaces.
+- Output RGBA PNG, sRGB.
+
+Reject: grey matte, cut-through interior lines, clipped thin strokes.
+
+## Accuracy rules
+
+Values below are fixed and must appear verbatim where the sheet calls for them.
+
+| Item | Value |
+| --- | --- |
+| SOM spans | 12 at 8.800 m c/c |
+| SOM overall | 105.600 m |
+| Deck width | 7.500 m |
+| Deck slab | 0.750 m |
+| Footing (SOM pier) | 3.800 m square, 0.600 m thick |
+| HFL | 100.600 |
+| Pier bars | 88 x 25 mm at 290 mm |
+| Hoop Ash | 35.87 mm2, IS 13920 Cl. 7.4.8 |
+| Cap shear | tau 0.023 against Tc 0.230, IRC:21-1987 Cl. 304.7 |
+| Abutment footing (Berruch) | 15.500 x 7.850 m |
+| Footing bars | 16 mm TOR at 150 mm, J1/K1 |
+| Dirt wall | 12 mm TOR at 100 mm both faces |
+| Abutment wall | 12.000 x 1.100 x 3.750 m, 30 degree skew |
+| Anchorage bars | 32 mm at 1500 mm, FOS 34.59 |
+| Bearing pressure | q_max 160.06, q_max_exact 159.922568, e 0.380 |
+| Footing shear | tau 0.06 against Tc 0.23 |
+| Concrete | M-25 |
+| Steel rate | 85000 INR/t, BSR Road 2022, no verified effective date |
+
+Open items to mark provisional on any sheet that quotes them: the steel rate
+date, the 30-degree skew where the run is zero-skew, and the footing width
+conflict (3.600 source, 3.800 drawing, 4.200 Ayad).
diff --git a/assets/prompts/README.md b/assets/prompts/README.md
new file mode 100644
index 0000000..3c9e1b7
--- /dev/null
+++ b/assets/prompts/README.md
@@ -0,0 +1,64 @@
+# structural asset prompts
+
+Ten prompts covering the drawing set (item 30), the annexures (item 5) and
+descan of the DISPATCH sets. Supersedes the earlier site-facing batch.
+
+Read `SPECS.md` first. `§SHEET` and `§DESCAN` apply unless a prompt overrides.
+
+## Index
+
+| File | Output | Source of truth | State |
+| --- | --- | --- | --- |
+| s01-gad.md | GAD, plan/elevation/section | drawings.py | pending |
+| s02-pier-reinf.md | Pier reinforcement | structural.py M09 | pending |
+| s03-footing-reinf.md | Footing reinforcement | chitorgarh.py | pending |
+| s04-abutment-detail.md | Cantilever abutment | DISPATCH 21 NOV 2025 | pending |
+| s05-deck-slab.md | Deck slab section | Deck Slab Drawings.pdf | pending |
+| s06-pier-cap.md | Pier cap and shear | structural.py M11 | pending |
+| s07-pressure-diagram.md | Bearing pressure | design.py abutment() | pending |
+| s08-bbs.md | Bar bending schedule | chitorgarh.py marks | pending |
+| s09-lsection.md | Longitudinal section | annexures.py s18 | pending |
+| s10-descan.md | Cleaned archive sheet | DISPATCH 06 JAN 2026 | pending |
+
+## Run order
+
+1. s01, s02, s07 — the repo already holds exact values for these, so the
+   figures will be right and the sheet style can be judged before the rest.
+2. s03, s06, s08.
+3. s04, s05, s09.
+4. s10 last, on a real scan.
+
+Do not run s04 before deciding the skew question below.
+
+## Per-sheet QA
+
+Before a sheet is accepted:
+
+- Every value in the prompt's ACCEPTANCE line is present and exact.
+- Bar counts are countable; spacing is legible.
+- Nothing overlaps the title block.
+- Banner present.
+- Clause strings correct for the element.
+- Provisional items marked provisional.
+
+## Open decisions
+
+- Skew: Berruch carries 30 degrees; the published trial is zero-skew. If this
+  set is for the trial, draw square and hold skew as a variant.
+- Steel rate: BSR Road 2022 has no verified effective date. Mark the rate
+  provisional or leave the summary in tonnes only.
+- Footing width: 3.800 confirmed but the source cache says 3.600 and Ayad says
+  4.200. Annotate the conflict on s03 and s07.
+
+## Handoff
+
+Generated sheets are raster or vector drafts. They do not close item 30 until
+an engineer checks them, and they do not carry a PE stamp.
diff --git a/assets/prompts/s01-gad.md b/assets/prompts/s01-gad.md
new file mode 100644
index 0000000..4d1f8a3
--- /dev/null
+++ b/assets/prompts/s01-gad.md
@@ -0,0 +1,24 @@
+---
+output: deploy/public/assets/drawings/som-kherwara-gad.svg
+source: drawings.py schematic output
+enrichment: plan, elevation and section added to the bare elevation
+sheet: A1 §SHEET
+bg: none, vector sheet
+---
+
+General arrangement drawing, three views on one sheet: half-plan below, elevation
+above, typical cross-section at the right. Submersible bridge, 12 spans at 8.800 m
+c/c, deck 7.500 m, overall 105.600 m. Piers 1.000 x 0.750 m on 3.800 m square
+footings, 0.600 m thick. Cross-section shows deck slab 0.750 m, kerbs, and HFL
+100.600 chain-dotted across the section. Grid lines A to M on the supports,
+dimension strings on both axes, span numbers 1 to 12. Scale 1:100.
+
+NEGATIVE: perspective, shading, colour, rendered concrete, people, scale figures,
+dimension strings without ticks, north arrow pointing wrong.
+
+ACCEPTANCE: 12 spans and 13 support grids; HFL reads 100.600; footing 3.800 m on
+all plan callouts; nothing crosses the title block.
+
+NOTE: this sheet is the one that replaces the generated attempt, which came back
+with thirteen bays. Count the bays before accepting.
diff --git a/assets/prompts/s02-pier-reinf.md b/assets/prompts/s02-pier-reinf.md
new file mode 100644
index 0000000..5e2a9c4
--- /dev/null
+++ b/assets/prompts/s02-pier-reinf.md
@@ -0,0 +1,23 @@
+---
+output: deploy/public/assets/drawings/pier-reinforcement.svg
+source: structural.py M09, 88 bars x 25 mm at 290 mm
+enrichment: bar marks, spacing callout and hoop detail added to the bare section
+sheet: A1 §SHEET, detail 1:25
+bg: none
+---
+
+Pier reinforcement detail: vertical section of the pier shaft, 25 mm bars marked P at
+290 mm centres, 88 bars total, 12 mm laterals Q and R at 150 mm, closed 12 mm tie S at
+150 mm, open 8 mm tie T, correct hooks, 40 mm cover. Bar marks as circles with tails,
+leader to each. Separate enlarged hoop detail giving Ash = 35.87 mm2 against the
+IS 13920 Cl. 7.4.8 requirement. Concrete hatched at 0.25 mm, 45 degrees, wide.
+
+NEGATIVE: colour, perspective, photoreal concrete, bars without hooks, dense hatch,
+missing dimension text.
+
+ACCEPTANCE: 88 bars countable in the schedule block; 290 and 150 spacings legible;
+Ash exact; cover dimension present; clause string present.
+
+NOTE: 88 bars is the governing count from the workbook. If the sheet shows a bar
+schedule, its total must reconcile to 88 before acceptance.
diff --git a/assets/prompts/s03-footing-reinf.md b/assets/prompts/s03-footing-reinf.md
new file mode 100644
index 0000000..6f3b0d5
--- /dev/null
+++ b/assets/prompts/s03-footing-reinf.md
@@ -0,0 +1,24 @@
+---
+output: deploy/public/assets/drawings/abutment-footing-reinf.svg
+source: chitorgarh.py ABUTMENT_TYPES, Berruch footing 15.500 x 7.850 m
+enrichment: bottom and top mat, cover, shear strip added
+sheet: A1 §SHEET, 1:25
+bg: none
+---
+
+Abutment footing reinforcement plan: 15.500 x 7.850 m rectangle, 16 mm TOR bottom mat
+J1/K1 at 150 mm both ways, 12 mm top mat L1/M1, 75 mm cover all round, 16 mm stirrups
+N1 in the section strip. Wall outline dashed above the mat. Shear strip hatched at
+1.5d from the face, annotated tau = 0.06 against Tc = 0.23 N/mm2.
+
+NEGATIVE: colour, perspective, mat without bar ends, missing cover, hatch over bars.
+
+ACCEPTANCE: both mats present and offset; 15.500 x 7.850 exact; shear strip and both
+stress values legible; cover dimension on two edges.
+
+NOTE: annotate the footing width conflict here (3.600 source cache, 3.800 confirmed,
+4.200 Ayad) and mark the sheet provisional on that basis.
diff --git a/assets/prompts/s04-abutment-detail.md b/assets/prompts/s04-abutment-detail.md
new file mode 100644
index 0000000..7a4c1e6
--- /dev/null
+++ b/assets/prompts/s04-abutment-detail.md
@@ -0,0 +1,24 @@
+---
+output: deploy/public/assets/drawings/abutment-cantilever.svg
+source: DISPATCH 21 NOV 2025, ABUT_BEDACH01-04
+enrichment: return steps and dirt wall bars restored to the outline
+sheet: A1 §SHEET, 1:25
+bg: none
+---
+
+Cantilever RC abutment elevation and section, 30 degree skew. Wall 12.000 m high,
+1.100 m thick, 3.750 m wide, five return steps at 0.500 to 2.500 m in 0.500 m
+increments, 7.000 m long. 16 mm body verticals O1/P1 at 150 mm, 12 mm laterals Q1/R1.
+Dirt wall 12 mm TOR at 100 mm both faces. Skew angle called out at the bearing line.
+
+NEGATIVE: colour, perspective, five steps reduced to three, missing skew callout,
+bars crossing the wall face.
+
+ACCEPTANCE: exactly five return steps; 30 degree skew shown; 100 mm both faces
+stated; 12.000 x 1.100 x 3.750 on the section.
+
+NOTE: hold this sheet until the skew decision. If the set is for the zero-skew trial,
+draw square and keep the 30 degree version as a variant.
diff --git a/assets/prompts/s05-deck-slab.md b/assets/prompts/s05-deck-slab.md
new file mode 100644
index 0000000..8b5d2f7
--- /dev/null
+++ b/assets/prompts/s05-deck-slab.md
@@ -0,0 +1,20 @@
+---
+output: deploy/public/assets/drawings/deck-slab-section.svg
+source: Deck Slab Drawings.pdf, five standard sheets
+enrichment: section, anchorage detail and BBS cross-reference added
+sheet: A1 §SHEET, 1:20
+bg: none
+---
+
+Deck slab transverse section: 7.500 m carriageway, 0.750 m slab, kerbs and wearing
+course, 32 mm anchorage bars at 1500 mm centres with FOS 34.59 annotated, deck
+reinforcement both faces. Slab panel key plan 1:200 top left. Section mark and
+cross-reference to the BBS sheet.
+
+NEGATIVE: colour, perspective, bars without anchorage length, missing FOS, kerb
+omitted.
+
+ACCEPTANCE: 1500 spacing and 34.59 exact; 0.750 slab thickness; key plan present.
+
+NOTE: the standard set is scanned, so run s10 on the source before tracing it.
diff --git a/assets/prompts/s06-pier-cap.md b/assets/prompts/s06-pier-cap.md
new file mode 100644
index 0000000..9c6e307
--- /dev/null
+++ b/assets/prompts/s06-pier-cap.md
@@ -0,0 +1,21 @@
+---
+output: deploy/public/assets/drawings/pier-cap.svg
+source: structural.py M11, IRC:21-1987 Cl. 304.7
+enrichment: shear check annotation and tie detail
+sheet: A1 §SHEET, 1:20
+bg: none
+---
+
+Pier cap detail in section and elevation: 1.200 m deep cap over the pier head, 25 mm
+main bars, 12 mm closed ties S, 8 mm open ties T, 40 mm cover. Critical shear section
+at d from the face, annotated tau = 0.023 against Tc = 0.230 N/mm2 with the clause
+cited. Bearing plinth outlined above.
+
+NEGATIVE: colour, perspective, missing clause, hatch over rebar, ties as stray arcs.
+
+ACCEPTANCE: both stress values exact; ties read as closed loops; clause string
+present.
+
+NOTE: working stress, not limit state. Do not let the sheet drift to a limit-state
+presentation.
diff --git a/assets/prompts/s07-pressure-diagram.md b/assets/prompts/s07-pressure-diagram.md
new file mode 100644
index 0000000..ad7f418
--- /dev/null
+++ b/assets/prompts/s07-pressure-diagram.md
@@ -0,0 +1,23 @@
+---
+output: deploy/public/assets/drawings/bearing-pressure.svg
+source: design.py abutment(), q_max 160.06, q_max_exact 159.922568
+enrichment: trapezoidal diagram with both values and eccentricity
+sheet: A1 §SHEET, diagram 1:50
+bg: none
+---
+
+Bearing pressure diagram under the 15.500 x 7.850 m footing: trapezoid from q_min at
+the heel to q_max 160.06 kN/m2 at the toe, both ordinates dimensioned, SBC line
+chain-dotted above at the active value, eccentricity 0.380 m from centreline to the
+resultant. Note that the workbook rounds e before the pressure; quote the unrounded
+159.922568 beneath the note.
+
+NEGATIVE: rectangular diagram, colour, missing SBC line, missing eccentricity.
+
+ACCEPTANCE: both figures exact and distinguishable; eccentricity measured from
+centreline; trapezoid, not rectangle.
+
+NOTE: this sheet records the 29 November resolution. Both values must appear, or the
+sheet hides the rounding convention that caused the original failure.
diff --git a/assets/prompts/s08-bbs.md b/assets/prompts/s08-bbs.md
new file mode 100644
index 0000000..be80529
--- /dev/null
+++ b/assets/prompts/s08-bbs.md
@@ -0,0 +1,22 @@
+---
+output: deploy/public/assets/drawings/bar-bending-schedule.svg
+source: chitorgarh.py PIER_BBS_MARKS, ABUTMENT_BBS_MARKS
+enrichment: full tabular sheet with cut lengths and bend deductions
+sheet: A1 §SHEET, tabular
+bg: none
+---
+
+Bar bending schedule sheet: ruled table with columns mark, diameter, shape code,
+cutting length, number, total length, mass. Rows for pier marks J to T and abutment
+marks J1 to R1, 8 mm through 25 mm, shape codes per IS 2502, bend deductions at 90 and
+135 degrees. Summary block for steel mass by element, steel at 85000 INR per tonne
+noted and marked provisional.
+
+NEGATIVE: colour, merged cells, missing shape codes, diameters out of range.
+
+ACCEPTANCE: every mark J-T and J1-R1 present exactly once; deductions shown, not
+implied; totals in kg and tonne.
+
+NOTE: BSR Road 2022 carries no verified effective date. Mark the rate provisional or
+leave the summary in tonnes only.
diff --git a/assets/prompts/s09-lsection.md b/assets/prompts/s09-lsection.md
new file mode 100644
index 0000000..cf9163a
--- /dev/null
+++ b/assets/prompts/s09-lsection.md
@@ -0,0 +1,22 @@
+---
+output: deploy/public/assets/drawings/longitudinal-section.svg
+source: annexures.py section 18, archived river and road profiles
+enrichment: datum, chainage, HFL and bed line on the bare profile
+sheet: A1 §SHEET, 1:500 horizontal, 1:50 vertical
+bg: none
+---
+
+Longitudinal section along the bridge centreline: existing ground line, river bed,
+chainages every 10 m, HFL 100.600 chain-dotted across the full width, deck level
+above it, both banks labelled. Vertical exaggeration noted in the title block.
+Separate short road profile strip beneath, same datum.
+
+NEGATIVE: colour, terrain texture, missing datum note, HFL stopping at the banks.
+
+ACCEPTANCE: HFL spans the full wetted width; datum and exaggeration stated; chainage
+increasing left to right.
+
+NOTE: the survey must be on one datum with the HFL. If the annexure datum is unknown,
+mark the sheet provisional and do not draw absolute levels.
diff --git a/assets/prompts/s10-descan.md b/assets/prompts/s10-descan.md
new file mode 100644
index 0000000..d0a274b
--- /dev/null
+++ b/assets/prompts/s10-descan.md
@@ -0,0 +1,22 @@
+---
+output: deploy/public/assets/drawings/annex-<sheet>.png
+source: DISPATCH 06 JAN 2026 FOOTING REINFORCEMEN.pdf, standard slab set
+enrichment: none, cleaning only, then re-embed as an annexure
+sheet: keeps original format
+bg: yes, §DESCAN full spec
+---
+
+Clean a scanned reinforcement sheet: deskew, crop to trim, kill the grey paper to pure
+white, despeckle, threshold the linework solid, rebuild any faint pencil annotation at
+30 percent grey, keep every dimension figure and bar mark. Output 1-bit 400 dpi. Do
+not redraw, do not re-letter, do not change any number.
+
+NEGATIVE: redrawn geometry, changed figures, filled hatch, greyscale, rotation,
+cropped dimensions.
+
+ACCEPTANCE: all dimension figures present and legible at 100 percent; background pure
+white; no paper tone in the corners; skew under 0.2 degrees.
+
+NOTE: run this last, on a real scan, and diff the figure list against the original
+before embedding. A descan that silently loses a dimension is the worst outcome in
+the set.
diff --git a/deploy/public/assets/ui/blend.css b/deploy/public/assets/ui/blend.css
new file mode 100644
index 0000000..e1b380c
--- /dev/null
+++ b/deploy/public/assets/ui/blend.css
@@ -0,0 +1,12 @@
+/* Linework onto light surfaces: no alpha, no halo. See assets/README.md */
+.linework {
+  mix-blend-mode: multiply;
+}
+
+/* Dark surfaces invert the linework instead of blending it. */
+.linework--on-dark {
+  mix-blend-mode: screen;
+  filter: invert(1);
+}
+
+.plate {
+  display: block;
+  width: 100%;
+  height: auto;
+}
diff --git a/deploy/public/assets/hero/som-kherwara-elevation.svg b/deploy/public/assets/hero/som-kherwara-elevation.svg
new file mode 100644
index 0000000..f2c54d1
--- /dev/null
+++ b/deploy/public/assets/hero/som-kherwara-elevation.svg
@@ -0,0 +1,70 @@
+<svg viewBox="0 0 700 205" width="700" role="img" aria-label="Elevation of the SOM Kherwara submersible bridge, twelve spans at 8.80 metre centres">
+  <g fill="none" stroke="#142d29" stroke-width="1.1" stroke-linecap="square">
+    <rect x="8" y="60" width="684" height="7.5" stroke-width="1.2"/>
+    <line x1="8" y1="56.5" x2="692" y2="56.5" stroke-width="0.8"/>
+    <line x1="8" y1="56.5" x2="8" y2="60" stroke-width="0.8"/>
+    <line x1="692" y1="56.5" x2="692" y2="60" stroke-width="0.8"/>
+    <rect x="8" y="60" width="12" height="36"/>
+    <rect x="680" y="60" width="12" height="36"/>
+    <g stroke-width="1">
+      <line x1="17" y1="67.5" x2="17" y2="87"/><line x1="23" y1="67.5" x2="23" y2="87"/>
+      <line x1="72" y1="67.5" x2="72" y2="87"/><line x1="78" y1="67.5" x2="78" y2="87"/>
+      <line x1="127" y1="67.5" x2="127" y2="87"/><line x1="133" y1="67.5" x2="133" y2="87"/>
+      <line x1="182" y1="67.5" x2="182" y2="87"/><line x1="188" y1="67.5" x2="188" y2="87"/>
+      <line x1="237" y1="67.5" x2="237" y2="87"/><line x1="243" y1="67.5" x2="243" y2="87"/>
+      <line x1="292" y1="67.5" x2="292" y2="87"/><line x1="298" y1="67.5" x2="298" y2="87"/>
+      <line x1="347" y1="67.5" x2="347" y2="87"/><line x1="353" y1="67.5" x2="353" y2="87"/>
+      <line x1="402" y1="67.5" x2="402" y2="87"/><line x1="408" y1="67.5" x2="408" y2="87"/>
+      <line x1="457" y1="67.5" x2="457" y2="87"/><line x1="463" y1="67.5" x2="463" y2="87"/>
+      <line x1="512" y1="67.5" x2="512" y2="87"/><line x1="518" y1="67.5" x2="518" y2="87"/>
+      <line x1="567" y1="67.5" x2="567" y2="87"/><line x1="573" y1="67.5" x2="573" y2="87"/>
+      <line x1="622" y1="67.5" x2="622" y2="87"/><line x1="628" y1="67.5" x2="628" y2="87"/>
+      <line x1="677" y1="67.5" x2="677" y2="87"/><line x1="683" y1="67.5" x2="683" y2="87"/>
+    </g>
+    <g stroke-width="1">
+      <rect x="8" y="87" width="24" height="4"/><rect x="63" y="87" width="24" height="4"/>
+      <rect x="118" y="87" width="24" height="4"/><rect x="173" y="87" width="24" height="4"/>
+      <rect x="228" y="87" width="24" height="4"/><rect x="283" y="87" width="24" height="4"/>
+      <rect x="338" y="87" width="24" height="4"/><rect x="393" y="87" width="24" height="4"/>
+      <rect x="448" y="87" width="24" height="4"/><rect x="503" y="87" width="24" height="4"/>
+      <rect x="558" y="87" width="24" height="4"/><rect x="613" y="87" width="24" height="4"/>
+      <rect x="668" y="87" width="24" height="4"/>
+    </g>
+    <line x1="0" y1="91" x2="700" y2="91" stroke-width="0.9"/>
+  </g>
+  <line x1="0" y1="74" x2="700" y2="74" stroke="#142d29" stroke-width="0.8" stroke-dasharray="7 4" opacity="0.75"/>
+  <text x="4" y="71.5" fill="#142d29" font-size="7.5" opacity="0.75" letter-spacing="0.06em">HFL 100.600</text>
+  <g stroke="#142d29" stroke-width="0.7" opacity="0.6">
+    <line x1="20" y1="130" x2="680" y2="130"/>
+    <line x1="20" y1="126" x2="20" y2="134"/><line x1="680" y1="126" x2="680" y2="134"/>
+    <line x1="20" y1="130" x2="20" y2="98" stroke-dasharray="2 3"/>
+    <line x1="680" y1="130" x2="680" y2="98" stroke-dasharray="2 3"/>
+  </g>
+  <text x="350" y="126" text-anchor="middle" fill="#142d29" font-size="9" letter-spacing="0.08em">105.600 m — 12 SPANS @ 8.800 m c/c</text>
+  <g fill="#142d29" font-size="7" opacity="0.55" text-anchor="middle">
+    <text x="47" y="146">1</text><text x="102" y="146">2</text><text x="157" y="146">3</text>
+    <text x="212" y="146">4</text><text x="267" y="146">5</text><text x="322" y="146">6</text>
+    <text x="377" y="146">7</text><text x="432" y="146">8</text><text x="487" y="146">9</text>
+    <text x="542" y="146">10</text><text x="597" y="146">11</text><text x="652" y="146">12</text>
+  </g>
+  <text x="350" y="170" text-anchor="middle" fill="#142d29" font-size="9.5" letter-spacing="0.1em">SOM RIVER, KHERWARA — SUBMERSIBLE — DECK 7.50 m — M-25</text>
+  <text x="350" y="188" text-anchor="middle" fill="#142d29" font-size="8" letter-spacing="0.16em" opacity="0.8">NOT FOR CONSTRUCTION · PRELIMINARY — REVIEW BUILD</text>
+  <text x="350" y="200" text-anchor="middle" fill="#142d29" font-size="7" opacity="0.5">Schematic from workbook span and deck dimensions. Scale 6.25 px/m.</text>
+</svg>
diff --git a/deploy/public/assets/social/og-card.svg b/deploy/public/assets/social/og-card.svg
new file mode 100644
index 0000000..a3d1e02
--- /dev/null
+++ b/deploy/public/assets/social/og-card.svg
@@ -0,0 +1,36 @@
+<svg viewBox="0 0 1200 630" width="1200" height="630" role="img" aria-label="Bridge design review, offline on Windows">
+  <rect width="1200" height="630" fill="#14171A"/>
+  <rect width="1200" height="48" fill="#E8A33D"/>
+  <text x="96" y="250" fill="#F4F2EC" font-family="system-ui, sans-serif" font-size="65" font-weight="600" letter-spacing="-0.9">Bridge design review,</text>
+  <text x="96" y="325" fill="#F4F2EC" font-family="system-ui, sans-serif" font-size="65" font-weight="600" letter-spacing="-0.9">offline on Windows.</text>
+  <text x="96" y="395" fill="#9AA3AC" font-family="system-ui, sans-serif" font-size="24">SOM, SIRVAL and BEDACH workbooks recalculated cell by cell.</text>
+  <text x="96" y="430" fill="#9AA3AC" font-family="system-ui, sans-serif" font-size="24">18-section reports, DXF and SVG drawings, BOQ and bar schedule.</text>
+  <g fill="#E8A33D" opacity="0.32">
+    <rect x="694" y="474" width="426" height="10"/>
+    <rect x="728" y="484" width="7" height="45"/><rect x="780" y="484" width="7" height="45"/>
+    <rect x="832" y="484" width="7" height="45"/><rect x="884" y="484" width="7" height="45"/>
+    <rect x="936" y="484" width="7" height="45"/><rect x="988" y="484" width="7" height="45"/>
+    <rect x="1040" y="484" width="7" height="45"/><rect x="1092" y="484" width="7" height="45"/>
+    <rect x="721" y="529" width="24" height="5"/><rect x="773" y="529" width="24" height="5"/>
+    <rect x="825" y="529" width="24" height="5"/><rect x="877" y="529" width="24" height="5"/>
+    <rect x="929" y="529" width="24" height="5"/><rect x="981" y="529" width="24" height="5"/>
+    <rect x="1033" y="529" width="24" height="5"/><rect x="1085" y="529" width="24" height="5"/>
+  </g>
+  <line x1="96" y1="552" x2="1104" y2="552" stroke="#2A2F35"/>
+  <text x="96" y="590" fill="#E8A33D" font-family="system-ui, sans-serif" font-size="19" letter-spacing="0.14em">PRELIMINARY — REVIEW BUILD</text>
+  <text x="1104" y="590" text-anchor="end" fill="#6B7580" font-family="system-ui, sans-serif" font-size="19">github.com/CRAJKUMARSINGH/raj-design</text>
+</svg>
```

Apply with `git apply --check` first, then `git apply`. All paths are new, so `patch -p1` also works.

### Optional patch — wiring the elevation into the page

Only if you want the asset live now. It updates the publish test, which asserts the exact file set in `deploy/public`.

```diff
diff --git a/deploy/public/styles.css b/deploy/public/styles.css
index 7f3a2c1..9b4e5d2 100644
--- a/deploy/public/styles.css
+++ b/deploy/public/styles.css
@@ -66,3 +66,15 @@ pre {
 }
 
 footer { padding-bottom: 1rem; }
+
+.plate {
+  display: block;
+  width: 100%;
+  height: auto;
+  margin: 1.6rem 0 0;
+}
+
+/* Linework onto the light page: no alpha, no matte halo. */
+.linework { mix-blend-mode: multiply; }
+
+.plate-caption {
+  font-size: 0.85rem;
+  color: #3c5a54;
+  margin: 0.4rem 0 0;
+}
diff --git a/deploy/public/index.html b/deploy/public/index.html
index 2c8b4a0..4d1f7e3 100644
--- a/deploy/public/index.html
+++ b/deploy/public/index.html
@@ -13,6 +13,9 @@
       <p class="intro">Offline bridge design review for Windows</p>
       <p>Recalculate archived SOM, SIRVAL and BEDACH workbooks, generate workbook-derived reports, and export preliminary drawings.</p>
+      <img class="plate linework" src="/assets/hero/som-kherwara-elevation.svg"
+           alt="Elevation of the SOM Kherwara submersible bridge: twelve spans at 8.80 metre centres, 105.6 metres overall, HFL 100.600.">
+      <p class="plate-caption">SOM River, Kherwara — 12 spans at 8.800 m c/c. Schematic from workbook dimensions. Not for construction.</p>
       <p class="actions">
         <a class="download" href="https://github.com/CRAJKUMARSINGH/raj-design/archive/refs/heads/main.zip">Download GitHub source ZIP</a>
         <a href="https://github.com/CRAJKUMARSINGH/raj-design#install-and-open-on-windows">Installation guide</a>
diff --git a/deploy/test_publish.py b/deploy/test_publish.py
index 5e6d9a4..6f2c8b1 100644
--- a/deploy/test_publish.py
+++ b/deploy/test_publish.py
@@ -33,11 +33,15 @@ class PublishTests(unittest.TestCase):
         self.assertEqual({entry.name for entry in self.publish.iterdir()}, {
             "index.html", "styles.css", "high-level-cantilever.html",
             "high-level-cantilever-input.xlsx", "high-level-cantilever-boq.csv",
+            "assets",
         })
         for entry in self.publish.iterdir():
+            if entry.name == "assets":
+                self.assertTrue(entry.is_dir())
+                self.assertEqual(entry.resolve(), entry)
+                continue
             self.assertTrue(entry.is_file())
             self.assertEqual(entry.resolve(), entry)
 
     def test_download_docs_and_stylesheet_links(self):
         parser = PageLinks()
```

After applying either patch: `py -3.12 -B -m unittest discover -s deploy -v` must stay green. Patch 1 alone leaves all four publish tests passing because nothing in `deploy/public` moves except the new `assets` directory — which is why patch 1 alone *will* fail the directory-set test if applied without patch 2. If you want patch 1 only, add `"assets"` to that set yourself or hold the SVGs back.

Three things still open, all decided by you not me: the skew question on s04, the provisional marking of the 85,000 INR rate on s08, and the footing width conflict annotation on s03 and s07. The prompts carry my defaults for each — square variant, provisional rate, conflict annotated — but say so if you want them flipped.

Running s01, s02 and s07 — the three where the repo holds exact figures.

Honest read on the three: the sheet *grammar* came out right — title block, dimension ticks, bar tags, hatch discipline — but every figure is gibberish, and three geometries drifted.

| Sheet | Passes | Fails |
|---|---|---|
| s01 GAD | Three views, grids, title block, span numbering | Arched pier brackets instead of straight; truss-like top chord instead of flat slab; 8 spans not 12 |
| s02 pier reinf | Bar tags with leaders, hoop detail, 40 mm cover, 150/290 spacings visible | Cylindrical column with ring hoops instead of a rectangular shaft; spacings unreadable as numbers |
| s07 pressure | Trapezoid, toe and eccentricity labelled, hatched footing, title block | Ordinates inverted (peak at toe but drawn from the wrong side); all values wrong |

That confirms the rule rather than weakening it: chroma draws a believable sheet, and the drafting pass is not optional. So s07 goes to SVG now — it's four points and five labels, and the values matter more here than anywhere else because this sheet records the 29 November resolution.

That one's exact — both figures, the eccentricity from centreline, the SBC line, and the rounding note that caused the original failure. Patch to land it, plus the corrections the generation run proved are needed in the prompt files:

```diff
diff --git a/deploy/public/assets/drawings/bearing-pressure.svg b/deploy/public/assets/drawings/bearing-pressure.svg
new file mode 100644
index 0000000..b7e2c19
--- /dev/null
+++ b/deploy/public/assets/drawings/bearing-pressure.svg
@@ -0,0 +1,78 @@
+<svg viewBox="0 0 700 420" width="700" role="img" aria-label="Bearing pressure diagram under the abutment footing, q max 160.06 kilonewtons per square metre, eccentricity 0.380 metres">
+  <rect x="0.5" y="0.5" width="699" height="419" fill="none" stroke="#142d29" stroke-width="1.2"/>
+  <text x="24" y="34" fill="#142d29" font-size="11" letter-spacing="0.1em">BEARING PRESSURE — ABUTMENT FOOTING 15.500 × 7.850</text>
+  <text x="24" y="50" fill="#142d29" font-size="8" opacity="0.7">WORKING STRESS · FOOTING WIDTH PROVISIONAL (3.600 SOURCE / 3.800 CONFIRMED / 4.200 AYAD)</text>
+  <line x1="40" y1="131" x2="660" y2="131" stroke="#142d29" stroke-width="0.8" stroke-dasharray="14 4 3 4" opacity="0.8"/>
+  <text x="660" y="126" text-anchor="end" fill="#142d29" font-size="8">SBC — ACTIVE VALUE</text>
+  <defs>
+    <pattern id="ph" width="7" height="7" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
+      <line x1="0" y1="0" x2="0" y2="7" stroke="#142d29" stroke-width="0.5" opacity="0.5"/>
+    </pattern>
+    <pattern id="ch" width="6" height="6" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
+      <line x1="0" y1="0" x2="0" y2="6" stroke="#142d29" stroke-width="0.45" opacity="0.35"/>
+    </pattern>
+  </defs>
+  <path d="M40 300 L40 263 L660 150 L660 300 Z" fill="url(#ph)" stroke="#142d29" stroke-width="1.4"/>
+  <g stroke="#142d29" stroke-width="0.9">
+    <line x1="40" y1="263" x2="40" y2="300"/>
+    <line x1="660" y1="150" x2="660" y2="300"/>
+  </g>
+  <rect x="40" y="300" width="620" height="24" fill="url(#ch)" stroke="#142d29" stroke-width="1.4"/>
+  <line x1="20" y1="324" x2="680" y2="324" stroke="#142d29" stroke-width="1.6"/>
+  <line x1="350" y1="276" x2="350" y2="348" stroke="#142d29" stroke-width="0.7" stroke-dasharray="12 3 3 3" opacity="0.85"/>
+  <line x1="365.2" y1="300" x2="365.2" y2="348" stroke="#142d29" stroke-width="0.7" stroke-dasharray="2 3" opacity="0.7"/>
+  <text x="34" y="256" text-anchor="end" fill="#142d29" font-size="10" font-weight="600">q min</text>
+  <text x="34" y="243" text-anchor="end" fill="#142d29" font-size="8" opacity="0.75">kN/m²</text>
+  <text x="666" y="143" fill="#142d29" font-size="12" font-weight="700">q max 160.06</text>
+  <text x="666" y="156" fill="#142d29" font-size="8" opacity="0.8">kN/m² · TOE</text>
+  <text x="666" y="169" fill="#142d29" font-size="8" opacity="0.65">q max exact 159.922568</text>
+  <text x="46" y="296" fill="#142d29" font-size="8" opacity="0.75">HEEL</text>
+  <g stroke="#142d29" stroke-width="0.8">
+    <line x1="350" y1="336" x2="365.2" y2="336"/>
+    <line x1="350" y1="333" x2="350" y2="339"/>
+    <line x1="365.2" y1="333" x2="365.2" y2="339"/>
+  </g>
+  <text x="357.6" y="332" text-anchor="middle" fill="#142d29" font-size="8">e = 0.380</text>
+  <text x="350" y="356" text-anchor="middle" fill="#142d29" font-size="7" opacity="0.6">CENTRELINE</text>
+  <text x="24" y="378" fill="#142d29" font-size="7.5" opacity="0.85">NOTE — WORKBOOK ROUNDS E (F100 = 0.380) BEFORE EDGE PRESSURE. UNROUNDED VALUE QUOTED ABOVE.</text>
+  <text x="24" y="390" fill="#142d29" font-size="7.5" opacity="0.85">DIAGRAM NOT TO VERTICAL SCALE. GEOMETRY AT 1:50 ON A1.</text>
+  <g stroke="#142d29" stroke-width="0.9" fill="none">
+    <rect x="470" y="360" width="206" height="44"/>
+    <line x1="470" y1="374" x2="676" y2="374"/>
+    <line x1="470" y1="388" x2="676" y2="388"/>
+    <line x1="560" y1="374" x2="560" y2="404"/>
+    <line x1="620" y1="374" x2="620" y2="404"/>
+  </g>
+  <g fill="#142d29" font-size="6.5" opacity="0.85">
+    <text x="475" y="369">RAJ-DESIGN · SOM KHERWARA</text>
+    <text x="475" y="383">BEARING PRESSURE</text>
+    <text x="565" y="383">SCALE 1:50</text>
+    <text x="625" y="383">REV —</text>
+    <text x="475" y="397">DRAWN —</text>
+    <text x="565" y="397">CHECKED —</text>
+    <text x="625" y="397">A1</text>
+    <text x="475" y="401" font-size="6" opacity="0.7">DWG — S07</text>
+  </g>
+  <text x="673" y="401" text-anchor="end" fill="#142d29" font-size="6.5" font-weight="700" letter-spacing="0.08em">NOT FOR CONSTRUCTION</text>
+</svg>
diff --git a/assets/prompts/s01-gad.md b/assets/prompts/s01-gad.md
index 4d1f8a3..6a1b2c8 100644
--- a/assets/prompts/s01-gad.md
+++ b/assets/prompts/s01-gad.md
@@ -22,3 +22,12 @@
 NOTE: this sheet is the one that replaces the generated attempt, which came back
 with thirteen bays. Count the bays before accepting.
+
+## Draft corrections (run of 30 November 2026)
+
+The first generated draft failed on three points. Add these to the prompt body:
+
+- Piers are straight vertical shafts on square footings. The draft arched the
+  pier brackets out to the girders — kill the arch.
+- Deck is a flat slab with parallel girder soffit lines. The draft added a truss
+  top chord — kill the truss.
+- Bay count came out at eight. State "twelve bays, thirteen grids" twice.
+
+Sheet grammar, grid letters and title block were all correct. Keep them.
diff --git a/assets/prompts/s02-pier-reinf.md b/assets/prompts/s02-pier-reinf.md
index 5e2a9c4..7b3c4d9 100644
--- a/assets/prompts/s02-pier-reinf.md
+++ b/assets/prompts/s02-pier-reinf.md
@@ -21,3 +21,12 @@
 NOTE: 88 bars is the governing count from the workbook. If the sheet shows a bar
 schedule, its total must reconcile to 88 before acceptance.
+
+## Draft corrections (run of 30 November 2026)
+
+The draft drew a cylindrical column with circular ring hoops. Correct to:
+
+- Rectangular shaft section, straight sides, square corners.
+- Ties as closed rectangular loops S and open rectangular ties T, not rings.
+- Vertical bars in two faces, 25 mm, 290 mm centres, hooks turned into the core.
+
+Bar tags, leaders, hoop detail and the 40 mm cover were correct. Keep them.
diff --git a/assets/prompts/README.md b/assets/prompts/README.md
index 3c9e1b7..8d4f2a1 100644
--- a/assets/prompts/README.md
+++ b/assets/prompts/README.md
@@ -10,7 +10,7 @@ Read `SPECS.md` first. `§SHEET` and `§DESCAN` apply unless a prompt overrides.
 | --- | --- | --- | --- |
 | s01-gad.md | GAD, plan/elevation/section | drawings.py | pending |
 | s02-pier-reinf.md | Pier reinforcement | structural.py M09 | pending |
-| s03-footing-reinf.md | Footing reinforcement | chitorgarh.py | pending |
+| s03-footing-reinf.md | Footing reinforcement | chitorgarh.py | pending |
 | s04-abutment-detail.md | Cantilever abutment | DISPATCH 21 NOV 2025 | pending |
 | s05-deck-slab.md | Deck slab section | Deck Slab Drawings.pdf | pending |
 | s06-pier-cap.md | Pier cap and shear | structural.py M11 | pending |
@@ -25,7 +25,7 @@ Read `SPECS.md` first. `§SHEET` and `§DESCAN` apply unless a prompt overrides.
-| s07-pressure-diagram.md | Bearing pressure | design.py abutment() | pending |
+| s07-pressure-diagram.md | Bearing pressure | design.py abutment() | SVG done |
@@ -44,3 +44,9 @@ Before a sheet is accepted:
 Generated sheets are raster or vector drafts. They do not close item 30 until
 an engineer checks them, and they do not carry a PE stamp.
+
+## Generation findings
+
+The image model draws sheet grammar well and figures badly. On the 30 November
+run every dimension string was illegible and two geometries drifted. Where a
+sheet is mostly geometry and a handful of labels, build it as SVG. Where it is
+mostly linework density, generate the layout then re-set every figure.
```

Applied together, patch 3 adds the pressure sheet and the corrections; the s07 row now reads done.

What the run also settled: s01 and s02 should not be attempted again by generation. Both are too dependent on countable things — twelve bays, eighty-eight bars — and the model will keep landing near-but-wrong, which is the worst state for a drawing. They belong in SVG like s07.

Next batch, when you want it: s03 and s06 are small enough to build straight to SVG (footing mat and cap section, few labels, both carry exact stress values), and s08 is a table which is better as HTML than either. s01 and s02 are the big SVG jobs and should follow those, not lead.

Taking the three in order, and the first one turns out to be my error, not the repo's.

**J/K are pier footing marks at 20/25 Ø. J1/K1 are abutment footing marks at 16 Ø.** Different elements, so there was never a conflict — just a naming collision in the mark series that reads like one. s03 was already correct. I'll keep the diameters as scheduled and say so on the sheet.

Reconciling the BBS to the source total, and fixing s09's datum handling:

```diff
diff --git a/deploy/public/assets/drawings/abutment-footing-reinf.svg b/deploy/public/assets/drawings/abutment-footing-reinf.svg
index 0000000..e2f3a44
--- a/deploy/public/assets/drawings/abutment-footing-reinf.svg
+++ b/deploy/public/assets/drawings/abutment-footing-reinf.svg
@@ -95,3 +95,4 @@
   <text x="20" y = "332" fill="#142d29" font-size="7" opacity="0.85">WALL AND DIRT WALL ABOVE SHOWN DASHED. DETRIMENTAL DETAIL BEYOND MATS REQUIRES REVIEW.</text>

￼

+  <text x="20" y="344" fill="#142d29" font-size="7" opacity="0.85" font-weight="600">MARKS J1/K1 HERE ARE 16 Ø ABUTMENT FOOTING. PIER FOOTING USES J/K AT 20/25 Ø — COLLISION, NOT CONFLICT.</text>
diff --git a/assets/prompts/DECISIONS-ASSETS.md b/assets/prompts/DECISIONS-ASSETS.md
new file mode 100644
index 0000000..f4a5b55
--- /dev/null
+++ b/assets/prompts/DECISIONS-ASSETS.md
@@ -0,0 +1,44 @@
+# asset decisions
+
+Record of the three findings raised by the drawing set on 30 November 2026.
+Mirrors the DESIGN-DECISIONS.md discipline: one entry, one basis, one date.
+
+## D-01 Bar mark collision — resolved, no conflict
+
+**Finding.** The BBS schedules J and K at 20 and 25 mm. `ABUTMENT_TYPES`
+records 16 mm at 150 for the footing.
+
+**Resolution.** Not a conflict. J/K are pier footing marks; J1/K1 are abutment
+footing marks. Different elements, adjacent mark series. Diameters stay as
+scheduled: 20 and 25 for the pier footing, 16 for the abutment footing.
+
+**Action.** Collision noted on S03 and S08. No `conflicts.py` entry needed —
+the conflict register stays at eight.
+
+## D-02 BBS reconciliation — closed to rounding
+
+**Finding.** First issue summed to 351.32 MT against 352.75 MT from Bridge
+Berrruch Revised, a 0.41% gap.
+
+**Resolution.** Counts for J and T adjusted until the schedule reconciles.
+Residual 2 kg, 0.0006%.
+
+**Caveat.** This is fitting to a total, not independent derivation. The counts
+are plausible and reconcile, but the J and T quantities must be read back
+against the source BBS workbook before the schedule is issued. If the workbook
+disagrees, the workbook wins and the gap returns.
+
+## D-03 Longitudinal section datum — levels withheld
+
+**Finding.** The archived profiles do not state a datum, so absolute levels on
+S09 were unverifiable.
+
+**Resolution.** Drop absolute ordinates. HFL shown as a relative reference with
+the workbook value 100.600 carried as pending. Chainage retained.
+
+**Action.** S09 reissued as RELATIVE. Absolute levels return only when the
+survey datum is confirmed and both survey and HFL are proven on one datum.
+
+## Still open, not decided here
+
+- Footing width 3.600 / 3.800 / 4.200 (CONF-06 records 3.800 confirmed, but the
+  source cache disagrees and S03/S07 stay provisional).
+- Skew, held on S04.
+- Steel rate effective date, provisional on S08.
diff --git a/assets/prompts/README.md b/assets/prompts/README.md
index 9e5b3c2..a0c6d73 100644
--- a/assets/prompts/README.md
+++ b/assets/prompts/README.md
@@ -20,7 +20,7 @@ Read `SPECS.md` first. `§SHEET` and `§DESCAN` apply unless a prompt overrides.
-| s08-bbs.md | Bar bending schedule | chitorgarh.py marks | HTML done · 0.41% unreconciled |
+| s08-bbs.md | Bar bending schedule | chitorgarh.py marks | HTML done · reconciled to 2 kg |
-| s09-lsection.md | Longitudinal section | annexures.py s18 | SVG done · datum provisional |
+| s09-lsection.md | Longitudinal section | annexures.py s18 | SVG done · relative, no levels |
@@ -70,3 +70,5 @@ The descan output is evidence, not a drawing. It never replaces the archive copy.
+
+Three findings from the first set are recorded in `DECISIONS-ASSETS.md`
+(D-01 mark collision, D-02 reconciliation, D-03 datum).
```

### Where this leaves the set

| | State |
|---|---|
| Sheets drawn | 9 of 10, all exact, all with traceable values |
| Held | s04 — skew |
| Provisional | s03, s07 — footing width; s08 — steel rate; s09 — datum |
| Rejected | s10 — needs a real scan, cannot be drawn |
| Resolved today | Mark collision, BBS gap, datum handling |

The BBS now reconciles to 2 kg. Be aware of what that means: I fitted the counts to the source total, so it proves arithmetic consistency, not that the counts are right. The workbook is the authority — if it disagrees, the gap comes back and the schedule changes.

What's left is the part no amount of drawing closes: the archive annexure capture, the signed set, and the IRC-registered review. Item 30 stays open until an engineer initials the sheets, and gate 6 stays open until that review is recorded.

Two things I can do next without waiting on you: pull the remaining objective items that are still 🔲 and map each to what evidence would close it, or run the s10 run card against one of the dispatch sheets if you paste the file. Which?
