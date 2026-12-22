# The project design file

Every project gets one design file, `DESIGN.md` at the repo root. The app, the README, decks, PDFs and videos all read their tokens, faces, colour and image style from it. Change a value here first, then in the surfaces. The floor (floor.md, F1 to F39) applies to every surface and is not copied into this file.

Write it when the direction is chosen: a preset, a combination of presets, or a new direction from a moodboard. Record only values that are decided. A value still open is a visible `TODO(owner): ...`.

## Template

````markdown
---
type: Design System
title: <Project> design file
updated: <YYYY-MM-DD>
---

# <Project> design

## Direction
- Source: one of `preset <id>`, `combination <id> + <id>` (say which part comes from each), or `new direction <name>` (moodboard file, date, the option picked, preset file `./<id>.md` saved next to this file).
- Look in one line: <what a visitor sees first, and why it fits the subject>
- Modes: <persuade, operate, read or experience>
- Signature move: <the one idea that carries the page>
- Image style: <what pictures are, how they are treated, where they come from>

## Tokens
```css
:root, [data-mode="light"] {
  --ground: ; --ink: ; --dim: ; --accent: ; --line: ;
}
[data-mode="dark"] {
  --ground: ; --ink: ; --dim: ; --accent: ; --line: ;
}
```
- Accent use: <the one strong colour, and the only places it appears>
- Space and shape: <spacing scale, radius, hairline width>
- Contrast: <ink, dim and accent against ground, both modes, measured>

## Type
| Role | Face | Size and line height | License and file |
|---|---|---|---|
| Display | | | |
| Text | | | |
| Label | | | |

## Layout
- Content width and grid: <columns, gutters, how the page fills 1440 px>
- First screen: <the picture, the headline, the word count>
- Phone: <what the 390 px first screen holds, and how hover becomes tap>

## Motion
- Answers: <durations or spring values, and what moves>
- At rest: <what is still, and any loop kept on purpose with its reason>
- Reduced motion: <what replaces travel>

## Bans
- <project bans beyond the floor, each with its reason>

## Surfaces
- App: <how the tokens, faces and accent load>
- README: <hero image, diagrams, light and dark>
- Deck: <slide size, faces, accent, key number, pictures>
- PDF: <faces embedded, footer and page number, links>
- Video: <first frame, footage, captions, colour>

## Checks
- <date>: <command or review>, <result>
````

## What each surface carries over

- **App:** all tokens as CSS custom properties, both faces self-hosted with their license files, the accent only where this file allows it.
- **README:** a hero picture of the real app in the project's colours and faces, with light and dark versions through `<picture>` and `prefers-color-scheme`. Diagrams drawn in ink and accent.
- **Deck:** ground, ink and accent from the tokens, the same display and text faces, one key number per slide in the accent, pictures in the image style.
- **PDF:** the same faces embedded (check that the license allows embedding), the same ground and ink, the accent in the same few places, sources as underlined links.
- **Video:** the palette and faces in every title, real screen recordings of the product, the image style for any still, the accent only on the key number.

A surface that cannot load a face or a token, such as a README on a code host, carries the design in its pictures: render them with the project's faces and colours.

## Example: a fictional seed library app

````markdown
---
type: Design System
title: Pennywort design file
updated: 2026-12-22
---

# Pennywort design

## Direction
- Source: new direction "Seed packet", moodboard of 2026-12-20, option B, preset file `./seed-packet.md`.
- Look in one line: a seed packet in the hand; a warm paper ground, one tomato red, and the real lending shelf as the first picture.
- Modes: operate, persuade
- Signature move: each seed is a packet card with its real photo, grow dates and the number of packets left set large.
- Image style: public domain botanical plates as two-tone prints in ink on ground, and real photos of returned seed packets; sources and licenses in `docs/design/images.md`.

## Tokens
```css
:root, [data-mode="light"] {
  --ground: #f6f1e7; --ink: #1d1b17; --dim: #6b6458; --accent: #b23a26; --line: rgb(29 27 23 / 0.16);
}
[data-mode="dark"] {
  --ground: #16140f; --ink: #efe9dc; --dim: #a39b8c; --accent: #e8735c; --line: rgb(239 233 220 / 0.18);
}
```
- Accent use: the packets-left number, the primary action, the focus ring. Nowhere else.
- Space and shape: 4 px base, steps 4, 8, 12, 16, 24, 40, 64; radius 6 px on controls, 0 on pictures; 1 px hairlines.
- Contrast: ink 15.3:1 and 15.2:1, dim 5.2:1 and 6.7:1, accent 5.3:1 and 6.2:1 (light, dark).

## Type
| Role | Face | Size and line height | License and file |
|---|---|---|---|
| Display | Fraunces 600, optical size on | 56/60, 32/36 on phone | SIL OFL 1.1, `fonts/fraunces/OFL.txt` |
| Text | Fraunces 400 | 18/28 | same file |
| Label | IBM Plex Mono 500 | 13/16 | SIL OFL 1.1, `fonts/plex-mono/LICENSE.txt` |

## Layout
- Content width and grid: 12 columns, 24 px gutters, 40 px margins; the shelf grid fills 1440 px with five packet cards per row.
- First screen: the headline "Borrow seeds, grow them, bring some back", the live shelf with six real packets, 31 words.
- Phone: headline, one packet card at full width, search. A tap opens the packet; there is no hover-only content.

## Motion
- Answers: packet card lifts 4 px in 160 ms on hover and focus; no motion on borrow and return, which happen often.
- At rest: nothing moves.
- Reduced motion: the lift becomes a 120 ms crossfade of the border colour.

## Bans
- No seed or plant icons beside headings: the photos already say "seeds".
- No growth charts with invented yields: the library has no yield data.

## Surfaces
- App: tokens in `src/styles/tokens.css` from this file; both faces self-hosted from `fonts/`.
- README: hero PNG of the shelf view, light and dark through `<picture>`; the architecture diagram in ink with the accent on the borrow path.
- Deck: 16:9, ground and ink, Fraunces titles, Plex Mono labels, one key number per slide in the accent (packets lent this season), botanical plates as prints.
- PDF: Fraunces and Plex Mono embedded, footer and page number on one fixed baseline, sources as underlined links.
- Video: first frame is the shelf on the paper ground, screen recordings of a real borrow, captions as WebVTT, accent on the packets-left number only.

## Checks
- 2026-12-22: `node check_layout.mjs http://localhost:3000 --widths 1440,390`, exit 0.
````
