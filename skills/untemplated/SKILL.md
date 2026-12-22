---
name: untemplated
description: "Opinionated design for pages, app screens and documents that must not look templated or AI-generated. The user picks one of eight presets (Atlas, Cloud, Corridor, Frames, Sheet, Sigil sheet, Teardown, Ink on paper), combines two, or asks agents for a new direction: agents open real references and deliver 2 or 3 directions as one moodboard PDF before anything is built. A taste floor (F1 to F39) and a measured layout checker (section width, column heights, overflow, side bands, contrast, first screen) apply to every direction. One DESIGN.md per project carries the look to the app, README, deck, PDFs and video. Use for a landing page, app UI, portfolio, personal site, blog template, redesign, design system, proposal or deck styling that must not look like a template, asks for a design direction or moodboard, wants to combine directions, or asks to check a page for AI-page tells, empty space, uneven columns, overflow or contrast. Not for prose rewrites (plain-writing), pitch copy (demo-pitch) or producing a video; it sets the look they follow."
---

# Untemplated

A page that a person made for one subject: real things, printed plainly, that answer one at a time when asked and then go still.

## The one idea

**Every element is real, the page is still at rest, and each interaction answers inside one component and then returns to rest.**

Five ways it fails:

- **Template.** A hero, three equal cards, a footer. Inter on slate, a gradient blob, a centred headline over a dark mesh. Any page that would fit another subject after a name swap.
- **Busy.** A field that follows the pointer everywhere, tickers, counters, a loop that never stops, a hover that changes a third of the screen and stays changed.
- **Fake.** Lorem ipsum, made-up numbers, fake status lines, decorative barcodes, a stand-in picture for an item that has none, a product demo that does not match the product.
- **Empty.** A first screen that does not say what the thing is, a wide blank band beside the content, a column that ends early, a paragraph narrower than the table under it.
- **Costume.** An old book, a film strip, a terminal: a look borrowed whole, so the page reads as dress-up rather than as the subject.

The fix: one idea that only this subject could carry, the fewest words that say it, its own pictures printed so they hold together, and one exact answer when the visitor asks about a thing.

## The floor

`references/floor.md` holds F1 to F39. Every preset, combination and new direction passes it. A preset may tighten a limit, never loosen it. Six rules are measured by `scripts/check_layout.mjs` (L1 to L6); the rest are review checks. The most common failures:

- Real content only. A missing line is a visible `TODO(owner): ...`, never an invented sentence or number.
- The first screen says what the thing is, in at most 60 words, with a real picture of the product or subject (F3, L6).
- Sections span the content width; columns in one row end together; no uneven blank band at the side; no sideways scroll (L1 to L4).
- At most two text faces that differ at a glance, plus a mono for labels or data (F20). One strong colour, from an accent or the subject's own pictures (F24).
- Still at rest; one local answer to interaction; back at rest within 2 s.
- Every font, icon, picture and track has a license that allows this use, with credit where the license needs it.
- Documents and video follow the same DESIGN.md: same tokens, faces, accent and picture style.

`references/grammar.md` gives the numbers and techniques behind the still, local, printed look (dither, springs, modes, phone). The seven home-page presets use all of it. Ink on paper keeps its own motion table and `.dark` mode class, and meets the same floor.

## How hard to press

Build it as the page you will be judged on by a designer who screenshots the one wrong thing and sends it back: the empty right half, the column that stops short, the card with a shadow, the play head that never stops, the label that was invented. If you can picture that screenshot, you have found the next fix. Then measure.

## Workflow

### 0. Design read

Before any code, write one line: **"Reading this as: <surface> for <audience>, about <subject>, mode <persuade | operate | read | experience>, carried by <one idea from the subject's own material>."** Read the brief, the content and the pictures first. The idea comes from the subject, never from a style. If the project has a `DESIGN.md`, read it and follow it; do not ask for a direction again.

### 1. Ask for a direction

For build, combine, template and new direction (never for check): if the brief names no direction and there is no `DESIGN.md`, ask once, with these options:

- a preset that fits the mode, one line each from `references/directions.md`;
- a combination of two presets;
- **a new direction**: agents research real references and propose 2 or 3 directions as one moodboard PDF (`references/new-direction.md`);
- **floor only**: no preset, the floor and grammar alone.

A preset is a starting point: mix it, change it, or set it aside when the subject does not fit ("does not fit" in each file).

### 2. Write DESIGN.md

When the direction is chosen, write the project's `DESIGN.md` from `references/design-file.md`. Record only decided values; an open value is a visible `TODO(owner): ...`. Every surface (app, README, deck, PDF, video) reads its tokens, faces, accent and picture style from it. A preset chosen from a new direction is saved next to `DESIGN.md`, and `DESIGN.md` names it.

