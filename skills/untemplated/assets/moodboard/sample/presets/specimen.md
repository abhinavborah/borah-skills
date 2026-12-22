---
id: specimen
name: Specimen
modes: [persuade, read]
fits: A subject with one strong name and a list it can show in full.
does_not_fit: Long names, many sections, or readers who need pictures first.
origin: Sample direction for the moodboard template, drawn for the skill's own home page.
---

# Specimen

## Look in one line

A type specimen: one condensed word across the full width, the twelve rules below in mono, dark first.

## Tokens

```css
:root {
  --paper: #F1EFE8; --ink: #141614; --dim: #5E615D; --accent: #2F7A55; --hair: #C9C6BC;
}
:root[data-mode="dark"] {
  --paper: #111312; --ink: #E8E6DF; --dim: #8C8A83; --accent: #9FD3B5; --hair: #3A3D3B;
}
```

## Type

- Display: Avenir Next Condensed Bold on macOS; a free condensed grotesk under the OFL elsewhere. The name only, sized to the full width.
- Mono: Menlo or the system mono. The rules and labels, 15 px.

## Layout

The name fills the width above a hairline. Below it, the rules in two columns on the left and one printed picture on the right. Phone: the name breaks once, then the rules in one column.

## Motion

None at rest. The rule under the pointer turns accent and gets an underline.

## Signature move

Point at a rule and the picture on the right shows the page that keeps it.

## Bans

- No second display face.
- No letter animation on the name.
- No glow on the dark ground.

## Checks

- Floor: every rule; review type size at 390 first, the name must not overflow.
- Layout: L3 and L6 first, then L1 to L6 at 1440 and 390.
