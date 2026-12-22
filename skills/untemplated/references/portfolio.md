# The portfolio look

Use only when the brief asks for "the portfolio look". It emulates one finished page that joins two presets: screen one is `presets/frames.md`, screen two is `presets/atlas.md`. Read both for print, springs and bans. This file holds only what the joined page changes: its faces, tokens, layout and moves. Look only: never a person's name, photos, greeting, copy or link words. The subject's own content fills it.

## Layout

- Screen one: the title on two lines beside a three by three contact sheet of the subject's own pictures (16:9 details, date order). One subtitle line fixed where a film subtitle sits, the subject's own sentence, at most 12 words.
- Screen two: one public-domain plate (a figure with distinct parts) with the link words placed on its parts. The title travels from screen one into the gap of the plate on scroll, with motion on only.
- Then a credit line for the plate, with source and license.
- Margin 40 px (25 px phone); frame gap 6 px (5 px phone); column gap 28 px.

## Faces

| Role | Face | Use |
|---|---|---|
| Title | Redaction 35, weight 400, lower case | one family on both screens; subset to the title's glyphs, inlined in the stylesheet so the page is right before fonts load |
| Words on the plate | Xanh Mono | the link words |
| Running text, subtitle | Archivo (variable width and weight) | subtitle 19 px (30 px desktop wide) |
| Labels, readouts, the llms side | Departure Mono | at 11 or 22 px only (its grid) |
| Bengali-script text, if any | Anek Bangla | |

All five are SIL OFL; ship each license file beside its font.

## Tokens

| Token | Dark | Light | Role |
|---|---|---|---|
| `--ground` | `#0b0b0c` | `#ece9e2` | page, subtitle plate |
| `--silver` | `#d9d6ce` | `#111112` | title, words, the plate's printed dot |
| `--dim` | `#98958d` | `#5f5c56` | side not in use, source line, credit |
| `--sub` | `#f4d21f` | `#c22d0b` | the one accent: subtitle, gate, leader line and dot |
| `--hi`, `--lo` | `#d9d6ce`, `#0b0b0c` | `#ece9e2`, `#111112` | the print of the frames |
| `--gain` | 1.0 | 1.3 | plate print weight at rest |

## Moves

- One gate (four corner ticks and a hairline) is the page's only tracker; the frame in it turns true, its print breaking away cell by cell from the entry point, and the subtitle changes with it. The subtitle is the only text answer.
- On the plate: a lens follows the pointer and resolves the print; one accent leader line grows from a word to its part and ends in a dot.
- Two springs as in `grammar.md`. Reduced motion: no travel, no library loaded, the plate centred on screen two, crossfades only.
- Two switches with one grammar, full ink and an underline for the state in use: a drawn sun and moon for the mode, and "human" and "llms" for a plain-text side built from the site's real `llms.txt` in Departure Mono.

## Motion budget

If you emulate the title travel with a scroll library, measure idle frames with motion on: some scroll libraries keep their own loop at rest. Stop it when the travel is idle, or report it.
