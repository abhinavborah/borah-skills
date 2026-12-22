---
id: sheet
name: Sheet
modes: [persuade, experience]
fits: Few strong photos, short copy, one or two display words per sheet, and items that can each be a poster.
does_not_fit: Long lists, dense text, many items per screen, dark screenshots (they print as a block), or long names in the tall voice.
origin: The untemplated direction Sheet, built and reviewed as a personal home page specimen in November 2026.
---

# Sheet

## Look in one line

Each screen is one portrait poster in two inks: one ink carries every word and hairline, the other carries the picture only, and a ring opens on a picture to show its true colour.

## Tokens

Six colours per mode. Dark is the base ("slate"). The picture ink is chosen again per mode, never inverted: the photo stays a positive.

```css
:root {
  --wall: #0d0d0e;       /* behind the sheets; the gap between sheets on a phone */
  --ground: #57585d;     /* the sheet; words on it 5.73:1 */
  --word: #e8e7e3;       /* ink 1: every word, the ring, the box, the tab plate */
  --print: #0b0b0c;      /* ink 2: picture dots only; on ground 2.77:1 */
  --tab-text: #1a1a1c;   /* text on the tab plate */
  --veil: #000000;       /* the lens photo under a display word mixes toward this */
  --grain-blend: soft-light;
  --grain: .5;
}
:root[data-mode="light"] {
  --wall: #8b8c92;       /* mid grey, so a pale sheet keeps its edge */
  --ground: #e8e7e3;     /* words on it 15.90:1 */
  --word: #0b0b0c;
  --print: #8b8c92;      /* on ground 2.71:1 */
  --tab-text: #e8e7e3;
  --veil: #ffffff;
  --grain-blend: multiply;
  --grain: .22;
}
```

Keep words on print at 5.7:1 or better and print on ground near 2.7:1 in every mode. The wall takes the tone of the picture ink. A tested alternative palette from Gruvbox uses dark3 `#665c54` as the dark sheet (the usual `#282828` prints no picture) with `#fbf1c7` words, and `#fbf1c7` sheet with `#1d2021` words in light; it uses no Gruvbox accent.

## Type

One family for every word: Archivo, variable, weight 100 to 900, width 62% to 125%, preloaded. License: SIL OFL 1.1.

| Voice | Setting | Desktop | Phone (600 px and under) |
|---|---|---|---|
| Nav | 700, capitals, -0.01em | `clamp(14px, 2.2cqw, 17px)` | 14 px |
| Line | 700, lower case, -0.035em | `clamp(18px, 3.5cqw, 28px)` | 21 px |
| Title | 700, capitals, -0.04em, line height 0.98 | `clamp(16px, 2.95cqw, 24px)` | 16 px |
| Wide display | 900 at width 125%, names the sheet | fills the measure | fills the measure |
| Tall display | 900 at width 62%, the one monument word | fills its box | fills its box |

No type under 14 px. Each display word is an inline SVG `<text>` with `textLength` and `lengthAdjust="spacingAndGlyphs"`, so it stays real text and fills the measure with no script. A display voice sets one word, never a sentence.

## Layout

- The unit is the sheet: `section.sheet` with `container-type: size`, `overflow: hidden`, `isolation: isolate`. Everything inside is placed in `cqw` and `cqh`, so a sheet is one fixed composition at any size.
- Wall above 600 px: sheet height `--sh: min(max(560px, 100svh - 48px), (100vw - 48px) / .75)`; grid `repeat(auto-fit, calc(var(--sh) * .75))`, centred, gap 24 px, padding 24 px. Sheets keep 3:4.
- Phone at 600 px and under: a sheet is the screen, `height: max(640px, 100svh)`, full width, 6 px between sheets, gutter 16 px. A taller format with its own crops, not the 3:4 sheet shrunk.
- Two structures from one kit: A "figure" (nav top, wide word near the top, picture 14.6 to 90 cqh, tall word over its lower half, one line at the foot) and B "object" (title top, tall word near the top, picture from 33 cqh bleeding off the foot, wide word at the foot). Side inset 4 cqw.
- Stack: picture 1, display words 4, nav and lines 5, grain 9, box layer 20.

## Motion

Springs: mass 1, substeps of at most 4 ms, one loop that stops when every part is still.

| Constant | k, c | Use |
|---|---|---|
| OUT | 170, 15 | lens opens; about 10% overshoot |
| OUT_PHONE | 170, 18 | lens opens on a phone; about 5% overshoot |
| BACK | 48, 13.9 | lens closes in place, no bounce |
| FOLLOW | 420, 38 | ring follows the pointer |
| FAST | 300, 34.6 | a displaced lens closes fast, so two discs never add up |
| BOX | 210, 17 | box travels |

Holds: 120 ms before the lens closes, 2200 ms after a touch. Box in CSS: on `opacity .09s linear`; off `opacity .42s` and `transform .5s` from `scale(.94)`. Back at rest within about 1.4 s.

## Signature move

At rest nothing marks a picture. When the pointer, a finger or keyboard focus enters it, a 1 px hairline ring in `--word` opens there (2 px on focus) and the print resolves inside the ring into the true photo in its true colours, the only colour on the page.

- Print: 8 x 8 Bayer, 1 bit, cell 3 CSS px. Each cell is `--print` or bare `--ground`. Per picture: crop anchor, tone, sharpness, edge fade, and the subject point for desktop and phone.
- The lens mask runs from 0.72 r to r and breaks along the cells.
- Where a display word crosses the picture, the photo inside the lens is veiled half way toward `--veil`.
- Grain: one static 220 px `feTurbulence` tile over the sheet, never animated.

## Bans

- An accent colour. Colour appears only inside the ring.
- A negative print; the picture ink is chosen per mode, never inverted.
- A sentence in a display voice.
- Type under 14 px.
- Animated grain.
- Dark screenshots without a tone test.
- Another person's face or name in a frame.

## Checks

- Layout: `L3` (no sideways scroll; sheet height is capped by width), `L5` (words on ground and on print), `L6` with `--words 25` (first sheet holds a picture and at most 25 words).
- Floor: `F27` (still at rest; grain never moves), `F28` (one ring, back within 2 s), `F23` (words on ground and print), `F26` (two modes, no flash), `F30` (reduced motion), `F32` (the subject's own photos), `F33` (font license).
