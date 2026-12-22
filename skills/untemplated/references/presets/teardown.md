---
id: teardown
name: Teardown
modes: [persuade, experience]
fits: One real object with fine, legible detail, a source picture of about 2,000 px or more on the long side, and a short true phrase for each part.
does_not_fit: A page without one hero object, a low-resolution source, a text-led page, or a design that must show the whole picture in colour at once.
origin: The untemplated direction Teardown, built and reviewed as a personal home page specimen in November 2026.
---

# Teardown

## Look in one line

One real object, cut out and printed large as a 1-bit dither in one ink on one ground, running off the sheet, with the words in one small block beside it and nothing boxed or coloured at rest.

## Tokens

Exactly three colours per mode (ground, ink, accent), plus two print cell colours. Light is the base.

```css
:root {
  --paper: #EAEAEA;             /* ground, studio grey; also the tag text */
  --ink: #0C0C0D;               /* title, sentences, nav; 16.3:1 */
  --red: #C22921;               /* box ticks, tag plate, notes, focus outline; 4.8:1 */
  --hair: rgb(194 41 33 / .4);  /* 1 px box outline, as box-shadow */
  --cell-dark: #0C0C0D;         /* print cell where the picture is dark */
  --cell-light: #EAEAEA;        /* print cell where the picture is light */
  --pad: 48px;                  /* side margin; 16px at 720px and under */
}
:root[data-mode="dark"] {
  --paper: #0C0C0D;
  --ink: #EAEAEA;
  --red: #FF4B33;               /* the light red is 3.4:1 on black; this is 5.9:1 */
  --hair: rgb(255 75 51 / .55); /* a thin red line loses more on black */
  --cell-dark: #0C0C0D;
  --cell-light: #C9C9CE;        /* one step under ink, so the title stays brightest; 11.9:1 */
}
```

Keep the cell tokens as six-digit hex if a script parses them.

## Type

| Face | Role | Size | License |
|---|---|---|---|
| Archivo, weight 900 | the title and project titles only | title fitted to the clean column (about 77 px at 1440), line height 0.82, -0.035em; project title `7.25vw`, line height 0.8; phone `23.2vw` and `14.6vw` | SIL OFL 1.1 |
| Departure Mono | nav, sentences, tag, notes | 22/1.2 body and tag; 11/1.3 notes | SIL OFL 1.1 |

Two faces only. Departure Mono only at 11 and 22 px. Both lines of the title in one family, size, weight, width and colour. The link under the title has a 1 px underline at a 5 px offset.

## Layout

- Desktop at 960 px and up: object width `--w: min(86.8vw, 150vh)`, left edge `calc(102.8vw - var(--w))`, so it always runs off the right and lower edges. The `150vh` term keeps the object's key detail on the first screen at common laptop sizes.
- The words stand in one absolute block at the top left, in the clean column beside the object: title, a note (22 px gap), a linked sentence (11 px gap). Nav is three words and the mode switch, flush right.
- Project sheet: padding `150px 0 160px`, title in one line, the screenshot `width: calc(100vw - 2 * var(--pad))`.
- Middle widths 721 to 959 px: object `min(112vw, 150vh)`, centred on its key part; the words block sits above the object and the title runs in one line.
- Phone at 720 px and under, a separate column: `--pad` 16 px, title in two lines, then the object at `150vw` so its key part fills the width and the rest runs off both sides. A wide screenshot runs at `176vw` so its most useful half is on the sheet.
- `overflow-x: clip` on `html`, `body` and each sheet; the box lives in a page-size layer that clips.

## Motion

One spring class: mass 1, 4 ms substeps, frame time capped at 34 ms.

| Constant | k, c | Use |
|---|---|---|
| OUT | 210, 17 | box geometry, enlargement, opacity and tag on the way out; about 10% overshoot |
| BACK | 60, 15.5 | opacity and tag leaving |
| P_OUT | 170, 15 | resolve opening |
| P_BACK | 18, 8.5 | print healing over, slow enough to read the three steps |

Holds: 160 ms before a leave is acted on, 2200 ms after a touch. On leave the box keeps its place and shrinks 6% as it fades. The loop stops when every spring is still. Back at rest within about 1.3 s.

## Signature move

One box for the page snaps to a named part of the object and works as a loupe. Inside it the print refines in three steps (2, 1.5 and 0.5 CSS px cells), dissolves into the true photo, and enlarges a small part until one line of its detail can be read. A tag on the box names the part in the subject's own words (at most 25 characters, 4 words).

- Cut-out: lift the object from the subject's photo with a subject mask; pixels inside the mask stay unedited.
- Print: 8 x 8 Bayer, cell 2 CSS px times DPR capped at 2, with a local contrast term so keys and text lines survive on a black object. Tone per object and per mode.
- Light prints the dark cells; dark lights the light cells. Neither is a negative of the other.
- During any change every print pixel stays ink or ground.
- Nearest-part radius: 110 px for a pointer, 80 px for a tap. Parts are fractional rectangles on the figure.
- Fallbacks: WebGL2, canvas 2D with a crossfade, a prebuilt 1-bit PNG per mode.

## Bans

- More than one object per sheet, or an object that fits inside the sheet.
- A frame, card, desk or scene around the object.
- Colour at rest. Colour appears only inside the box.
- The accent on anything but box, tag and notes.
- Stroke, shadow or filter on text; keep large type off the picture instead.
- The title crossing a drawn pixel of the object.
- An inverted picture for dark mode.
- A source under about 2,000 px on the long side.

## Checks

- Layout: `L3` (no sideways scroll at any width), `L5` (body and tag contrast in both modes), `L6` with `--words 25` (first screen holds the object and at most 25 words).
- Floor: `F27` (still at rest, 0 frames idle), `F28` (one box, back within 2 s), `F17` (nothing boxed at rest), `F21` and `F22` (title in one family, off the picture), `F26` (two modes, no flash), `F30` (reduced motion), `F32` (the subject's own object), `F33` (font licenses).
