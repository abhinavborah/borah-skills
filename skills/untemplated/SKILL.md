---
name: untemplated
description: "Design and build web pages that do not look templated or AI-generated, by one strict grammar: real content, a still page at rest, one local answer to interaction, printed pictures that turn true on request, two designed modes and a phone design of its own. Four jobs: build a page, combine design directions, design templates (post, list, about), and check a page against measured limits. Offers seven named directions (Atlas, Cloud, Corridor, Frames, Sheet, Sigil sheet, Teardown) as optional starting points. Use when someone wants a home page, portfolio, personal site, landing page, blog template or redesign that must not look like a template, asks to combine design directions, or asks to check a page for AI-page tells, busy motion, contrast, phone overflow or a page that never rests. Plain HTML, CSS and JS."
---

# Untemplated

A page that a person made for one subject: real things, printed plainly, that answer one at a time when asked and then go still.

## The one idea

**Every element is real, the page is still at rest, and each interaction answers inside one component and then returns to rest.**

Five ways it fails:

- **Template.** A hero, three equal cards, a footer. Inter on slate, a gradient blob, a centred headline over a dark mesh. Any page that would fit another subject after a name swap.
- **Busy.** A field that follows the pointer everywhere, tickers, counters, a loop that never stops, a hover that changes a third of the screen and stays changed.
- **Fake.** Lorem ipsum, made-up numbers, fake status lines, decorative barcodes, corner numbers, a stand-in picture for an item that has none.
- **Boxed.** Cards, borders and outlines at rest. A box is an answer to interaction, not a container.
- **Costume.** An old book, a film strip, a terminal: a look borrowed whole, so the page reads as dress-up rather than as the subject.

The fix: one idea that only this subject could carry, the fewest words that say it, its own pictures printed so they hold together, and one exact answer when the visitor asks about a thing.

## The core grammar

These always apply. A direction changes how they look, never whether they hold. Details and numbers are in `references/grammar.md`.

1. **Real content only.** Copy, links, pictures and data come from the subject. A missing line is a visible `TODO(owner): ...`, never an invented sentence. An item with no picture gets a text row, never a stand-in.
2. **Few words first.** The first screen holds at most 25 words, navigation included (a parameter). One idea carries it.
3. **Still at rest.** Nothing moves, nothing is boxed, nothing glows. Zero animation frames in a 2 s idle window, in both motion settings. No loader, no entry gate, no scroll cue.
4. **One local answer.** An interaction changes one component, at most 5 percent of the viewport at any moment, and the page is back at rest within 2 s after the pointer leaves. One live effect at a time. No page-wide pointer field.
5. **Springy out, soft back.** Two springs per motion: under-damped on the way out (about 10 percent overshoot), critically damped on the way back (no bounce).
6. **Printed pictures.** By default a picture is printed as a 1-bit ordered dither with its own tone curve, and turns true (real colour) only inside the local answer. Set this aside only when the brief needs pictures seen whole.
7. **Type.** One display face and one mono per page. A name or title is one family; contrast comes from size, weight or width. No stroke, halo or glow on type over a picture. Pixel faces only at whole multiples of their grid.
8. **Colour.** Per mode: one ground, one ink, at most one accent. The accent marks the answer to interaction, not decoration.
9. **Two designed modes.** Light and dark, each chosen again (tones, dither gain, accent), never an inversion. The system mode on first load, one switch, the stored choice wins, no flash of the wrong mode.
10. **A phone design.** Designed at 390 x 844 as its own layout, not a shrunk desktop. No sideways scroll. Every hover has a touch path (tap with a timed stay, or a scroll band).
11. **Reduced motion.** The content change stays, the movement goes: crossfades of at most 300 ms, no travel, no scroll-linked motion.
12. **Licensed and local.** Fonts self-hosted with their license file beside them; libraries vendored; no requests to other hosts.

## How hard to press