### 3. The job

**Build a page or app screen.**
1. Design read; direction; DESIGN.md.
2. Inventory the content: words, pictures and their tone, what is missing (`TODO(owner)`).
3. Plan the first screen in words: the idea, the words, the one picture or product view, where the answer happens. Plan the phone first screen separately.
4. Build with the preset's tokens per mode, its type and motion, and the techniques in `references/grammar.md` that it names.
5. Run `node scripts/check_layout.mjs <url-or-file>` at 1440 and 390 in both schemes (`--words 25` on the seven home-page presets), then the review checks in `references/checks.md`, reduced motion first. Fix every finding, then judge by eye against "Five ways it fails".

**Combine presets.** Read `references/combining.md`. List what makes each preset work and every point where they conflict (two answer devices, two accents, two display faces, two layouts). Resolve each conflict by keeping one, not by stacking both. Write a short note of what came from each. Then build as above.

**Propose a new direction.** Read `references/new-direction.md`. Work in a git-ignored folder. Open at least 6 references and record the link and date of each; never describe a page you did not open. Form 2 or 3 directions that differ on more than colour, each as a preset file in the schema of `references/presets/` with a checked sample screen. Build the PDF with `node scripts/moodboard_pdf.mjs <data.json> <out.pdf>`, show it to the user, and build nothing until they pick, combine or reject. Screenshots of other sites stay local.

**Design a template** (post, list, about). Read `references/templates.md`. Design from the longest, strangest real entry first, then the normal one. One template, its slots listed, every page built from it.

**Carry the design to documents and video.** Read the surface lines in `DESIGN.md`. A deck, proposal or README uses the same faces, tokens, accent and picture style as the product, real screenshots of the product, and links on every source. A video uses the product's own screens, one slow move at most per shot, captions as a separate track, and no blank first frame.

**Check a page.** Read `references/checks.md`. Run the layout checker, then measure every review limit in the profiles it gives. Every claim gets a number, the profile and the method. Rank failures worst first; report known trade-offs as notes, not failures. Never change the page under check.

## Parameters

Defaults; expose them so a brief can change them.

| Parameter | Default |
|---|---|
| First-screen words | 60 (floor); 25 on the seven home-page presets |
| Layout checker widths | 1440 and 390 |
| Changed share at any moment | 5 percent of the viewport |
| Back at rest after leave | 2 s; idle window 2 s with 0 frames |
| Springs, small moves (out / back) | k 210, c 17 / k 60, c 15.5 |
| Reveal radius | 120 px, at most 30 percent of the element's short side |
| Dither | 8 x 8 Bayer, cell 2 to 3 CSS px, backing store capped at 2x |
| Reduced-motion crossfade | 180 ms |
| Phone | 390 x 844, smallest text 11 px |
| New direction | 6 to 8 opened references, 2 or 3 directions, one PDF |

## The portfolio flag

When the brief asks for "the portfolio look", emulate one finished look: Frames + Atlas. Look only: faces, tokens, dither, motion and layout rules, never anyone's name, photos, greeting or copy. Read `references/portfolio.md`.

## The references

- `references/floor.md`: the taste floor, F1 to F39, each with its check.
- `references/directions.md`: an index of the eight presets, with mode, look and does not fit.
- `references/presets/<id>.md`: one preset each: tokens, type, layout, motion, signature move, bans, checks.
- `references/design-file.md`: the project DESIGN.md template, with a filled example.
- `references/new-direction.md`: the new-direction mode, from research to the moodboard PDF.
- `references/grammar.md`: the still, local, printed grammar by topic, with numbers and techniques.
- `references/ai_tells.md`: the evidence behind the motion and first-screen limits, and the costume and texture-swap tests.
- `references/combining.md`: how to combine two presets, from a finished merge.
- `references/templates.md`: post, list and about templates.
- `references/checks.md`: the layout checker ids, the review checks, and how to report.
- `references/portfolio.md`: the portfolio flag.

## The scripts

- `scripts/check_layout.mjs <url-or-file> [--widths 1440,390] [--words 60] [--scheme light|dark|both] [--json]`: L1 to L6. Exit 0 pass, 1 finding, 2 usage or browser error. Needs playwright or playwright-core in the environment (or `PW_DIR` pointing at a `node_modules` folder).
- `scripts/moodboard_pdf.mjs <data.json> <out.pdf>`: the moodboard PDF; `--shot <html> <png>` renders a sample screen; `--self-test` checks the data validator.
- `scripts/check_floor.py`: checks that floor.md keeps its ids and check lines.
