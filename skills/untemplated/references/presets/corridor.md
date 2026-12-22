---
id: corridor
name: Corridor
modes: [persuade, experience]
fits: A subject that owns a true, structured data set (a vocabulary, a log, a model) that can be drawn mark by mark, and wants one quiet, exact interaction.
does_not_fit: Content with no underlying data, many images, a brand that needs colour, or a feed; the picture redraws on every resize, so it suits one hero.
origin: The untemplated direction Corridor, built and reviewed as a personal home page specimen in November 2026.
---

# Corridor

## Look in one line

A dark-first first screen: a dotted corridor in one-point perspective where every mark is a fact from a true data set, with large display words above it.

## Tokens

Dark is the base. Light is its own design. The `*-rgb` twins let canvas code build `rgba()` strings. The gains are line strengths the canvas reads.

```css
:root {
  --ground: #060607; --ground-rgb: 6, 6, 7;     /* cool near-black; dither "off" */
  --ink: #e9ecee; --ink-rgb: 233, 236, 238;     /* all type, marks, lines; 17.07:1 */
  --dim: #8d949b;                               /* labels, unit notes; 6.60:1 */
  --blue: #3f6bff; --blue-rgb: 63, 107, 255;    /* the one accent, never text; 4.59:1 */
  --gain: 1;         /* long hairlines */
  --gain-mark: 1;    /* floor marks */
  --gain-thread: 1;  /* threads */
}
:root[data-mode="light"] {
  --ground: #eef0f1; --ground-rgb: 238, 240, 241;  /* cool paper, not white, not cream */
  --ink: #0c0d0e; --ink-rgb: 12, 13, 14;           /* 17.02:1 */
  --dim: #5a6066;                                  /* 5.57:1 */
  --blue: #1f3bff; --blue-rgb: 31, 59, 255;        /* 5.87:1 */
  --gain: 1.6;       /* a dark hairline on paper reads thinner */
  --gain-mark: 1.1;
  --gain-thread: 0.6; /* dense faint ink clots on paper */
}
```

## Type

| Face | Role | Size | License |
|---|---|---|---|
| A display face with a width axis (specimen: Anek Bangla 700) | the subject's own large words, the ones the data cuts | `clamp(56px, min(7.3vw, 11.2vh), 132px)`, line height 1.12; phone `14vw`, width 82% | SIL OFL 1.1 (Anek Bangla) |
| Archivo, weight 900 | wordmark, project headline | wordmark 40 px, tracking -0.015em; headline `clamp(38px, 6.2vw, 92px)`/0.97, `max-width: 13em`; phone 28 and 38 px | SIL OFL 1.1 |
| Departure Mono | nav, gloss, ids, labels, values, captions | 22/1.3 reading size; 11 px only for the box readout | SIL OFL 1.1 |

Departure Mono is set at 11 or 22 px, never between. Preload the display face with `font-display: block`. Subset by hand when a script splits vowels into parts the shaper needs.

## Layout

- Desktop: edge 64 px, hero `100svh`, min 640 px. Header row in normal flow: wordmark and role line left, nav right. Display words below, then the gloss. Nothing is placed by a fixed y.
- The corridor starts 26 px below the gloss and fills the rest: 64 columns, ceiling at 0.86 of eye height, vanishing point at 62% of the width, floor 70% of the window width so both walls show, row depth 0.032.
- Project entry: grid `minmax(0, 620px) 352px`, column gap 72 px, headline across both columns. Results are rows of 4 px dashes, one mark per unit, the last mark cut to the fraction.
- Phone under 700 px, a separate design: edge 20 px, 40 columns, vanishing point centred, floor to both edges, row depth 0.02. Entry is one column.
- Up to 880 px the nav takes its own row; up to 1099 px the entry is one column.

## Motion

Two springs per motion: lively out, critically damped back. Mass 1, 4 ms substeps, frame time capped at 1/30 s.

| Constant | k, c | Use |
|---|---|---|
| BOX_OUT | 210, 17 | box travels; about 10% overshoot |
| BOX_BACK | 60, 15.5 | box leaves |
| CUT_OUT, reveal OUT | 170, 15 | a word parts; reveal radius opens |
| CUT_BACK, reveal BACK | 36, 12.2 | pieces close, reveal closes |
| FOLLOW | 420, 38 | reveal centre follows the pointer |

Holds: 140 ms for box and cut, 120 ms for the reveal, 2200 ms after a touch. Scroll band at 0.4 of the screen. Back at rest within about 1.7 s. Reduced motion: full state at about 260 ms, gone about 310 ms after leave.

## Signature move

Point at a word and it is cut where the data cuts it (for a tokenizer, its token boundaries). The pieces part, the id of the piece under the pointer appears, and dotted leaders run down to the floor marks they stand for.

- Map each data field to one mark property, and keep the mapping in the source. A build check rebuilds the picture data from the source and fails on any difference.
- More marks always mean more of the thing counted. Fog always fades toward the ground.
- Two canvas layers: the still picture, drawn once per resize, and a highlight layer used only while a word moves.
- Cut words with clipped full copies, so complex-script shaping stays intact.
- A `destination-out` cut under type keeps every line off the letters.
- With script off, show a still of the corridor as a CSS mask over `--ink`.

## Bans

- Random numbers, noise, seeds or simulation in the picture. The same data always gives the same picture.
- The accent as text colour.
- A mark that does not stand for a fact in the data.
- A line that crosses a letter.
- Stroke, shadow or filter on type.
- A feed or many images; one hero only.

## Checks

- Layout: `L3` (no sideways scroll), `L5` (body contrast in both modes), `L6` with `--words 25` (first screen holds the picture and at most 25 words), `L1` on the project entry.
- Floor: `F1` (every mark traced to the data), `F27` (still at rest), `F28` (cut stays local, back within 2 s), `F22` (no stroke on type), `F26` (two modes, no flash), `F30` (reduced motion), `F33` (font licenses).