Build it as the page you will be judged on by a designer who screenshots the one wrong thing and sends it back: the empty right half, the card with a shadow, the play head that never stops, the label that was invented. If you can picture that screenshot, you have found the next fix. Then measure: the limits in rules 2 to 4 and 10 are numbers, and `references/checks.md` says how to get them.

## Workflow

### 0. Design read

Before any code, write one line: **"Reading this as: <page kind> for <audience>, about <subject>, carried by <one idea from the subject's own material>."** Read the brief, the content and the pictures first. The idea comes from the subject (its pictures, its data, its one strong object), never from a style.

### 1. Ask for a direction

For build, combine and template only (never for check): if the brief names no direction, ask once, with these options (one line each from `references/directions.md`): the seven directions, a combination, or **no direction, grammar only**. If the brief already answers (for example "Direction: none"), do not ask. A direction is a starting point: mix it, change it, or set it aside when the subject does not fit it ("Does not fit" in each entry).

### 2. The job

**Build a page.**
1. Design read; direction.
2. Inventory the content: words available, pictures and their tone (dark screenshots print as solid ink; they need their own tone setting), what is missing (`TODO(owner)`).
3. Plan screen one in words: the idea, the at most 25 words, the one picture or object, where the answer happens. Plan the phone first screen separately: name, one line, one picture, three nav words.
4. Build with tokens per mode (`references/grammar.md`, Colour), the head script for mode, the two springs, the dither and its fallbacks.
5. Run the checks in `references/checks.md` with the 15 px classic scrollbar and reduced motion first. Fix, then judge by eye against "Five ways it fails".

**Combine directions.** Read `references/combining.md`. List what makes each direction work and every point where they conflict (two answer devices, two accents, two display faces, two layouts). Resolve each conflict by keeping one, not by stacking both. Write a short note of what came from each and how each conflict was resolved. Then build as above.

**Design a template** (post, list, about). Read `references/templates.md`. Design from the longest, strangest real entry first (the stress case), then the normal one. One template, its slots listed, every page built from it.

**Check a page.** Read `references/checks.md`. Measure every limit in the profiles it gives, reduced motion first. Every claim gets a number, the profile and the method. Judge contrast against the right bar (3:1 for large text, 4.5:1 below 24 px). Rank failures worst first; report known trade-offs as notes, not failures. Never change the page under check.

## Parameters

Defaults; expose them so a brief can change them.

| Parameter | Default |
|---|---|
| First-screen words | 25, navigation included |
| Changed share at any moment | 5 percent of the viewport |
| Back at rest after leave | 2 s; idle window 2 s with 0 frames |
| Springs, small moves (out / back) | k 210, c 17 / k 60, c 15.5 |
| Springs, reveal radius (out / back) | k 170, c 15 / k 28, c 11; hold 120 ms |
| Reveal radius | 120 px, at most 30 percent of the element's short side; soft edge 45 percent |
| Dither | 8 x 8 Bayer, cell 2 to 3 CSS px, backing store capped at 2x |
| Touch stay | 2.2 s, then the normal return |
| Scroll band | 30 to 50 percent of the screen height |
| Reduced-motion crossfade | 180 ms |
| Phone | 390 x 844, smallest text 11 px |

## The portfolio flag

When the brief asks for "the portfolio look", emulate one finished look: Frames + Atlas. Look only: faces, tokens, dither, motion and layout rules, never anyone's name, photos, greeting or copy. Read `references/portfolio.md`.

## The references

- `references/grammar.md`: the core grammar by topic (raster, type, colour, motion, interaction, layout, phone, modes), with numbers and techniques.
- `references/ai_tells.md`: patterns to avoid, measured and owner-rejected, with the fix for each.
- `references/directions.md`: the seven directions, each with its idea, signature move, fits, does not fit, and parameters.
- `references/combining.md`: how to combine two directions, from a finished merge.
- `references/templates.md`: post, list and about templates.
- `references/checks.md`: every check, its threshold and how to measure it in Chrome.
- `references/portfolio.md`: the portfolio flag.
