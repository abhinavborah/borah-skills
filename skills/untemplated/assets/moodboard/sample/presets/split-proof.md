---
id: split-proof
name: Split proof
modes: [persuade]
fits: A subject that changes something you can show before and after.
does_not_fit: A subject with no before state, or a page that must not name a bad example.
origin: Sample direction for the moodboard template, drawn for the skill's own home page.
---

# Split proof

## Look in one line

A proof print split in two: the templated page on the left in halftone, the same content made right on the right.

## Tokens

```css
:root {
  --paper: #FFFFFF; --ink: #0E0E0E; --dim: #555555; --accent: #1F4FD1; --hair: #0E0E0E;
}
:root[data-mode="dark"] {
  --paper: #0F1012; --ink: #ECECEC; --dim: #9A9A9A; --accent: #7C9BFF; --hair: #ECECEC;
}
```

## Type

- Display: Helvetica Neue Bold on macOS; a free neo-grotesk under the OFL elsewhere. Headline 54 px.
- Mono: Courier New or the system mono. Captions, 15 to 16 px.

## Layout

Two equal halves at 1440 with one hairline between them; both halves end on the same line. Phone: the after half first, the before half below as a small print.

## Motion

None at rest. Dragging the line moves the split; on release it eases back to the middle.

## Signature move

The split line: drag it to compare the two pages at one point.

## Bans

- No real third-party page as the before half.
- No red and green for bad and good.
- No arrows between the halves.

## Checks

- Floor: every rule; review that the before half is drawn, not copied.
- Layout: L2 first (the halves must end together), then L1 to L6 at 1440 and 390.
