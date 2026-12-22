---
id: sigil-sheet
name: Sigil sheet
modes: [persuade, experience]
fits: Few, short titles, images the subject made (screenshots, photos), and a taste for loud posters.
does_not_fit: Long running text, many items per screen, titles of 30 or more letters (the mark becomes texture), or a brand that needs a calm or neutral ground.
origin: The untemplated direction Sigil sheet, built and reviewed as a personal home page specimen in November 2026.
---

# Sigil sheet

## Look in one line

A poster on one flat ground: one heavy lower-case word, the subject's screenshots printed as a 1-bit dither in one ink, and one tall mark computed from the letters of a title and rendered as rough ink.

## Tokens

One accent, `#3011ee`. In dark mode it is the ground; in light mode it is the heavy word and the picture ink. It is the ink of every picture in both modes. Dark is the base.

```css
:root {
  --ground: #3011ee;                 /* the sheet; ink on it 7.83:1 */
  --ink: #f4f3ff;                    /* type, marks, box corners */
  --name: #f4f3ff;                   /* the heavy word */
  --panel: #06050d;                  /* ground of a picture panel; picture only, never text */
  --label-bg: #f4f3ff;               /* label pill under the box */
  --label-fg: #3011ee;
  --hair: rgb(244 243 255 / 0.3);    /* 1 px box outline */
}
:root[data-mode="light"] {
  --ground: #f1f0f8;                 /* paper, a cool white */
  --ink: #0b0a14;                    /* 17.38:1 */
  --name: #3011ee;                   /* 7.60:1 */
  --panel: #f1f0f8;                  /* the paper itself; no visible panel */
  --label-bg: #3011ee;
  --label-fg: #f1f0f8;
  --hair: rgb(11 10 20 / 0.36);
}
```

Canvas inks per mode: dark prints light tones of a picture in `#3011ee` on `#06050d`; light prints dark tones in `#3011ee` on paper.

## Type

| Face | Role | Size | License |
|---|---|---|---|
| Archivo (variable) | the heavy word at 900, line height 0.74, -0.045em; body at 400 | word `min(22.6vw, 39svh)`, phone `23.4vw`; body 16/1.4 | SIL OFL 1.1 |
| Mazius Display Extraitalic | titles | home `clamp(26px, 2.5vw, 40px)`, entry `clamp(34px, 3.6vw, 56px)`; line height 1.02 | SIL OFL 1.1 |
| Departure Mono | nav, labels, notes | nav 22/1, labels 11/1.2 | SIL OFL 1.1 |

Self-host all faces with `font-display: block`; preload the heavy word's face. Wait for `document.fonts.ready` before building marks. Place the heavy word so its letter edges, not its line box, meet the margin.

## Layout

- Desktop: each sheet `100svh`, min 640 px, max 1200 px, overflow hidden, `--pad` 40 px. All parts absolute.
- Home sheet: nav top left, the picture stage on the right (width 58%), the page mark standing over the picture, three titles on the left (width 38%), the heavy word along the bottom overlapping the foot of the picture.
- Light mode, desktop: the stage narrows to 44.5% and ends above the word, because no colour holds on both blue ink and paper. The page mark stands on paper beside it.
- Entry sheet: text column left (width 29%), a mark slot under the line, stage right (width 64%, aspect 1.6).
- Phone at 720 px and under, its own portrait design: `--pad` 16 px; nav, full-width stage at `47svh` (min 300 px), the word, then the titles. Each title row is at least 74 px tall with its own 96 x 150 px mark slot at the right.

## Motion

Springs: mass 1, substeps of at most 4 ms, frame time capped at 64 ms.

| Constant | k, c | Use |
|---|---|---|
| BOX_OUT | 210, 17 | box travels; about 10% overshoot |
| BOX_BACK | 60, 15.5 | box leaves |
| REV_OUT | 170, 15 | reveal opens; drying ink wets again |
| REV_BACK | 36, 12 | reveal closes; mark dries on release |
| FOLLOW | 420, 38 | reveal centre follows the pointer |
| GROW | 60, 10 | a mark grows; the overshoot swells the ink, the shape does not bounce |
| HAND | 60, 15.5 | the old mark dries when the next title takes over |

Holds: 120 ms, box 160 ms, touch 400 ms, scroll idle 350 ms. Reduced motion: 180 ms linear crossfade for the picture, 0.15 s opacity for box and marks. No frame runs when nothing moves. Back at rest within about 1.7 s.

## Signature move

Machine type against hand ink. Each title owns a mark that grows in ink beside it while the title is in use and dries away when it is not.

- The mark is computed from the letters, so a reader can check it: one vertical stem; letters in reading order from top to bottom; each letter gives one mirrored pair of limbs (vowel: tendril, consonant: thorned branch, digit: a loop on the stem); the angle is `28 + (index / 25) * 124` degrees, so "a" leaves at 28 and "z" at 152. The first consonant of each word of three or more letters gives a long blade.
- Seed the hand from a hash of word and position, so the same word draws the same limbs in every title, and the two halves differ slightly.
- Render as ink, never as a vector: centre lines stamped into a density field, strokes pool where they meet, hairlines break like a dry pen, toner dust, and a near 1-bit threshold with grain.
- Pictures: 8 x 8 Bayer, cell 2 CSS px, reveal of the true pixels in a circle of radius `min(120px, 0.26 * short side, sqrt(0.035 * viewport area / pi))`.

## Bans

- A Bezier outline, a uniform stroke, an exact mirror copy, or four-point sparkle stars in a mark.
- Large or frequent ink drops; keep them rare and small.
- `text-stroke`, `text-shadow` or `filter` on any type.
- Blue text on a blue picture, or black on blue (2.29:1).
- Titles of 30 or more letters.
- More than one accent.

## Checks

- Layout: `L3` (no sideways scroll), `L5` (ink on the blue ground holds 4.5:1), `L6` with `--words 25` (first screen holds the picture and at most 25 words).
- Floor: `F27` (still at rest), `F28` (marks and reveal back within 2 s), `F22` (no stroke or filter on type), `F24` (one strong colour), `F26` (two modes, no flash), `F30` (reduced motion), `F32` (the subject's own pictures), `F33` (font licenses).
