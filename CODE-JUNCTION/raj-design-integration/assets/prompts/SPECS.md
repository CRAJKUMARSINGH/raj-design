# shared specs

Referenced by every prompt in this directory. Overrides are stated inline.

## §SHEET — drawing sheet format

- ISO A1 841 x 594 landscape, trimmed, 10 mm margin.
- Title block bottom right, 180 x 60 mm, ruled. Fields: project, sheet no,
  rev, scale, drawn, checked, date, IRC/IS clauses.
- Line weights per ISO 128: 0.70 mm outlines, 0.35 mm hidden and dimension,
  0.25 mm hatching and reinforcement.
- Text uppercase, ISO 3098 character style, 2.5 mm minimum.
- Banner `NOT FOR CONSTRUCTION — PRELIMINARY REVIEW BUILD` in the title block.
- Dimension strings with 45-degree ticks, never arrowheads.
- North arrow on plans. Section marks with sheet cross-reference.

## §DESCAN — background removal from a scan

Cleaning only. Do not redraw, do not re-letter, do not change any figure.

1. Deskew to under 0.2 degrees.
2. Crop to the trim line.
3. Kill paper tone to pure white, corners included.
4. Despeckle at 3 px.
5. Threshold linework to solid black.
6. Rebuild faint pencil annotation at 30 percent grey, never solid.
7. Output 1-bit PNG, 400 dpi, original orientation.

Reject: grey paper, filled hatch, dropped dimension figures, rotation,
cropped dimensions.

## §BG — background removal from a generated image

Only for photographic cut-outs. Not for linework.

- Source must be flat, evenly lit, single-tone, no cast shadow.
- Soft matte, 1.5 px edge feather, threshold 0.5.
- Spill suppression on a 2 px band.
- Remove residual warm paper cast from edge pixels.
- Suppress light halo 60 percent; no white fringe on dark surfaces.
- Output RGBA PNG, sRGB.

Reject: grey matte, cut-through interior lines, clipped thin strokes.

## Accuracy rules

Values below are fixed and must appear verbatim where the sheet calls for them.

| Item | Value |
| --- | --- |
| SOM spans | 12 at 8.800 m c/c |
| SOM overall | 105.600 m |
| Deck width | 7.500 m |
| Deck slab | 0.750 m |
| Footing (SOM pier) | 3.800 m square, 0.600 m thick |
| HFL | 100.600 |
| Pier bars | 88 x 25 mm at 290 mm |
| Hoop Ash | 35.87 mm2, IS 13920 Cl. 7.4.8 |
| Cap shear | tau 0.023 against Tc 0.230, IRC:21-1987 Cl. 304.7 |
| Abutment footing (Berruch) | 15.500 x 7.850 m |
| Footing bars | 16 mm TOR at 150 mm, J1/K1 |
| Dirt wall | 12 mm TOR at 100 mm both faces |
| Abutment wall | 12.000 x 1.100 x 3.750 m, 30 degree skew |
| Anchorage bars | 32 mm at 1500 mm, FOS 34.59 |
| Bearing pressure | q_max 160.06, q_max_exact 159.922568, e 0.380 |
| Footing shear | tau 0.06 against Tc 0.23 |
| Concrete | M-25 |
| Steel rate | 85000 INR/t, BSR Road 2022, no verified effective date |

Open items to mark provisional on any sheet that quotes them: the steel rate
date, the 30-degree skew where the run is zero-skew, and the footing width
conflict (3.600 source, 3.800 drawing, 4.200 Ayad).
