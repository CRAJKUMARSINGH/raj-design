# EV-05 figure-diff record — demonstration

> **DEMO — SYNTHETIC.** Illustrative only. The page and counts below are synthetic and exist to show a FAILURE mode, not to record a result. They close no gate and resolve no conflict.

## 1. Purpose

This demo shows one rejected page and the rescan setting that fixes it. A page never passes with a "minor" loss, because the reviewer has no way to know which dimension was minor.

## 2. Six figure classes counted per page

Dimensions · bar callouts · RL / level marks · annotations and notes · section and elevation symbols · hatch and area fills.

## 3. Page under test

| Field | Value |
|---|---|
| Page | SYNTHETIC sheet S17, page 3 |
| Scan | SYNTHETIC 200 dpi |
| Verdict | **REJECTED** |

## 4. Class counts

| Class | Source | Scanned | Delta | Result |
|---|---|---|---|---|
| Dimensions | 142 | 142 | 0 | ok |
| Bar callouts | 88 | 88 | 0 | ok |
| RL / level marks | 26 | 24 | −2 | **lost** |
| Annotations and notes | 61 | 61 | 0 | ok |
| Section / elevation symbols | 12 | 12 | 0 | ok |
| Hatch and area fills | 9 | 9 | 0 | ok |

The page is rejected on the RL / level marks class. Two level callouts were lost at the page edge.

## 5. Fix — rescan setting, not a redraw

| Common loss | Rescan setting |
|---|---|
| Levels clipped at page edge | Set scan margin to full sheet; do not crop to border. |
| Bar callouts lost at low dpi | Raise resolution to 400 dpi. |
| Hatch lost as grey noise | Scan in grayscale with descreen off. |

## 6. Standing

The fix is a rescan setting, not a redraw. This demo does not pass the page and closes no gate; all seven gates remain OPEN.
