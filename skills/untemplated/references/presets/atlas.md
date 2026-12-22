---
id: atlas
name: Atlas
modes: [persuade, experience]
fits: Few sections that map to parts of one strong picture with clear parts and space around them, in a quiet print-like voice.
does_not_fit: Many sections, a deep menu, a dense index on screen one, pictures without distinct parts, or a brand that needs more than ground, ink and one accent.
origin: The untemplated direction Atlas, built and reviewed as a personal home page specimen in November 2026.
---

# Atlas

## Look in one line

One page set as a plate of an anatomy atlas: a strong picture printed through a coarse 1-bit dither, a heavy condensed title standing behind it, and each navigation word tied to one part of the picture.

## Tokens

Light is the base. Dark is its own palette, not an inversion. Contrast is against the ground of the same mode.

```css
:root {
  --paper: #E8E5DE;  /* ground, and the fill of the figure's silhouette */
  --ink: #111111;    /* type, the print, box corners; 15.0:1 */
  --accent: #B5341F; /* leader line and its end dot only; 4.8:1 */
  --dim: #5F5A50;    /* credits, part names, the switch side not in use; 5.5:1 */
  --name: var(--ink);
  --gain: 1.3;       /* how heavily the print inks the picture at rest */
  --hair: 1.25px;    /* leader line width */
  --box: 26%;        /* ink share in the tracking box hairline, via color-mix */
}
:root[data-mode="dark"] {
  --paper: #0C0B0A;
  --ink: #E4E0D6;    /* 14.9:1 */
  --accent: #EC5B3D; /* the light red reads brown on black; 5.7:1 */
  --dim: #A39E92;    /* 7.4:1 */
  --name: #BDB9AF;   /* the title steps back so the figure in front is brighter; 10.0:1 */
  --gain: 1.0;       /* lit dots bloom on black, so print lighter */
  --box: 40%;
}
```

Choose the mode in a head script before the stylesheet: a stored choice wins, else `prefers-color-scheme`. Repeat the dark values under `@media (prefers-color-scheme: dark)` for a page with no script.

## Type

| Face | Role | Size | License |
|---|---|---|---|
| Archivo (variable, width 62 to 125) | the title only, capitals, weight 900 | wide: about 205 px at 1440 x 900, width 68%, line height 0.74, tracking -0.012em; phone: `min(27vw, 22svh)`, width 62% | SIL OFL 1.1 |
| Xanh Mono, regular and italic | margin words, headline, motto, facts, body | words 34 px; headline 54/1.04; body 20/1.3; phone words `max(22px, 5.8% of plate width)`, headline 32 px | SIL OFL 1.1 |
| Departure Mono | switches, readouts, part names, credits | 11 px only (its grid), tracking 0.03 to 0.04em | SIL OFL 1.1 |

Xanh Mono is never under 20 px. Text under 20 px is Departure Mono at 11 px. Subset the title face to its letters, preload it, and use `font-display: block` so the title never swaps. A second-script line (for example Bengali script) takes its own face, subset with `unicode-range`.

## Layout

- Wide form: margin 64 px. Hero `height: 100svh; min-height: 560px`. Plate height `min(100svh - 40px, (100vw - 480px) * 1.3)`, width from the picture's aspect, centred both ways.
- The title spans the window behind the plate. Stack order: title 1, plate 2, leader lines 3, words 4. The picture's silhouette is painted in `--paper`, so parts of the figure cut the letters and the letters show through open space.
- Words stand 15% of the plate width outside it, level with their part, so each leader is one level run.
- Motto and any second-script line sit lower left, width `min(340px, side room)`.
- Entry page: grid `minmax(0, 1fr) minmax(0, 480px) minmax(0, 240px)`, column gap 56 px: text, picture, facts placed level with their part.
- Phone, the sheet: `@media (max-width: 1000px), (max-aspect-ratio: 13/10)`. A separate composition: title stacked on two lines above the plate, the plate's lower edge 34 px below the fold, words placed inside empty parts of the plate. Entry is one column with a fixed 72 px fact slot so nothing jumps.

## Motion

Two springs per moving thing: mass 1, semi-implicit Euler in 4 ms substeps, frame time capped at 64 ms.

| Thing | Out (k, c) | Back (k, c) |
|---|---|---|
| Lens radius | 170, 15 (one overshoot, about 11%) | 36, 12 (critically damped) |
| Lens centre | 420, 38 | 420, 38 |
| Leader line, dot, box | 210, 17 | 60, 15.5; 190, 27.6 when the pointer moves on inside the plate |

Opacity is linear, never springy: box in 0.12 s, out 0.4 s. Holds: lens 120 ms after leave, box 160 ms, 600 ms after a tap or the last scroll. The frame loop stops when every spring is still. Back at rest about 1.5 s after the pointer leaves. Reduced motion: crossfades only.

## Signature move

Ask about a part (pointer, focus, tap or a scroll band at 40% of the screen) and three things answer together, one of each:

1. The print resolves to the true picture inside one lens. The lens edge dissolves along the dither cells. Radius `min(120px, 0.3 * short side of plate, sqrt(0.035 * viewport area / pi))`.
2. One accent hairline grows from the word to the part and ends in a dot.
3. One tracking box snaps to what a click would follow, with a readout of real file data (at most three tokens).

Print: 8 x 8 ordered (Bayer) dither, one texture sample per cell, cell a whole number of device pixels and at least 2. Output is strictly `--ink` and `--paper`. Fallbacks in order: WebGL2, canvas 2D printed once per size, plain image.

## Bans

- Accent on anything but the leader line and its dot. No accent type, no accent box.
- Stroke, shadow or halo on the title. Hide the picture behind it with the silhouette knockout instead.
- More than 25 words on the first screen.
- A frame requested at rest, or a box visible at rest.
- More than one lens at a time.
- A title in two families, sizes or widths.
- Colour on the page at rest. The only other colour is the true photo inside the lens.
- A picture without distinct parts, or a font without a cleared license.

## Checks

- Layout: `L3` (no sideways scroll at any width), `L5` (body contrast), `L6` with `--words 25` (first screen holds a picture and at most 25 words).
- Floor: `F27` (still at rest), `F28` (one local pointer effect, back within 2 s), `F17` (no box at rest), `F21` and `F22` (title in one family, no stroke), `F26` (two modes, no flash), `F30` (reduced motion), `F32` (real picture), `F33` (font licenses).
