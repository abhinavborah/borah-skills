---
id: cloud
name: Cloud
modes: [persuade, experience]
fits: One strong 3D object (a scan the subject made, or a public-domain scan), little copy, and a visitor on a GPU-capable browser.
does_not_fit: Text-heavy pages, many images per screen, a reader who needs the whole photo at once, or flat objects with no light and shade.
origin: The untemplated direction Cloud, built and reviewed as a personal home page specimen in November 2026.
---

# Cloud

## Look in one line

One scanned object drawn as a field of single points on a flat ground, a heavy wide grotesk for the title and a pixel mono for everything small; tone is density of points, never grey fill.

## Tokens

Three colours per mode (ground, point, accent), plus one quiet text colour and an accent for small text. Dark is the base. The shaders read `--ground` and `--point` from CSS at draw time, so a token change repaints the canvases.

```css
:root {
  --ground: #030304;       /* page, and the "off" value of every dither */
  --point: #f2f2f0;        /* points, title, headline, nav; 18.4:1 */
  --quiet: #8f8f8c;        /* pinned labels, quoted line, foot; 6.4:1 */
  --accent: #5b78ff;       /* tracking box ticks; hairline at 45% via color-mix; 5.5:1 */
  --accent-text: #a9b7ff;  /* box readout at 11 px; 10.7:1 */
}
:root[data-mode="light"] {
  --ground: #e7e8ea;       /* cool grey, a plot or viewport, not paper cream */
  --point: #0c0c0e;        /* 15.9:1 */
  --quiet: #56575b;        /* 5.9:1 */
  --accent: #2a46e6;       /* deeper blue than dark; 5.5:1 */
  --accent-text: #2a46e6;
}
```

Light mode is a second drawing (a stipple with a rim term), not an inversion of dark.

## Type

| Face | Role | Size | License |
|---|---|---|---|
| Archivo, weight 900 | title, lower case, two block lines | `clamp(120px, 11.8vw, 190px)`, line height 0.8, tracking -0.045em; phone `21.6vw` | SIL OFL 1.1 |
| Archivo, weight 900 | project headline | `clamp(34px, 3.5vw, 52px)`, line height 0.96, `text-wrap: balance`; phone 34 px | SIL OFL 1.1 |
| Departure Mono | body, labels, readout, nav, quoted line | 11/16 px base; nav and quote 22/28 px; phone body 13/20 px | SIL OFL 1.1 |

Preload both faces with `font-display: block`. Wait for `document.fonts.ready` before any measuring. A second-script line takes its own subset face with `unicode-range`.

## Layout

- Desktop over 900 px: hero `100svh`, min 620 px, gutter 40 px. The stage is a square of side `min(94svh, 60vw)`, centred at 64% across and 49% down, so the object stands right of centre and fills about 89% of the height.
- Title lower left (`left: gutter - 8px; bottom: 100px`). Nav top right, padded 10 px per link.
- Labels sit in empty corners of the stage with hairline leaders in `--quiet` at 0.55 opacity; each label is pushed back inside the page with an 8 px margin.
- Project screen: grid `6fr 5fr`, gap 56 px, `align-items: end`, padding 120 px top, 96 px bottom. Photo left, headline and one quoted line (max 30ch) lower right.
- Phone at 900 px and under, a separate composition: gutter 16 px, stage `min(112vw, 72svh)` so the object bleeds 6% past each edge, title below the stage overlapping its base by 34 px, nav links 52 px tall. The top of the project photo shows at the bottom of the first screen in place of a scroll cue.
- `body { overflow-x: clip }`; the tracking box lives in a page-size layer with `overflow: clip`.

## Motion

Damped springs, mass 1, 4 ms substeps, frame time capped at 50 ms. The loop stops when every spring rests.

| Constant | k, c | Use |
|---|---|---|
| OUT | 170, 15 | torch and reveal opening; about 11% overshoot |
| BACK | 36, 12 | torch and reveal closing; poster to points handover |
| FOLLOW | 420, 38 | circle position following the pointer |
| BOX_OUT | 210, 17 | box position and size, both ways |
| BOX_BACK | 60, 15.5 | box opacity out |

Hold 120 ms before a reveal closes; box hides after 160 ms. Poster fade 500 ms linear. No CSS easing curves. Back at rest about 1.7 s after the pointer leaves. The object turns only with scroll (yaw `-7 + 21 * t` degrees over the hero), never on its own.

## Signature move

The torch. Under the pointer the cloud gains points (never loses any) inside a small circle, radius about 0.04 of the viewport. On a photo the same gesture opens a hole in the point dither to the true colour photo.

- Points: up to 300,000 from a binary STL, sampled on the visible surface; 90,000 for a stage under 600 CSS px. Load in chunks so any prefix is an even subsample.
- Tone to density: lit side dense, shadow side empty. A point is 1 CSS px.
- First paint is a 1-bit PNG poster of the stage per layout and mode, drawn pixelated. It stays when WebGL2 is missing.
- Under the title the renderer removes points inside one ellipse around the title, so no stroke is needed.

## Bans

- Grey fill for tone. Tone is density of points only.
- Stroke, text shadow, outline or blend mode on the title.
- The accent at rest. It exists only while the visitor interacts.
- Auto-rotation or orbit control.
- A reveal larger than 5% of the viewport.
- A scan without a public-domain or CC0 license, or a project photo that shows another person, name or handle.

## Checks

- Layout: `L3` (no sideways scroll), `L5` (body contrast, also for 11 px labels), `L6` with `--words 25` (first screen holds the object and at most 25 words).
- Floor: `F27` (still at rest, 0 frames in a 2 s idle window), `F28` (torch local, back within 2 s), `F31` (poster on first paint), `F22` (no stroke on the title), `F26` (two modes, no flash), `F30` (reduced motion), `F32` (scan license), `F33` (font licenses).
