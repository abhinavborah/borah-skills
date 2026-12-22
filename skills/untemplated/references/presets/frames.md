---
id: frames
name: Frames
modes: [persuade, experience]
fits: Eight or more real pictures by the subject, each with one large shape that survives a coarse print, and a short true sentence for each.
does_not_fit: One hero picture, pictures that must be seen large, white-ground figures, or lines over 12 words.
origin: The untemplated direction Frames, built and reviewed as a personal home page specimen in November 2026; half of the portfolio look.
---

# Frames

## Look in one line

One roll of the subject's own pictures printed as a 1-bit dither on a three by three contact sheet in date order, a title as tall as the sheet beside it, and one sentence on screen where a film subtitle sits.

## Tokens

Dark is the base ("the screening room"); light is "the light table". One ground, one ink, one accent per mode.

```css
:root {
  --ground: #0b0b0c;  /* page, subtitle plate */
  --silver: #d9d6ce;  /* title, nav, headline, current switch word; 13.6:1 */
  --dim: #98958d;     /* source line, facts line, the switch side not in use; 6.6:1 */
  --sub: #f4d21f;     /* the one accent: subtitle and gate only; 13.2:1 */
  --hi: #d9d6ce;      /* print: the printed dot */
  --lo: #0b0b0c;      /* print: the unprinted cell */
  --m: 40px;          /* page margin; 25px under 700px */
  --gap: 6px;         /* frame gap; 5px under 700px */
  --fw: 18.5vw;       /* largest frame width; 100vw under 700px */
  --t: 2px;           /* gate tick thickness */
  --l: 11px;          /* gate tick length */
}
:root[data-mode="light"] {
  --ground: #ece9e2;
  --silver: #111112;  /* 15.6:1 */
  --dim: #5f5c56;     /* 5.5:1 */
  --sub: #c22d0b;     /* grease-pencil red; yellow cannot carry text on paper; 4.7:1 */
  --hi: #ece9e2;      /* bright cells print in the paper colour */
  --lo: #111112;      /* dark cells print in ink, so each frame is a dense block */
}
```

The gate hairline is `color-mix(in srgb, var(--sub) 26%, transparent)`. Keep `--hi` and `--lo` as six-digit hex if a script parses them.

## Type

| Face | Role | Size | License |
|---|---|---|---|
| Redaction 35, weight 400 | the title, two lines set to one length; the entry headline | title sized so its ink equals the sheet height (about 197 and 267 px for the two lines at 1440 x 900); headline `clamp(34px, 4.1vw, 60px)`/1.02 | SIL OFL 1.1 |
| Archivo (variable weight and width) | nav and switch words at 500, 15 px; the subtitle at 500 | subtitle 30/1.2 desktop, 19/1.24 phone | SIL OFL 1.1 |
| Departure Mono | source line, facts line, plain-text side | 11/16 px; 22/33 or 16.5/25 for the plain-text side | SIL OFL 1.1 |

Subset the title face to the title's glyphs and inline it in the stylesheet with `font-display: block`, so the first paint is right. The stylesheet sets every title size; script only refits. Trim lines with `text-box: trim-both cap alphabetic` inside `@supports`. Never fake bold or stretch the title face. Contrast inside the title comes from size only.

## Layout

- Desktop at 900 px and up: grid `minmax(0, 1fr) auto`, column gap 28 px, `min-height: 100svh`, padding `64px var(--m) 176px`. Title in the left column, sheet `repeat(3, var(--fw))` on the right.
- The stylesheet sizes the frames so the title's ink height equals the sheet height. Title and sheet form one block.
- A frame is capped at 3.1% of the viewport area.
- Phone under 700 px, a separate stacked design: the title stands on the sheet at the sheet's width with a 9 px gap; frames fill the column (about 110 x 62 px). The sheet starts below the scroll band, so the first scroll plays every frame through the gate in order.
- The subtitle is `position: fixed` at the bottom, full width, centred, `max-width: 46em`, on a solid plate in `--ground` with a 64 px gradient above it. It never moves to the frame.
- Entry: same two columns on desktop: headline and an 11 px facts line left, a strip of three frames right.
- `main { overflow-x: clip }`; the gate layer clips.

## Motion

Springs: mass 1, 4 ms substeps, frame time capped at 64 ms.

| Constant | k, c | Use |
|---|---|---|
| OUT | 210, 17 | gate geometry toward a target; about 10% overshoot |
| BACK | 60, 15.5 | gate geometry after release |
| R_OUT | 120, 14 | a frame resolving |
| R_BACK | 40, 12.6 | a frame healing back to the print, slow |
| R_GIVE | 1600, 80 | a frame closing while another opens, fast |

Holds: gate 160 ms, frame 120 ms. On release the gate shrinks 6% and fades over 400 ms ease-out (in over 120 ms). The subtitle fades out in 90 ms, swaps text, and fades in over 160 ms. A tapped frame stays open 3.2 s on a phone. The loop runs only while a spring moves. Back at rest within about 1.2 s.

## Signature move

One gate for the page: four corner ticks and a hairline. The frame in the gate turns true, its print breaking away cell by cell from the point where the pointer came in, and the subtitle changes to the subject's line for that frame. Picture and sentence change together and return together.

- Print: 8 x 8 Bayer, cell 2 CSS px (1.5 under 700 px) times DPR capped at 2, with a local contrast term. The lattice is offset by page position, so the print is continuous across the sheet.
- Tone per frame and per mode (`data-tone`, `data-tone-light`). Line art on dark ground gets an inverted tone in light mode, but always resolves to the true picture.
- Fallbacks: WebGL2, canvas 2D with a crossfade, plain images in the same grid.

## Bans

- Film costume: sprocket holes, edge markings, frame numbers.
- A border, caption or number on a frame.
- Colour in a picture at rest.
- A subtitle that moves to the frame, or a subtitle line over 12 words.
- A resolve to an inverted picture.
- White-ground figures on the roll (they resolve as bright rectangles).
- A frame over 3.1% of the screen.
- Another person's face, name or screen in a crop.

## Checks

- Layout: `L3` (no sideways scroll), `L5` (subtitle and dim text contrast in both modes), `L6` with `--words 25` (first screen holds the sheet and at most 25 words).
- Floor: `F27` (still at rest), `F28` (one gate, back within 2 s), `F2` and `F17` (no frame numbers, nothing boxed at rest), `F21` (title in one family), `F26` (two modes, no flash), `F30` (reduced motion), `F32` (the subject's own pictures), `F33` (font licenses).
